package com.belajar.cpns.ui.belajar

import androidx.activity.compose.BackHandler
import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.slideInVertically
import androidx.compose.animation.togetherWith
import androidx.compose.foundation.ExperimentalFoundationApi
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.relocation.BringIntoViewRequester
import androidx.compose.foundation.relocation.bringIntoViewRequester
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.Backspace
import androidx.compose.material.icons.filled.Check
import androidx.compose.material.icons.filled.Close
import androidx.compose.material.icons.filled.LocalFireDepartment
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material.icons.filled.Star
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.lerp
import androidx.compose.ui.hapticfeedback.HapticFeedbackType
import androidx.compose.ui.platform.LocalHapticFeedback
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.semantics.stateDescription
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel
import com.belajar.cpns.data.model.AnswerOption
import com.belajar.cpns.data.model.Question
import com.belajar.cpns.data.model.Subtest
import com.belajar.cpns.domain.Exercise
import com.belajar.cpns.domain.Exercises
import com.belajar.cpns.ui.AppViewModelProvider
import com.belajar.cpns.ui.components.ExplanationView
import com.belajar.cpns.ui.components.MonoText
import com.belajar.cpns.ui.components.OptionView
import com.belajar.cpns.ui.components.StemView
import com.belajar.cpns.ui.components.formatClock
import com.belajar.cpns.ui.theme.Fail
import com.belajar.cpns.ui.theme.FailTint
import com.belajar.cpns.ui.theme.Ink
import com.belajar.cpns.ui.theme.Line
import com.belajar.cpns.ui.theme.Mono
import com.belajar.cpns.ui.theme.Muted
import com.belajar.cpns.ui.theme.Pass
import com.belajar.cpns.ui.theme.PassTint
import com.belajar.cpns.ui.theme.Primary
import com.belajar.cpns.ui.theme.PrimaryTint
import com.belajar.cpns.ui.theme.Warn
import com.belajar.cpns.ui.theme.WarnTint
import com.belajar.cpns.ui.theme.color
import com.belajar.cpns.ui.theme.tint
import kotlinx.coroutines.delay

// Teks hijau/merah di atas latar tint dibuat lebih gelap supaya kontrasnya cukup.
private val PassText = Color(0xFF166B45)
private val PassButton = Color(0xFF187A4E)
private val FailText = Color(0xFFA8322F)
private val WarnText = Color(0xFF8A5606)

@Composable
fun LessonScreen(
    onExit: () -> Unit,
    onRestart: (() -> Unit)?,
    viewModel: LessonViewModel = viewModel(factory = AppViewModelProvider.Factory)
) {
    val s by viewModel.ui.collectAsStateWithLifecycle()
    // Kuis dan latihan tersimpan otomatis, jadi langsung keluar; pelajaran jalur minta konfirmasi dulu.
    val close = { if (s.summary != null || s.empty) onExit() else if (s.resumable) viewModel.exit(onExit) else viewModel.requestExit() }
    BackHandler { close() }

    when {
        s.loading -> Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) { CircularProgressIndicator() }
        s.empty -> Column(Modifier.fillMaxSize().padding(24.dp), verticalArrangement = Arrangement.Center, horizontalAlignment = Alignment.CenterHorizontally) {
            Text("Belum ada soal untuk pelajaran ini.", style = MaterialTheme.typography.titleMedium)
            Spacer(Modifier.height(16.dp))
            BigButton("KEMBALI", Primary, onClick = onExit)
        }
        s.summary != null -> LessonDone(s, onContinue = onExit, onRestart = onRestart)
        else -> LessonBody(s, viewModel, onClose = close)
    }

    if (s.confirmExit) {
        AlertDialog(
            onDismissRequest = viewModel::dismissExit,
            title = { Text("Keluar dari pelajaran?") },
            text = { Text("Jawaban di pelajaran ini tidak disimpan dan pelajaran belum dihitung selesai.") },
            confirmButton = { TextButton(onClick = { viewModel.exit(onExit) }) { Text("Keluar", color = Fail) } },
            dismissButton = { TextButton(onClick = viewModel::dismissExit) { Text("Lanjut belajar") } }
        )
    }
}

@OptIn(ExperimentalFoundationApi::class)
@Composable
private fun LessonBody(s: LessonUiState, vm: LessonViewModel, onClose: () -> Unit) {
    val e = s.exercise ?: return
    val accent = e.question.subtest.color()
    val haptics = LocalHapticFeedback.current
    val scroll = rememberScrollState()
    val explain = remember { BringIntoViewRequester() }
    LaunchedEffect(e, s.isRetry) { scroll.scrollTo(0) }
    LaunchedEffect(s.checked) {
        if (s.checked) {
            haptics.performHapticFeedback(if (s.outcome?.correct == true) HapticFeedbackType.TextHandleMove else HapticFeedbackType.LongPress)
            delay(150)
            explain.bringIntoView()
        }
    }

    Column(Modifier.fillMaxSize().background(MaterialTheme.colorScheme.surface).statusBarsPadding()) {
        TopBar(s, accent, onClose = onClose)
        Column(Modifier.weight(1f).verticalScroll(scroll).padding(horizontal = 20.dp, vertical = 12.dp), verticalArrangement = Arrangement.spacedBy(14.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(prompt(e), style = MaterialTheme.typography.labelMedium, fontWeight = FontWeight.ExtraBold, color = darker(accent), modifier = Modifier.weight(1f))
                if (s.isRetry) {
                    Row(Modifier.clip(RoundedCornerShape(8.dp)).background(WarnTint).padding(horizontal = 8.dp, vertical = 4.dp), verticalAlignment = Alignment.CenterVertically) {
                        Icon(Icons.Default.Refresh, contentDescription = null, tint = Warn, modifier = Modifier.size(14.dp))
                        Spacer(Modifier.width(4.dp))
                        Text("Ulangi", style = MaterialTheme.typography.labelSmall, color = WarnText)
                    }
                }
            }
            when (e) {
                is Exercise.Choice -> ChoiceBody(e.question, s, vm::choose)
                is Exercise.TrueFalse -> TrueFalseBody(e, s, accent, vm::judge)
                is Exercise.TypeAnswer -> TypeBody(e, s, vm::type, vm::backspace)
                is Exercise.PickBetter -> PickBody(e, s, vm::choose)
            }
            if (s.checked && e.question.explanation.isNotBlank()) {
                ExplanationView(
                    e.question,
                    Modifier.clip(RoundedCornerShape(16.dp)).background(MaterialTheme.colorScheme.background)
                        .padding(14.dp).bringIntoViewRequester(explain)
                )
            }
        }
        AnimatedContent(
            targetState = s.checked,
            transitionSpec = { (slideInVertically { it / 2 } + fadeIn()) togetherWith fadeOut() },
            label = "feedback"
        ) { checked ->
            if (checked) Feedback(s, e, onNext = vm::next)
            else Column(Modifier.fillMaxWidth().navigationBarsPadding().padding(horizontal = 20.dp, vertical = 14.dp)) {
                BigButton("PERIKSA", Primary, enabled = s.canCheck, onClick = vm::check)
            }
        }
    }
}

private fun prompt(e: Exercise): String = when (e) {
    is Exercise.Choice -> if (e.question.subtest == Subtest.TKP) "PILIH RESPONS PALING TEPAT" else "PILIH JAWABAN YANG TEPAT"
    is Exercise.TrueFalse -> "BENAR ATAU SALAH?"
    is Exercise.TypeAnswer -> "KETIK JAWABANMU"
    is Exercise.PickBetter -> "MANA RESPONS YANG LEBIH TEPAT?"
}

private fun darker(c: Color): Color = lerp(c, Color.Black, 0.18f)

@Composable
private fun TopBar(s: LessonUiState, accent: Color, onClose: () -> Unit) {
    val progress by animateFloatAsState(s.progress, label = "progress")
    Row(Modifier.fillMaxWidth().padding(start = 8.dp, end = 20.dp, top = 6.dp, bottom = 4.dp), verticalAlignment = Alignment.CenterVertically) {
        IconButton(onClick = onClose) { Icon(Icons.Default.Close, contentDescription = "Keluar dari pelajaran", tint = Muted) }
        Box(
            Modifier.weight(1f).height(12.dp).clip(RoundedCornerShape(6.dp)).background(Line)
                .semantics { contentDescription = "Kemajuan pelajaran ${(s.progress * 100).toInt()} persen" }
        ) {
            Box(Modifier.fillMaxWidth(progress.coerceIn(0f, 1f)).fillMaxHeight().clip(RoundedCornerShape(6.dp)).background(accent))
        }
        Spacer(Modifier.width(10.dp))
        if (s.perQuestionSec > 0 && !s.checked) {
            val low = s.secondsLeft <= 10
            Box(
                Modifier.clip(RoundedCornerShape(999.dp)).background(if (low) FailTint else WarnTint).padding(horizontal = 9.dp, vertical = 4.dp)
                    .semantics { contentDescription = "Sisa waktu ${s.secondsLeft} detik" }
            ) { MonoText("0:%02d".format(s.secondsLeft), size = 13, color = if (low) FailText else WarnText) }
        } else Row(Modifier.width(40.dp), verticalAlignment = Alignment.CenterVertically) {
            if (s.combo >= 2) {
                Icon(Icons.Default.LocalFireDepartment, contentDescription = "${s.combo} benar berturut-turut", tint = Warn, modifier = Modifier.size(16.dp))
                Spacer(Modifier.width(2.dp))
                MonoText("${s.combo}", size = 14, color = WarnText)
            }
        }
    }
}

// ---------- Bentuk soal ----------

@Composable
private fun ChoiceBody(q: Question, s: LessonUiState, onPick: (String) -> Unit) {
    StemView(q)
    val tkp = q.subtest == Subtest.TKP
    Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
        q.options.forEach { op ->
            val isKey = op.score == q.maxScore
            val mine = op.key == s.choice
            val tone = when {
                !s.checked -> if (mine) Tone.SELECTED else Tone.IDLE
                isKey -> Tone.PASS
                mine && s.outcome?.correct == true -> Tone.WARN
                mine -> Tone.FAIL
                else -> Tone.MUTED
            }
            OptionCard(
                tone = tone,
                badge = if (s.checked && tkp) "${op.score}" else op.key,
                enabled = !s.checked,
                onClick = { onPick(op.key) },
                description = "Opsi ${op.key}"
            ) {
                OptionView(q, op.text, bold = s.checked && isKey)
                if (s.checked && op.rationale.isNotBlank() && (tkp || isKey || mine)) {
                    Spacer(Modifier.height(4.dp))
                    Text(op.rationale, style = MaterialTheme.typography.bodySmall, color = tone.text)
                }
            }
        }
    }
}

@Composable
private fun TrueFalseBody(e: Exercise.TrueFalse, s: LessonUiState, accent: Color, onJudge: (Boolean) -> Unit) {
    StemView(e.question)
    Column(
        Modifier.fillMaxWidth().clip(RoundedCornerShape(16.dp)).background(e.question.subtest.tint()).padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(6.dp)
    ) {
        Text("Jawaban yang ditawarkan", style = MaterialTheme.typography.labelMedium, color = darker(accent))
        OptionView(e.question, e.shown.text, bold = true)
    }
    Text("Apakah ini jawaban yang tepat?", style = MaterialTheme.typography.bodyMedium, color = Muted)
    Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
        listOf(true to "Benar", false to "Salah").forEach { (value, label) ->
            val mine = s.judgement == value
            val right = value == e.shownIsKey
            val tone = when {
                !s.checked -> if (mine) Tone.SELECTED else Tone.IDLE
                right -> Tone.PASS
                mine -> Tone.FAIL
                else -> Tone.MUTED
            }
            Box(Modifier.weight(1f)) {
                ChunkyChoice(tone, enabled = !s.checked, onClick = { onJudge(value) }, description = label) {
                    Icon(if (value) Icons.Default.Check else Icons.Default.Close, contentDescription = null, tint = tone.text, modifier = Modifier.size(20.dp))
                    Spacer(Modifier.width(8.dp))
                    Text(label, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.ExtraBold, color = tone.text)
                }
            }
        }
    }
}

@Composable
private fun TypeBody(e: Exercise.TypeAnswer, s: LessonUiState, onKey: (Char) -> Unit, onBack: () -> Unit) {
    StemView(e.question)
    val tone = when { !s.checked -> Tone.SELECTED; s.outcome?.correct == true -> Tone.PASS; else -> Tone.FAIL }
    Row(
        Modifier.fillMaxWidth().heightIn(min = 60.dp).clip(RoundedCornerShape(14.dp)).background(tone.bg)
            .border(2.dp, tone.border, RoundedCornerShape(14.dp)).padding(horizontal = 16.dp)
            .semantics { contentDescription = "Jawabanmu ${s.typed.ifEmpty { "kosong" }}" },
        verticalAlignment = Alignment.CenterVertically
    ) {
        Text("Jawaban", style = MaterialTheme.typography.labelLarge, color = Muted)
        Spacer(Modifier.weight(1f))
        if (e.answer.prefix.isNotEmpty()) Text(e.answer.prefix + " ", fontFamily = Mono, fontSize = 22.sp, color = Muted)
        Text(s.typed.ifEmpty { "…" }, fontFamily = Mono, fontSize = 26.sp, fontWeight = FontWeight.SemiBold, color = if (s.typed.isEmpty()) Line else tone.text)
        if (e.answer.suffix.isNotEmpty()) Text(" " + e.answer.suffix, fontFamily = Mono, fontSize = 18.sp, color = Muted)
    }
    val keys = listOf("1", "2", "3", "4", "5", "6", "7", "8", "9", ",", "0", "⌫")
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        keys.chunked(3).forEach { row ->
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                row.forEach { k ->
                    Box(
                        Modifier.weight(1f).height(52.dp).clip(RoundedCornerShape(12.dp)).border(2.dp, Line, RoundedCornerShape(12.dp))
                            .background(MaterialTheme.colorScheme.surface)
                            .clickable(enabled = !s.checked, role = Role.Button) { if (k == "⌫") onBack() else onKey(k.single()) }
                            .semantics { contentDescription = when (k) { "⌫" -> "Hapus satu angka"; "," -> "Koma"; else -> k } },
                        contentAlignment = Alignment.Center
                    ) {
                        if (k == "⌫") Icon(Icons.AutoMirrored.Filled.Backspace, contentDescription = null, tint = if (s.checked) Line else Ink)
                        else Text(k, fontFamily = Mono, fontSize = 22.sp, fontWeight = FontWeight.SemiBold, color = if (s.checked) Line else Ink)
                    }
                }
            }
        }
        Box(
            Modifier.fillMaxWidth().height(44.dp).clip(RoundedCornerShape(12.dp)).background(MaterialTheme.colorScheme.surfaceVariant)
                .clickable(enabled = !s.checked, role = Role.Button) { onKey('-') }
                .semantics { contentDescription = "Ganti tanda plus atau minus" },
            contentAlignment = Alignment.Center
        ) { Text("± tanda negatif", style = MaterialTheme.typography.labelLarge, color = if (s.checked) Line else Muted) }
    }
}

@Composable
private fun PickBody(e: Exercise.PickBetter, s: LessonUiState, onPick: (String) -> Unit) {
    StemView(e.question)
    Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
        listOf(e.first, e.second).forEachIndexed { i, op ->
            val mine = op.key == s.choice
            val better = op.score == maxOf(e.first.score, e.second.score)
            val tone = when {
                !s.checked -> if (mine) Tone.SELECTED else Tone.IDLE
                better -> Tone.PASS
                mine -> Tone.FAIL
                else -> Tone.MUTED
            }
            ResponseCard(op, "RESPONS ${"AB"[i]}" + if (s.checked && mine) " · PILIHANMU" else "", tone, s.checked, enabled = !s.checked) { onPick(op.key) }
        }
    }
}

// ---------- Komponen ----------

private enum class Tone(val bg: Color, val border: Color, val text: Color, val badgeBg: Color, val badgeText: Color) {
    IDLE(Color.White, Line, Ink, Color(0xFFEEF1F6), Muted),
    SELECTED(PrimaryTint, Primary, Color(0xFF234AB8), Primary, Color.White),
    PASS(PassTint, Pass, PassText, PassButton, Color.White),
    WARN(WarnTint, Warn, WarnText, Warn, Color.White),
    FAIL(FailTint, Fail, FailText, Fail, Color.White),
    MUTED(Color.White, Line, Muted, Color(0xFFEEF1F6), Muted)
}

@Composable
private fun OptionCard(tone: Tone, badge: String, enabled: Boolean, onClick: () -> Unit, description: String, content: @Composable ColumnScope.() -> Unit) {
    Row(
        Modifier.fillMaxWidth().heightIn(min = 52.dp).clip(RoundedCornerShape(14.dp)).background(tone.bg)
            .border(2.dp, tone.border, RoundedCornerShape(14.dp))
            .clickable(enabled = enabled, role = Role.RadioButton, onClick = onClick)
            .semantics { stateDescription = description + if (tone == Tone.SELECTED) ", dipilih" else "" }
            .padding(12.dp),
        verticalAlignment = Alignment.Top
    ) {
        Box(Modifier.size(28.dp).clip(RoundedCornerShape(8.dp)).background(tone.badgeBg), contentAlignment = Alignment.Center) {
            MonoText(badge, size = 14, color = tone.badgeText)
        }
        Spacer(Modifier.width(12.dp))
        Column(Modifier.weight(1f).padding(top = 3.dp), content = content)
    }
}

@Composable
private fun ChunkyChoice(tone: Tone, enabled: Boolean, onClick: () -> Unit, description: String, content: @Composable () -> Unit) {
    val edge = if (tone == Tone.IDLE || tone == Tone.MUTED) Line else tone.border
    Box(Modifier.fillMaxWidth().height(68.dp)) {
        Box(Modifier.fillMaxWidth().height(64.dp).align(Alignment.BottomCenter).clip(RoundedCornerShape(16.dp)).background(edge))
        Row(
            Modifier.fillMaxWidth().height(64.dp).align(Alignment.TopCenter).clip(RoundedCornerShape(16.dp)).background(tone.bg)
                .border(2.dp, edge, RoundedCornerShape(16.dp))
                .clickable(enabled = enabled, role = Role.RadioButton, onClick = onClick)
                .semantics { stateDescription = description + if (tone == Tone.SELECTED) ", dipilih" else "" },
            horizontalArrangement = Arrangement.Center, verticalAlignment = Alignment.CenterVertically
        ) { content() }
    }
}

@Composable
private fun ResponseCard(op: AnswerOption, label: String, tone: Tone, revealed: Boolean, enabled: Boolean, onClick: () -> Unit) {
    Column(
        Modifier.fillMaxWidth().clip(RoundedCornerShape(16.dp)).background(tone.bg).border(2.dp, tone.border, RoundedCornerShape(16.dp))
            .clickable(enabled = enabled, role = Role.RadioButton, onClick = onClick).padding(14.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Text(label, style = MaterialTheme.typography.labelMedium, fontWeight = FontWeight.ExtraBold, color = if (tone == Tone.IDLE) Muted else tone.text, modifier = Modifier.weight(1f))
            if (revealed) {
                Box(Modifier.clip(RoundedCornerShape(8.dp)).background(tone.badgeBg).padding(horizontal = 9.dp, vertical = 3.dp)) {
                    MonoText("Skor ${op.score}", size = 13, color = tone.badgeText)
                }
            }
        }
        Text(op.text, style = MaterialTheme.typography.bodyLarge, fontWeight = if (revealed && tone == Tone.PASS) FontWeight.SemiBold else FontWeight.Normal)
        if (revealed && op.rationale.isNotBlank()) Text(op.rationale, style = MaterialTheme.typography.bodySmall, color = if (tone == Tone.PASS) PassText else Muted)
    }
}

@Composable
private fun Feedback(s: LessonUiState, e: Exercise, onNext: () -> Unit) {
    val o = s.outcome ?: return
    val q = e.question
    val tkp = q.subtest == Subtest.TKP
    val partial = o.correct && tkp && o.score in 1 until q.maxScore
    val (bg, text, button) = when {
        partial -> Triple(WarnTint, WarnText, Warn)
        o.correct -> Triple(PassTint, PassText, PassButton)
        else -> Triple(FailTint, FailText, Fail)
    }
    val title = when {
        s.timedOut -> "Waktu habis"
        partial -> "Cukup baik"
        o.correct && tkp -> "Tepat!"
        o.correct -> "Benar!"
        else -> "Kurang tepat"
    }
    val key = Exercises.key(q)
    Column(Modifier.fillMaxWidth().background(bg).navigationBarsPadding().padding(start = 20.dp, end = 20.dp, top = 16.dp, bottom = 14.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Box(Modifier.size(36.dp).clip(CircleShape).background(button), contentAlignment = Alignment.Center) {
                Icon(if (o.correct) Icons.Default.Check else Icons.Default.Close, contentDescription = null, tint = Color.White, modifier = Modifier.size(20.dp))
            }
            Spacer(Modifier.width(12.dp))
            Column {
                Text(title, style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.ExtraBold, color = text)
                val detail = when {
                    partial -> "Skor ${o.score}. Respons skor 5 ditandai hijau."
                    tkp && !o.correct -> "Skor ${o.score}. Respons terbaik ditandai hijau."
                    !o.correct && e is Exercise.TypeAnswer -> "Jawaban tepat: ${e.answer.display}"
                    s.timedOut && e is Exercise.Choice -> "Jawaban yang tepat ditandai hijau."
                    !o.correct && e is Exercise.TrueFalse && q.group != "figural" -> "Jawaban tepat: ${key.text}"
                    !o.correct && e is Exercise.TrueFalse -> "Jawaban yang ditawarkan ${if (e.shownIsKey) "memang tepat" else "bukan jawaban yang tepat"}."
                    else -> null
                }
                if (detail != null) Text(detail, style = MaterialTheme.typography.bodyMedium, color = Ink)
            }
        }
        if (s.willRepeat) Text("Soal ini muncul lagi di akhir pelajaran.", style = MaterialTheme.typography.bodySmall, color = Muted)
        BigButton("LANJUT", button, onClick = onNext)
    }
}

/** Tombol lebar dengan bayangan bawah, gaya tombol utama di pelajaran. */
@Composable
private fun BigButton(text: String, color: Color, enabled: Boolean = true, onClick: () -> Unit) {
    val face = if (enabled) color else Line
    val edge = if (enabled) lerp(color, Color.Black, 0.3f) else Color(0xFFC9D0DB)
    Box(Modifier.fillMaxWidth().height(56.dp)) {
        Box(Modifier.fillMaxWidth().height(52.dp).align(Alignment.BottomCenter).clip(RoundedCornerShape(14.dp)).background(edge))
        Box(
            Modifier.fillMaxWidth().height(52.dp).align(Alignment.TopCenter).clip(RoundedCornerShape(14.dp)).background(face)
                .clickable(enabled = enabled, role = Role.Button, onClick = onClick),
            contentAlignment = Alignment.Center
        ) {
            Text(text, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.ExtraBold, letterSpacing = 0.6.sp, color = if (enabled) Color.White else Muted)
        }
    }
}

// ---------- Selesai ----------

@Composable
private fun LessonDone(s: LessonUiState, onContinue: () -> Unit, onRestart: (() -> Unit)?) {
    val sum = s.summary ?: return
    val accent = s.subtest.color()
    Column(
        Modifier.fillMaxSize().background(MaterialTheme.colorScheme.surface).statusBarsPadding().navigationBarsPadding().padding(horizontal = 20.dp),
        horizontalAlignment = Alignment.CenterHorizontally
    ) {
        Column(Modifier.weight(1f).verticalScroll(rememberScrollState()), horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(18.dp, Alignment.CenterVertically)) {
            Spacer(Modifier.height(24.dp))
            Box(Modifier.size(112.dp).clip(CircleShape).background(s.subtest.tint()), contentAlignment = Alignment.Center) {
                Box(Modifier.size(84.dp).clip(CircleShape).background(accent), contentAlignment = Alignment.Center) {
                    Icon(Icons.Default.Star, contentDescription = null, tint = Color.White, modifier = Modifier.size(44.dp))
                }
            }
            Column(horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(6.dp)) {
                Text(sum.title, style = MaterialTheme.typography.headlineMedium, textAlign = TextAlign.Center)
                Text(sum.subtitle, style = MaterialTheme.typography.bodyMedium, color = Muted, textAlign = TextAlign.Center)
            }
            Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                StatTile("XP", "+${sum.xp}", Primary, Color(0xFF234AB8), Modifier.weight(1f))
                StatTile("TEPAT", "${sum.accuracy}%", PassButton, PassText, Modifier.weight(1f))
                StatTile("WAKTU", formatClock(sum.seconds), Warn, WarnText, Modifier.weight(1f))
            }
            if (sum.breakdown.isNotEmpty()) {
                Column(
                    Modifier.fillMaxWidth().clip(RoundedCornerShape(14.dp)).border(1.dp, Line, RoundedCornerShape(14.dp)).padding(horizontal = 14.dp, vertical = 6.dp)
                ) {
                    sum.breakdown.forEach { line ->
                        Row(Modifier.fillMaxWidth().padding(vertical = 6.dp), verticalAlignment = Alignment.CenterVertically) {
                            Text(line.subtest.label, style = MaterialTheme.typography.titleSmall, color = line.subtest.color(), modifier = Modifier.weight(1f))
                            Text(line.text, style = MaterialTheme.typography.bodyMedium)
                        }
                    }
                }
            }
            InfoRow(Icons.Default.LocalFireDepartment, Warn, WarnTint, if (sum.streak > 0) "Streak ${sum.streak} hari. Satu pelajaran sehari sudah cukup menjaganya." else "Selesaikan satu pelajaran tiap hari untuk membangun streak.")
            if (sum.repeated > 0) {
                InfoRow(Icons.Default.Refresh, Muted, MaterialTheme.colorScheme.background, "${sum.repeated} soal salah di percobaan pertama masuk jadwal pengulangan di tab Latihan.")
            }
        }
        Column(Modifier.padding(top = 12.dp, bottom = 16.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            BigButton("LANJUT", accent, onClick = onContinue)
            if (onRestart != null) {
                TextButton(onClick = onRestart, modifier = Modifier.fillMaxWidth().heightIn(min = 48.dp)) {
                    Text("Ulangi pelajaran ini", style = MaterialTheme.typography.titleSmall, color = darker(accent))
                }
            }
        }
    }
}

@Composable
private fun StatTile(label: String, value: String, color: Color, valueColor: Color, modifier: Modifier) {
    Column(modifier.clip(RoundedCornerShape(14.dp)).border(2.dp, color, RoundedCornerShape(14.dp)), horizontalAlignment = Alignment.CenterHorizontally) {
        Text(label, Modifier.fillMaxWidth().background(color).padding(vertical = 5.dp), style = MaterialTheme.typography.labelSmall, fontWeight = FontWeight.ExtraBold, color = Color.White, textAlign = TextAlign.Center)
        Text(value, Modifier.padding(vertical = 12.dp), fontFamily = Mono, fontSize = 22.sp, fontWeight = FontWeight.SemiBold, color = valueColor)
    }
}

@Composable
private fun InfoRow(icon: androidx.compose.ui.graphics.vector.ImageVector, tint: Color, bg: Color, text: String) {
    Row(Modifier.fillMaxWidth().clip(RoundedCornerShape(14.dp)).background(bg).padding(horizontal = 14.dp, vertical = 12.dp), verticalAlignment = Alignment.CenterVertically) {
        Icon(icon, contentDescription = null, tint = tint, modifier = Modifier.size(22.dp))
        Spacer(Modifier.width(12.dp))
        Text(text, style = MaterialTheme.typography.bodyMedium)
    }
}
