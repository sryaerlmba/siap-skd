package com.belajar.cpns.ui.belajar

import androidx.lifecycle.SavedStateHandle
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.belajar.cpns.data.QuestionRepository
import com.belajar.cpns.data.SessionRepository
import com.belajar.cpns.data.SoundEffects
import com.belajar.cpns.data.model.Question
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
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import kotlin.random.Random

/** Satu baris ringkasan per subtes untuk kuis campuran, misalnya "TIU · 4 dari 5 benar". */
data class SubtestLine(val subtest: Subtest, val text: String)

data class LessonSummary(
    val title: String,
    val subtitle: String,
    val xp: Int,
    val accuracy: Int,
    val seconds: Int,
    val repeated: Int,
    val streak: Int,
    val breakdown: List<SubtestLine>
)

data class LessonUiState(
    val loading: Boolean = true,
    val empty: Boolean = false,
    val title: String = "",
    val subtitle: String = "",
    val subtest: Subtest = Subtest.TWK,
    /** Sesi kuis/latihan bisa dilanjutkan nanti; pelajaran jalur dibuang bila ditinggal. */
    val resumable: Boolean = false,
    val exercise: Exercise? = null,
    val isRetry: Boolean = false,
    val progress: Float = 0f,
    val combo: Int = 0,
    val perQuestionSec: Int = 0,
    val secondsLeft: Int = 0,
    val choice: String? = null,
    val judgement: Boolean? = null,
    val typed: String = "",
    val checked: Boolean = false,
    val timedOut: Boolean = false,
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
 * Pemutar soal bergaya pelajaran: jawab, Periksa, umpan balik, Lanjut; soal salah diulang di akhir.
 * Dipakai dua jalan masuk:
 * - pelajaran jalur belajar (argumen `tag` dan `index`), membuat sesi LESSON baru;
 * - sesi yang sudah ada (argumen `sessionId`): kuis harian, latihan per materi, pengulangan. Sesi ini bisa dilanjutkan.
 * Jawaban pertama tiap soal dicatat ke sesi supaya skor, peta kekuatan, dan antrian pengulangan ikut terisi.
 */
class LessonViewModel(
    private val questions: QuestionRepository,
    private val sessions: SessionRepository,
    private val preferences: AppPreferences,
    private val sounds: SoundEffects,
    savedStateHandle: SavedStateHandle
) : ViewModel() {

    private val sessionArg: Long? = savedStateHandle.get<Long>("sessionId")
    private val tag: String? = savedStateHandle["tag"]
    /** Indeks pelajaran di unit; -1 berarti latihan acak dari seluruh soal unit. */
    private val index: Int = savedStateHandle["index"] ?: 0

    private val _ui = MutableStateFlow(LessonUiState())
    val ui: StateFlow<LessonUiState> = _ui.asStateFlow()

    private var queue: LessonQueue? = null
    private var sessionId = 0L
    private var sessionType = SessionType.LESSON
    private var positions: Map<String, Int> = emptyMap()
    private val recorded = mutableSetOf<String>()
    private var totalQuestions = 0
    private var firstTryCorrect = 0
    private var priorMistakes = 0
    private var startedAt = System.currentTimeMillis()
    private var shownAt = startedAt
    private var timer: Job? = null
    private var finishing = false

    init {
        viewModelScope.launch {
            questions.ensureImported()
            if (sessionArg != null) loadSession(sessionArg) else loadLesson(checkNotNull(tag))
        }
    }

    private suspend fun loadLesson(tag: String) {
        val unit = LearningPath.build(questions.outline().filter { it.tag == tag }).firstOrNull()
        if (unit == null) { _ui.update { it.copy(loading = false, empty = true) }; return }
        val items = if (index >= 0) {
            questions.byIds(unit.lessons.getOrNull(index)?.questionIds.orEmpty())
        } else {
            TryoutComposer.pick(questions.byTags(listOf(tag)), sessions.seenIds(SessionType.LESSON), LearningPath.PER_LESSON)
        }
        if (items.isEmpty()) { _ui.update { it.copy(loading = false, empty = true) }; return }
        val subtitle = if (index >= 0) "Pelajaran ${index + 1} dari ${unit.lessons.size}" else "Latihan acak"
        sessionId = sessions.startSession(SessionType.LESSON, "${unit.title} · $subtitle", items, 0, preferences.category.value)
        positions = items.mapIndexed { i, q -> q.id to i }.toMap()
        start(items, items, title = unit.title, subtitle = subtitle, subtest = unit.subtest, resumable = false, perQ = 0)
    }

    private suspend fun loadSession(id: Long) {
        val session = sessions.session(id)
        if (session == null) { _ui.update { it.copy(loading = false, empty = true) }; return }
        sessionId = id
        sessionType = runCatching { SessionType.valueOf(session.type) }.getOrDefault(SessionType.PRACTICE)
        val items = sessions.sessionQuestions(session)
        if (items.isEmpty()) { _ui.update { it.copy(loading = false, empty = true) }; return }
        positions = items.mapIndexed { i, q -> q.id to i }.toMap()
        // Melanjutkan: soal yang sudah dijawab (kunci tercatat atau waktunya sudah berjalan) tidak ditanya lagi.
        val saved = sessions.answers(id).associateBy { it.questionId }
        val answered = items.filter { q -> saved[q.id]?.let { it.selectedKey != null || it.timeSpentMs > 0 } == true }
        answered.forEach { q ->
            recorded += q.id
            if (isCorrect(q, saved[q.id]?.score ?: 0)) firstTryCorrect++ else priorMistakes++
        }
        val remaining = items.filter { it.id !in recorded }
        val perQ = if (preferences.dailyTimer.value && session.durationLimitSec > 0) 60 else 0
        val subtest = items.groupingBy { it.subtest }.eachCount().maxByOrNull { it.value }?.key ?: Subtest.TWK
        val title = if (sessionType == SessionType.DAILY) "Kuis hari ini" else session.title
        start(items, remaining, title = title, subtitle = "${items.size} soal", subtest = subtest, resumable = true, perQ = perQ)
    }

    private fun isCorrect(q: Question, score: Int) = if (q.subtest == Subtest.TKP) score >= 4 else score == q.maxScore

    private fun start(all: List<Question>, toAsk: List<Question>, title: String, subtitle: String, subtest: Subtest, resumable: Boolean, perQ: Int) {
        totalQuestions = all.size
        queue = LessonQueue(Exercises.build(toAsk, Random(System.nanoTime())))
        startedAt = System.currentTimeMillis(); shownAt = startedAt
        _ui.update {
            it.copy(loading = false, title = title, subtitle = subtitle, subtest = subtest, resumable = resumable, perQuestionSec = perQ, secondsLeft = perQ)
        }
        if (queue?.finished == true) finish() else publish()
    }

    private fun publish() {
        val q = queue ?: return
        _ui.update {
            it.copy(
                exercise = q.current, isRetry = q.isRetry, progress = progress(q),
                choice = null, judgement = null, typed = "", checked = false, timedOut = false, outcome = null, willRepeat = false,
                secondsLeft = it.perQuestionSec
            )
        }
        startTimer()
    }

    /** Kemajuan dihitung atas seluruh soal sesi, termasuk yang sudah dijawab sebelum dilanjutkan. */
    private fun progress(q: LessonQueue): Float =
        if (totalQuestions == 0) 1f else (totalQuestions - q.total + q.cleared).toFloat() / totalQuestions

    private fun startTimer() {
        timer?.cancel()
        val perQ = _ui.value.perQuestionSec
        if (perQ <= 0) return
        timer = viewModelScope.launch {
            var left = perQ
            while (left > 0) {
                _ui.update { it.copy(secondsLeft = left) }
                delay(1000); left--
            }
            _ui.update { it.copy(secondsLeft = 0) }
            val e = queue?.current ?: return@launch
            if (!_ui.value.checked) resolve(e, Outcome(false, null, 0), timedOut = true)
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
        val e = queue?.current ?: return
        if (!s.canCheck) return
        val response = when (e) {
            is Exercise.Choice, is Exercise.PickBetter -> Response.Key(s.choice!!)
            is Exercise.TrueFalse -> Response.Judgement(s.judgement!!)
            is Exercise.TypeAnswer -> Response.Typed(s.typed)
        }
        resolve(e, Exercises.evaluate(e, response), timedOut = false)
    }

    private fun resolve(e: Exercise, outcome: Outcome, timedOut: Boolean) {
        val q = queue ?: return
        timer?.cancel()
        val question = e.question
        if (recorded.add(question.id)) {
            if (outcome.correct) firstTryCorrect++
            // Minimal 1 ms supaya soal yang dijawab kosong tetap terbaca "sudah dijawab" saat sesi dilanjutkan.
            val spent = (System.currentTimeMillis() - shownAt).coerceAtLeast(1)
            val position = positions[question.id] ?: 0
            viewModelScope.launch { sessions.saveAnswer(sessionId, question, outcome.recordedKey, false, spent, position) }
        }
        val repeat = q.answer(outcome.correct)
        sounds.play(if (outcome.correct) SoundEffects.Kind.CORRECT else SoundEffects.Kind.WRONG)
        _ui.update {
            it.copy(
                checked = true, timedOut = timedOut, outcome = outcome, willRepeat = repeat,
                progress = progress(q), combo = if (outcome.correct) it.combo + 1 else 0
            )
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
        timer?.cancel()
        val q = queue ?: return
        viewModelScope.launch {
            val result = sessions.finishSession(sessionId)
            val perfect = q.mistakes == 0 && priorMistakes == 0
            val xp = 10 + if (perfect) 5 else 0
            val lessonId = if (sessionArg == null && index >= 0) tag?.let { LearningPath.lessonId(it, index) } else null
            preferences.completeLesson(lessonId, xp)
            sounds.play(SoundEffects.Kind.COMPLETE)
            val accuracy = if (totalQuestions == 0) 0 else firstTryCorrect * 100 / totalQuestions
            val s = _ui.value
            val breakdown = if (sessionArg == null || result == null) emptyList() else Subtest.entries.mapNotNull { st ->
                val sc = result.of(st)
                if (sc.total == 0) null
                else SubtestLine(
                    st,
                    if (st == Subtest.TKP) "rata-rata %.1f dari 5".format(sc.score.toDouble() / sc.total).replace('.', ',')
                    else "${sc.score / 5} dari ${sc.total} benar"
                )
            }
            val summary = LessonSummary(
                title = when {
                    sessionType == SessionType.DAILY -> "Kuis hari ini selesai"
                    sessionArg != null -> "Latihan selesai"
                    accuracy == 100 -> "Sempurna!"
                    else -> "Pelajaran selesai!"
                },
                subtitle = if (sessionArg == null) "${s.title} · ${s.subtitle.lowercase()}" else "$totalQuestions soal · ${s.title}",
                xp = xp,
                accuracy = accuracy,
                seconds = ((System.currentTimeMillis() - startedAt) / 1000).toInt(),
                repeated = totalQuestions - firstTryCorrect,
                streak = Streak.compute(sessions.streakTimestamps().first()),
                breakdown = breakdown
            )
            _ui.update { it.copy(summary = summary) }
        }
    }

    fun requestExit() { _ui.update { it.copy(confirmExit = true) } }
    fun dismissExit() { _ui.update { it.copy(confirmExit = false) } }

    /** Keluar di tengah jalan: pelajaran jalur dibuang; kuis dan latihan tetap tersimpan untuk dilanjutkan. */
    fun exit(onDone: () -> Unit) {
        timer?.cancel()
        viewModelScope.launch {
            if (sessionArg == null && sessionId != 0L && _ui.value.summary == null) sessions.abandonSession(sessionId)
            onDone()
        }
    }

    override fun onCleared() { timer?.cancel() }
}
