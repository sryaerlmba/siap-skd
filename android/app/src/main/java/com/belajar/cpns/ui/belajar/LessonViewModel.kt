package com.belajar.cpns.ui.belajar

import androidx.lifecycle.SavedStateHandle
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.belajar.cpns.data.QuestionRepository
import com.belajar.cpns.data.SessionRepository
import com.belajar.cpns.data.model.SessionType
import com.belajar.cpns.data.model.Subtest
import com.belajar.cpns.data.prefs.AppPreferences
import com.belajar.cpns.domain.Exercise
import com.belajar.cpns.domain.Exercises
import com.belajar.cpns.domain.LearningPath
import com.belajar.cpns.domain.LessonQueue
import com.belajar.cpns.domain.NumericAnswer
import com.belajar.cpns.domain.Outcome
import com.belajar.cpns.domain.Response
import com.belajar.cpns.domain.Streak
import com.belajar.cpns.domain.TryoutComposer
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import kotlin.random.Random

data class LessonSummary(
    val xp: Int,
    val accuracy: Int,
    val seconds: Int,
    val repeated: Int,
    val streak: Int,
    val subtitle: String
)

data class LessonUiState(
    val loading: Boolean = true,
    val empty: Boolean = false,
    val title: String = "",
    val subtitle: String = "",
    val subtest: Subtest = Subtest.TWK,
    val exercise: Exercise? = null,
    val isRetry: Boolean = false,
    val progress: Float = 0f,
    val combo: Int = 0,
    val choice: String? = null,
    val judgement: Boolean? = null,
    val typed: String = "",
    val checked: Boolean = false,
    val outcome: Outcome? = null,
    val willRepeat: Boolean = false,
    val confirmExit: Boolean = false,
    val summary: LessonSummary? = null
) {
    val canCheck: Boolean get() = !checked && when (exercise) {
        is Exercise.Choice, is Exercise.PickBetter -> choice != null
        is Exercise.TrueFalse -> judgement != null
        is Exercise.TypeAnswer -> NumericAnswer.parseNumber(typed) != null
        null -> false
    }
}

/**
 * Satu pelajaran: soal ditampilkan satu per satu, dijawab, diperiksa, lalu lanjut.
 * Jawaban pertama tiap soal dicatat ke sesi LESSON supaya statistik, peta kekuatan, dan antrian pengulangan ikut terisi.
 */
class LessonViewModel(
    private val questions: QuestionRepository,
    private val sessions: SessionRepository,
    private val preferences: AppPreferences,
    savedStateHandle: SavedStateHandle
) : ViewModel() {

    private val tag: String = checkNotNull(savedStateHandle["tag"])
    /** Indeks pelajaran di unit; -1 berarti latihan acak dari seluruh soal unit. */
    private val index: Int = checkNotNull(savedStateHandle["index"])

    private val _ui = MutableStateFlow(LessonUiState())
    val ui: StateFlow<LessonUiState> = _ui.asStateFlow()

    private var queue: LessonQueue? = null
    private var sessionId = 0L
    private var positions: Map<String, Int> = emptyMap()
    private val recorded = mutableSetOf<String>()
    private var firstTryCorrect = 0
    private var startedAt = System.currentTimeMillis()
    private var shownAt = startedAt
    private var finishing = false

    init {
        viewModelScope.launch {
            questions.ensureImported()
            val unit = LearningPath.build(questions.outline().filter { it.tag == tag }).firstOrNull()
            if (unit == null) { _ui.update { it.copy(loading = false, empty = true) }; return@launch }
            val items = if (index >= 0) {
                questions.byIds(unit.lessons.getOrNull(index)?.questionIds.orEmpty())
            } else {
                TryoutComposer.pick(questions.byTags(listOf(tag)), sessions.seenIds(SessionType.LESSON), LearningPath.PER_LESSON)
            }
            if (items.isEmpty()) { _ui.update { it.copy(loading = false, empty = true) }; return@launch }
            val subtitle = if (index >= 0) "Pelajaran ${index + 1} dari ${unit.lessons.size}" else "Latihan acak"
            sessionId = sessions.startSession(SessionType.LESSON, "${unit.title} · $subtitle", items, 0, preferences.category.value)
            positions = items.mapIndexed { i, q -> q.id to i }.toMap()
            queue = LessonQueue(Exercises.build(items, Random(System.nanoTime())))
            startedAt = System.currentTimeMillis(); shownAt = startedAt
            _ui.update { it.copy(loading = false, title = unit.title, subtitle = subtitle, subtest = unit.subtest) }
            publish()
        }
    }

    private fun publish() {
        val q = queue ?: return
        _ui.update {
            it.copy(
                exercise = q.current, isRetry = q.isRetry, progress = q.progress,
                choice = null, judgement = null, typed = "", checked = false, outcome = null, willRepeat = false
            )
        }
    }

    fun choose(key: String) { if (!_ui.value.checked) _ui.update { it.copy(choice = key) } }
    fun judge(saysCorrect: Boolean) { if (!_ui.value.checked) _ui.update { it.copy(judgement = saysCorrect) } }

    fun type(c: Char) {
        val s = _ui.value
        if (s.checked || s.typed.length >= 12) return
        val next = when (c) {
            '-' -> if (s.typed.startsWith("-")) s.typed.drop(1) else "-" + s.typed
            ',' -> when {
                ',' in s.typed -> s.typed
                s.typed.isEmpty() || s.typed == "-" -> s.typed + "0,"
                else -> s.typed + ","
            }
            else -> s.typed + c
        }
        _ui.update { it.copy(typed = next) }
    }

    fun backspace() { if (!_ui.value.checked) _ui.update { it.copy(typed = it.typed.dropLast(1)) } }

    fun check() {
        val s = _ui.value
        val q = queue ?: return
        val e = q.current ?: return
        if (!s.canCheck) return
        val response = when (e) {
            is Exercise.Choice, is Exercise.PickBetter -> Response.Key(s.choice!!)
            is Exercise.TrueFalse -> Response.Judgement(s.judgement!!)
            is Exercise.TypeAnswer -> Response.Typed(s.typed)
        }
        val outcome = Exercises.evaluate(e, response)
        val question = e.question
        if (recorded.add(question.id)) {
            if (outcome.correct) firstTryCorrect++
            val spent = System.currentTimeMillis() - shownAt
            val position = positions[question.id] ?: 0
            viewModelScope.launch {
                sessions.saveAnswer(sessionId, question, outcome.recordedKey, false, spent, position)
            }
        }
        val repeat = q.answer(outcome.correct)
        _ui.update {
            it.copy(checked = true, outcome = outcome, willRepeat = repeat, progress = q.progress, combo = if (outcome.correct) it.combo + 1 else 0)
        }
    }

    fun next() {
        val q = queue ?: return
        if (!_ui.value.checked) return
        q.advance()
        if (q.finished) finish() else { shownAt = System.currentTimeMillis(); publish() }
    }

    private fun finish() {
        if (finishing) return
        finishing = true
        val q = queue ?: return
        viewModelScope.launch {
            sessions.finishSession(sessionId)
            val perfect = q.mistakes == 0
            val xp = 10 + if (perfect) 5 else 0
            preferences.completeLesson(if (index >= 0) LearningPath.lessonId(tag, index) else null, xp)
            val streak = Streak.compute(sessions.streakTimestamps().first())
            val summary = LessonSummary(
                xp = xp,
                accuracy = if (q.total == 0) 0 else firstTryCorrect * 100 / q.total,
                seconds = ((System.currentTimeMillis() - startedAt) / 1000).toInt(),
                repeated = q.total - firstTryCorrect,
                streak = streak,
                subtitle = "${_ui.value.title} · ${_ui.value.subtitle.lowercase()}"
            )
            _ui.update { it.copy(summary = summary) }
        }
    }

    fun requestExit() { _ui.update { it.copy(confirmExit = true) } }
    fun dismissExit() { _ui.update { it.copy(confirmExit = false) } }

    /** Keluar di tengah pelajaran: sesi dibuang, pelajaran belum dihitung selesai. */
    fun exit(onDone: () -> Unit) {
        viewModelScope.launch {
            if (sessionId != 0L && _ui.value.summary == null) sessions.abandonSession(sessionId)
            onDone()
        }
    }
}
