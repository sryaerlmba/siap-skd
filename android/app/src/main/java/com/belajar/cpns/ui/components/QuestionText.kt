package com.belajar.cpns.ui.components

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.outlined.Lightbulb
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.BaselineShift
import androidx.compose.ui.text.withStyle
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.belajar.cpns.data.model.Question
import com.belajar.cpns.data.model.Subtest
import com.belajar.cpns.domain.Tricks
import com.belajar.cpns.ui.theme.Mono
import com.belajar.cpns.ui.theme.Muted
import com.belajar.cpns.ui.theme.Primary
import com.belajar.cpns.ui.theme.PrimaryTint
import com.belajar.cpns.ui.theme.Warn
import com.belajar.cpns.ui.theme.WarnTint

/**
 * Teks soal, opsi, dan pembahasan yang ramah dibaca:
 * - TIU memakai MathText: pecahan bersusun, pangkat superskrip, tanda kali ×.
 * - Baris yang isinya angka dan simbol (deret, P = ..., Q = ...) ditampilkan monospace lebih besar.
 * - Stem figural [grid]/[bentuk]/[matriks] digambar lewat FiguralStemView.
 * - Pembahasan TIU dipecah per langkah dan diberi trik cepat per jenis soal.
 */
private val powerRe = Regex("(\\d+|\\))\\^\\(([^)]+)\\)|(\\d+|[a-z]|\\))\\^(\\d+)")
// Pecahan sederhana a/b; tanggal 17/08/1945 (dua garis miring) dibiarkan.
private val fractionRe = Regex("(?<![\\d,./])(\\d+)/(\\d+)(?![\\d/])")
private val numericLineRe = Regex("^[\\s\\d.,:;=+−\\-×÷*/%√∛^()?…,<>≤≥\\sPQR]+$")
private val sentenceBreak = Regex("(?<=[.!?])\\s+(?=[A-Z0-9(])")
private val WarnText = Color(0xFF8A5606)

/** Versi satu baris tanpa pecahan bersusun (garis pecahan ⁄), untuk teks yang tidak bisa memuat gambar sisipan. */
fun formatMath(text: String): AnnotatedString = buildAnnotatedString {
    var rest = text.replace(fractionRe) { m -> "${m.groupValues[1]}⁄${m.groupValues[2]}" }
    while (true) {
        val m = powerRe.find(rest) ?: break
        append(rest.substring(0, m.range.first))
        val base = m.groupValues[1].ifEmpty { m.groupValues[3] }
        val exp = m.groupValues[2].ifEmpty { m.groupValues[4] }
        append(base)
        withStyle(SpanStyle(baselineShift = BaselineShift.Superscript, fontSize = 11.sp, fontWeight = FontWeight.SemiBold)) { append(exp) }
        rest = rest.substring(m.range.last + 1)
    }
    append(rest)
}

private fun isNumericLine(line: String): Boolean =
    line.length >= 3 && numericLineRe.matches(line) && line.any { it.isDigit() }

/** Pembahasan dipecah per kalimat supaya langkah hitungnya terbaca satu per satu. */
fun explanationSteps(explanation: String): List<String> =
    explanation.trim().split(sentenceBreak).map { it.trim() }.filter { it.isNotEmpty() }

/** Teks stem untuk TWK/TIU/TKP. Figural digambar; baris numerik ditebalkan dan dibuat monospace. */
@Composable
fun StemView(question: Question, modifier: Modifier = Modifier) {
    val figural = remember(question.id) { if (question.group == "figural") parseFiguralStem(question.stem) else null }
    if (figural != null) {
        FiguralStemView(figural, modifier)
        return
    }
    val lines = remember(question.id) { question.stem.split("\n") }
    Column(modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(6.dp)) {
        lines.forEach { line ->
            when {
                question.subtest == Subtest.TIU && isNumericLine(line.trim()) ->
                    MathText(line.trim(), fontFamily = Mono, fontSize = 20.sp, fontWeight = FontWeight.SemiBold, style = MaterialTheme.typography.bodyLarge.copy(lineHeight = 30.sp))
                question.subtest == Subtest.TIU -> MathText(line, style = MaterialTheme.typography.bodyLarge)
                else -> Text(line, style = MaterialTheme.typography.bodyLarge)
            }
        }
    }
}

/** Isi satu opsi: gambar untuk figural, teks dengan notasi rapi untuk yang lain. */
@Composable
fun OptionView(question: Question, text: String, bold: Boolean, modifier: Modifier = Modifier) {
    val figure = remember(question.id, text) { if (question.group == "figural") Figure.parse(text) else null }
    when {
        // Kotak pembungkus menerima modifier (misalnya weight) supaya gambar tetap persegi, tidak ikut melebar.
        figure != null -> Box(modifier) { FigureView(figure, 84.dp) }
        question.subtest == Subtest.TIU && isNumericLine(text.trim()) ->
            MathText(text, modifier, fontFamily = Mono, fontSize = 17.sp, fontWeight = FontWeight.SemiBold)
        question.subtest == Subtest.TIU ->
            MathText(text, modifier, style = MaterialTheme.typography.bodyMedium, fontWeight = if (bold) FontWeight.SemiBold else FontWeight.Normal)
        else -> Text(
            text, modifier, style = MaterialTheme.typography.bodyMedium,
            fontWeight = if (bold) FontWeight.SemiBold else FontWeight.Normal
        )
    }
}

/**
 * Pembahasan: TIU per langkah bernomor dengan notasi matematika dan kotak trik cepat;
 * TWK dan TKP sebagai satu paragraf. Sumber pasal ditampilkan bila ada.
 */
@Composable
fun ExplanationView(question: Question, modifier: Modifier = Modifier) {
    if (question.explanation.isBlank()) return
    val tiu = question.subtest == Subtest.TIU
    val steps = remember(question.id) { if (tiu) explanationSteps(question.explanation) else listOf(question.explanation) }
    val tricks = remember(question.tag) { if (tiu) Tricks.forTag(question.tag) else emptyList() }
    Column(modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Text(if (question.subtest == Subtest.TKP) "Pola yang dinilai" else "Pembahasan", style = MaterialTheme.typography.titleSmall)
        when {
            tiu && steps.size > 1 -> steps.forEachIndexed { i, step ->
                Row(verticalAlignment = Alignment.Top) {
                    Box(Modifier.padding(top = 2.dp).size(22.dp).clip(CircleShape).background(PrimaryTint), contentAlignment = Alignment.Center) {
                        Text("${i + 1}", style = MaterialTheme.typography.labelMedium, color = Primary)
                    }
                    Spacer(Modifier.width(10.dp))
                    MathText(step, Modifier.weight(1f), style = MaterialTheme.typography.bodyLarge)
                }
            }
            tiu -> MathText(steps.first(), style = MaterialTheme.typography.bodyLarge)
            else -> Text(question.explanation, style = MaterialTheme.typography.bodyMedium)
        }
        if (tricks.isNotEmpty()) {
            Column(
                Modifier.fillMaxWidth().clip(RoundedCornerShape(12.dp)).background(WarnTint).padding(12.dp),
                verticalArrangement = Arrangement.spacedBy(6.dp)
            ) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Icon(Icons.Outlined.Lightbulb, contentDescription = null, tint = Warn, modifier = Modifier.size(18.dp))
                    Spacer(Modifier.width(6.dp))
                    Text("Trik cepat", style = MaterialTheme.typography.titleSmall, color = WarnText)
                }
                tricks.forEach { trick ->
                    Row(verticalAlignment = Alignment.Top) {
                        Text("•", style = MaterialTheme.typography.bodyMedium, color = WarnText, modifier = Modifier.padding(end = 8.dp))
                        MathText(trick, Modifier.weight(1f), style = MaterialTheme.typography.bodyMedium)
                    }
                }
            }
        }
        if (question.source.isNotBlank() && question.source != "ditulis sendiri") {
            Text("Sumber: ${question.source}", style = MaterialTheme.typography.bodySmall, color = Muted)
        }
    }
}
