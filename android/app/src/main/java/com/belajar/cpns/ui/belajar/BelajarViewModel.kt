package com.belajar.cpns.ui.belajar

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.belajar.cpns.data.MaterialRepository
import com.belajar.cpns.data.QuestionRepository
import com.belajar.cpns.data.SessionRepository
import com.belajar.cpns.data.model.Subtest
import com.belajar.cpns.data.prefs.AppPreferences
import com.belajar.cpns.domain.LearningPath
import com.belajar.cpns.domain.PathUnit
import com.belajar.cpns.domain.Streak
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch

enum class NodeState { DONE, OPEN, LOCKED }

data class UnitUi(
    val number: Int,
    val unit: PathUnit,
    val nodes: List<NodeState>,
    val pageId: String?
) {
    val doneCount: Int get() = nodes.count { it == NodeState.DONE }
    val complete: Boolean get() = doneCount == nodes.size
    val started: Boolean get() = doneCount > 0
}

data class BelajarUiState(
    val loading: Boolean = true,
    val subtest: Subtest = Subtest.TWK,
    val units: List<UnitUi> = emptyList(),
    val streak: Int = 0,
    val xpTotal: Int = 0,
    val xpToday: Int = 0
) {
    /** Unit yang disorot: unit pertama yang sudah dimulai tapi belum tuntas, kalau tidak ada unit pertama yang belum tuntas. */
    val focusUnit: Int get() =
        units.indexOfFirst { it.started && !it.complete }.takeIf { it >= 0 }
            ?: units.indexOfFirst { !it.complete }.takeIf { it >= 0 } ?: 0
}

class BelajarViewModel(
    private val questions: QuestionRepository,
    sessions: SessionRepository,
    preferences: AppPreferences,
    private val materials: MaterialRepository
) : ViewModel() {

    private val path = MutableStateFlow<List<PathUnit>?>(null)
    private val pages = MutableStateFlow<Map<String, String>>(emptyMap())
    private val subtest = MutableStateFlow(Subtest.TWK)

    private val xp = combine(preferences.xpTotal, preferences.xpToday) { t, d -> t to d }

    val ui: StateFlow<BelajarUiState> = combine(
        combine(path, pages) { p, pg -> p to pg }, preferences.lessonsDone, subtest, sessions.streakTimestamps(), xp
    ) { (units, pageIds), done, st, ts, (xpTotal, xpToday) ->
        if (units == null) return@combine BelajarUiState(subtest = st)
        val rows = units.filter { it.subtest == st }.mapIndexed { i, u ->
            // Di dalam unit, pelajaran berurutan: yang belum selesai sesudah pelajaran terbuka pertama terkunci.
            var openGiven = false
            val nodes = u.lessons.map { l ->
                when {
                    l.id in done -> NodeState.DONE
                    !openGiven -> { openGiven = true; NodeState.OPEN }
                    else -> NodeState.LOCKED
                }
            }
            UnitUi(i + 1, u, nodes, pageIds[u.tag])
        }
        BelajarUiState(false, st, rows, Streak.compute(ts), xpTotal, xpToday)
    }.stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), BelajarUiState())

    init {
        viewModelScope.launch {
            questions.ensureImported()
            val units = LearningPath.build(questions.outline())
            pages.value = units.mapNotNull { u -> materials.pageForTag(u.tag)?.let { u.tag to it.id } }.toMap()
            path.value = units
        }
    }

    fun select(st: Subtest) { subtest.value = st }
}
