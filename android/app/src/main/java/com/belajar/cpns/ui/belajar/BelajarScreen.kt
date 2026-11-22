package com.belajar.cpns.ui.belajar

import androidx.compose.animation.core.FastOutSlowInEasing
import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.tween
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Bolt
import androidx.compose.material.icons.filled.Check
import androidx.compose.material.icons.filled.LocalFireDepartment
import androidx.compose.material.icons.filled.Lock
import androidx.compose.material.icons.filled.Star
import androidx.compose.material.icons.outlined.MenuBook
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.SnackbarHost
import androidx.compose.material3.SnackbarHostState
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.scale
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.lerp
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel
import com.belajar.cpns.data.model.Subtest
import com.belajar.cpns.ui.AppViewModelProvider
import com.belajar.cpns.ui.components.MonoText
import com.belajar.cpns.ui.theme.Line
import com.belajar.cpns.ui.theme.Muted
import com.belajar.cpns.ui.theme.PrimaryDark
import com.belajar.cpns.ui.theme.PrimaryTint
import com.belajar.cpns.ui.theme.Warn
import com.belajar.cpns.ui.theme.WarnTint
import com.belajar.cpns.ui.theme.color
import kotlinx.coroutines.launch

/** Geser kiri-kanan simpul pelajaran supaya jalurnya berliku. */
private val ZIGZAG = listOf(0, 56, 72, 56, 0, -56, -72, -56)

@Composable
fun BelajarScreen(
    onStartLesson: (tag: String, index: Int) -> Unit,
    onOpenMateri: (String) -> Unit,
    viewModel: BelajarViewModel = viewModel(factory = AppViewModelProvider.Factory)
) {
    val s by viewModel.ui.collectAsStateWithLifecycle()
    val listState = rememberLazyListState()
    val snackbar = remember { SnackbarHostState() }
    val scope = rememberCoroutineScope()

    LaunchedEffect(s.subtest, s.loading) {
        if (!s.loading && s.units.isNotEmpty()) listState.scrollToItem(s.focusUnit)
    }

    Box(Modifier.fillMaxSize()) {
        Column(Modifier.fillMaxSize()) {
            Header(s, onSelect = viewModel::select)
            if (s.loading) {
                Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) { CircularProgressIndicator() }
                return@Column
            }
            LazyColumn(
                state = listState,
                contentPadding = PaddingValues(start = 20.dp, end = 20.dp, top = 16.dp, bottom = 32.dp),
                verticalArrangement = Arrangement.spacedBy(14.dp)
            ) {
                itemsIndexed(s.units, key = { _, u -> u.unit.tag }) { i, u ->
                    UnitBlock(
                        u = u, focused = i == s.focusUnit,
                        onLesson = { index -> onStartLesson(u.unit.tag, index) },
                        onLocked = { scope.launch { snackbar.showSnackbar("Selesaikan pelajaran sebelumnya di unit ini dulu.") } },
                        onMateri = { u.pageId?.let(onOpenMateri) }
                    )
                }
            }
        }
        SnackbarHost(snackbar, Modifier.align(Alignment.BottomCenter).padding(16.dp))
    }
}

@Composable
private fun Header(s: BelajarUiState, onSelect: (Subtest) -> Unit) {
    Column(
        Modifier.fillMaxWidth().background(MaterialTheme.colorScheme.surface).statusBarsPadding()
            .padding(start = 20.dp, end = 20.dp, top = 12.dp, bottom = 12.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Column(Modifier.weight(1f)) {
                Text("Belajar", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.ExtraBold)
                Text(if (s.xpToday > 0) "Hari ini +${s.xpToday} XP" else "Satu pelajaran sehari menjaga streak", style = MaterialTheme.typography.bodySmall, color = Muted)
            }
            StatChip(Icons.Default.LocalFireDepartment, "${s.streak} hari", Warn, WarnTint, Color(0xFF8A5606), "Streak ${s.streak} hari")
            Spacer(Modifier.width(8.dp))
            StatChip(Icons.Default.Bolt, "${s.xpTotal} XP", MaterialTheme.colorScheme.primary, PrimaryTint, PrimaryDark, "Total ${s.xpTotal} XP")
        }
        Row(
            Modifier.fillMaxWidth().clip(RoundedCornerShape(12.dp)).background(MaterialTheme.colorScheme.surfaceVariant).padding(4.dp),
            horizontalArrangement = Arrangement.spacedBy(6.dp)
        ) {
            Subtest.entries.forEach { st ->
                val selected = st == s.subtest
                Box(
                    Modifier.weight(1f).heightIn(min = 44.dp).clip(RoundedCornerShape(9.dp))
                        .background(if (selected) st.color() else Color.Transparent)
                        .clickable(role = Role.Tab) { onSelect(st) },
                    contentAlignment = Alignment.Center
                ) {
                    Text(st.label, style = MaterialTheme.typography.titleSmall, fontWeight = if (selected) FontWeight.Bold else FontWeight.SemiBold, color = if (selected) Color.White else Muted)
                }
            }
        }
    }
    Box(Modifier.fillMaxWidth().height(1.dp).background(Line))
}

@Composable
private fun StatChip(icon: ImageVector, text: String, iconColor: Color, bg: Color, textColor: Color, description: String) {
    Row(
        Modifier.clip(RoundedCornerShape(999.dp)).background(bg).padding(horizontal = 10.dp, vertical = 7.dp)
            .semantics(mergeDescendants = true) { contentDescription = description },
        verticalAlignment = Alignment.CenterVertically
    ) {
        Icon(icon, contentDescription = null, tint = iconColor, modifier = Modifier.size(15.dp))
        Spacer(Modifier.width(5.dp))
        MonoText(text, size = 13, color = textColor)
    }
}

@Composable
private fun UnitBlock(u: UnitUi, focused: Boolean, onLesson: (Int) -> Unit, onLocked: () -> Unit, onMateri: () -> Unit) {
    val color = u.unit.subtest.color()
    Column(horizontalAlignment = Alignment.CenterHorizontally) {
        UnitHeader(u, focused, color, onLesson, onMateri)
        Spacer(Modifier.height(18.dp))
        Column(horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(16.dp)) {
            u.nodes.forEachIndexed { i, state ->
                val isCurrent = focused && state == NodeState.OPEN
                Box(Modifier.offset(x = ZIGZAG[i % ZIGZAG.size].dp)) {
                    LessonNode(
                        index = i, count = u.unit.lessons[i].questionIds.size, state = state, color = color, current = isCurrent,
                        onClick = { if (state == NodeState.LOCKED) onLocked() else onLesson(i) }
                    )
                }
            }
        }
        Spacer(Modifier.height(10.dp))
    }
}

@Composable
private fun UnitHeader(u: UnitUi, focused: Boolean, color: Color, onLesson: (Int) -> Unit, onMateri: () -> Unit) {
    val progress = if (u.complete) "Semua ${u.nodes.size} pelajaran selesai" else "${u.doneCount} dari ${u.nodes.size} pelajaran selesai"
    val bg = if (focused) color else MaterialTheme.colorScheme.surface
    val onBg = if (focused) Color.White else MaterialTheme.colorScheme.onSurface
    val soft = if (focused) Color.White.copy(alpha = 0.88f) else Muted
    Row(
        Modifier.fillMaxWidth().clip(RoundedCornerShape(16.dp)).background(bg)
            .then(if (focused) Modifier else Modifier.border(1.dp, Line, RoundedCornerShape(16.dp)))
            .padding(horizontal = 16.dp, vertical = 14.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
            Text("UNIT ${u.number}", style = MaterialTheme.typography.labelSmall, fontWeight = FontWeight.ExtraBold, letterSpacing = 1.sp, color = if (focused) soft else color)
            Text(u.unit.title, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.ExtraBold, color = onBg)
            Text(progress, style = MaterialTheme.typography.bodySmall, color = soft)
        }
        if (u.pageId != null) {
            HeaderButton("Materi", Icons.Outlined.MenuBook, focused, color, onMateri)
        }
        if (u.complete) {
            Spacer(Modifier.width(8.dp))
            HeaderButton("Acak", null, focused, color) { onLesson(-1) }
        }
    }
}

@Composable
private fun HeaderButton(text: String, icon: ImageVector?, onColor: Boolean, color: Color, onClick: () -> Unit) {
    Row(
        Modifier.heightIn(min = 44.dp).clip(RoundedCornerShape(12.dp))
            .background(if (onColor) Color.White.copy(alpha = 0.18f) else color.copy(alpha = 0.10f))
            .clickable(role = Role.Button, onClick = onClick).padding(horizontal = 12.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        if (icon != null) {
            Icon(icon, contentDescription = null, tint = if (onColor) Color.White else color, modifier = Modifier.size(16.dp))
            Spacer(Modifier.width(6.dp))
        }
        Text(text, style = MaterialTheme.typography.labelLarge, color = if (onColor) Color.White else color)
    }
}

@Composable
private fun LessonNode(index: Int, count: Int, state: NodeState, color: Color, current: Boolean, onClick: () -> Unit) {
    val size: Dp = if (current) 76.dp else 64.dp
    val (face, base) = when (state) {
        NodeState.LOCKED -> Line to Color(0xFFC9D0DB)
        else -> color to lerp(color, Color.Black, 0.3f)
    }
    val icon = when (state) { NodeState.DONE -> Icons.Default.Check; NodeState.OPEN -> Icons.Default.Star; NodeState.LOCKED -> Icons.Default.Lock }
    val description = "Pelajaran ${index + 1}, " + when (state) {
        NodeState.DONE -> "selesai, ketuk untuk mengulang"
        NodeState.OPEN -> "ketuk untuk mulai"
        NodeState.LOCKED -> "terkunci"
    }
    val pulse = if (current) {
        val t = rememberInfiniteTransition(label = "pulse")
        t.animateFloat(1f, 1.06f, infiniteRepeatable(tween(900, easing = FastOutSlowInEasing), RepeatMode.Reverse), label = "scale").value
    } else 1f

    Column(horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(8.dp)) {
        if (current) {
            Text(
                "MULAI",
                Modifier.clip(RoundedCornerShape(10.dp)).background(MaterialTheme.colorScheme.surface)
                    .border(2.dp, color, RoundedCornerShape(10.dp)).padding(horizontal = 10.dp, vertical = 5.dp),
                style = MaterialTheme.typography.labelMedium, fontWeight = FontWeight.ExtraBold, color = color
            )
        }
        Box(
            Modifier.scale(pulse).then(if (current) Modifier.clip(CircleShape).background(color.copy(alpha = 0.14f)).padding(7.dp) else Modifier),
            contentAlignment = Alignment.Center
        ) {
            Box(Modifier.size(size, size + 5.dp)) {
                Box(Modifier.align(Alignment.BottomCenter).size(size).clip(CircleShape).background(base))
                Box(
                    Modifier.align(Alignment.TopCenter).size(size).clip(CircleShape).background(face)
                        .clickable(role = Role.Button, onClick = onClick)
                        .semantics { contentDescription = description },
                    contentAlignment = Alignment.Center
                ) {
                    Icon(icon, contentDescription = null, tint = if (state == NodeState.LOCKED) Muted else Color.White, modifier = Modifier.size(if (current) 32.dp else 28.dp))
                }
            }
        }
        if (current) Text("Pelajaran ${index + 1} · $count soal", style = MaterialTheme.typography.labelMedium, color = Muted)
    }
}

