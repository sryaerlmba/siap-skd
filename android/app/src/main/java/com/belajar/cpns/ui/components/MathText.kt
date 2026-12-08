package com.belajar.cpns.ui.components

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.text.InlineTextContent
import androidx.compose.foundation.text.appendInlineContent
import androidx.compose.material3.LocalContentColor
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.Placeholder
import androidx.compose.ui.text.PlaceholderVerticalAlign
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.BaselineShift
import androidx.compose.ui.text.withStyle
import androidx.compose.ui.unit.TextUnit
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.em
import androidx.compose.ui.unit.isSpecified
import androidx.compose.ui.unit.sp

/**
 * Notasi matematika yang enak dibaca:
 * - pecahan `3/4`, `x/2` digambar bersusun (pembilang di atas garis, penyebut di bawah), bukan garis miring keyboard;
 *   bilangan campuran `2 1/3` dirapatkan; tanggal `17/08/1945`, satuan `km/jam`, dan nomor peraturan `UU 23/2014`
 *   (penyebut berupa tahun) dibiarkan;
 * - pangkat `x^2` dan `27^(2/3)` jadi superskrip;
 * - tanda kali `x` atau `*` di antara dua bilangan jadi `×`.
 */
data class MathParts(val text: AnnotatedString, val fractions: List<Pair<String, String>>)

private val fractionRe = Regex("(?<![\\w.,/])(\\d+|[a-zA-Z])/(?!(?:19|20)\\d\\d(?![\\w/]))(\\d+|[a-zA-Z])(?![\\w/])")
private val digitFractionRe = Regex("(?<![\\w.,/])(\\d+)/(?!(?:19|20)\\d\\d(?![\\w/]))(\\d+)(?![\\w/])")
private const val SUPER = "⁰¹²³⁴⁵⁶⁷⁸⁹"
private const val SUB = "₀₁₂₃₄₅₆₇₈₉"

/**
 * Pecahan angka dalam satu baris teks biasa jadi bentuk tipografis (3/4 -> ³⁄₄), untuk tempat yang tidak bisa
 * memuat pecahan bersusun, misalnya paragraf materi.
 */
fun prettyFractions(text: String): String = text.replace(digitFractionRe) { m ->
    m.groupValues[1].map { SUPER[it - '0'] }.joinToString("") + "⁄" + m.groupValues[2].map { SUB[it - '0'] }.joinToString("")
}
private val powerRe = Regex("(\\d+|[a-zA-Z]|\\))\\^\\(([^)]+)\\)|(\\d+|[a-zA-Z]|\\))\\^(\\d+)")
private val timesRe = Regex("(?<=[\\d%)])\\s+[x*]\\s+(?=[\\d(])")
private val mixedSpace = Regex("(\\d) $")

fun parseMath(source: String): MathParts {
    val text = source.replace(timesRe, " × ")
    val fractions = mutableListOf<Pair<String, String>>()
    val annotated = buildAnnotatedString {
        var i = 0
        while (i < text.length) {
            val f = fractionRe.find(text, i)
            val p = powerRe.find(text, i)
            val next = listOfNotNull(f, p).minByOrNull { it.range.first } ?: break
            var before = text.substring(i, next.range.first)
            if (next === f) {
                before = before.replace(mixedSpace, "$1") // 2 1/3 -> 2⅓
                append(before)
                val n = f.groupValues[1]
                val d = f.groupValues[2]
                appendInlineContent("f${fractions.size}", "$n/$d")
                fractions += n to d
            } else {
                append(before)
                val base = p!!.groupValues[1].ifEmpty { p.groupValues[3] }
                val exp = p.groupValues[2].ifEmpty { p.groupValues[4] }
                append(base)
                withStyle(SpanStyle(baselineShift = BaselineShift.Superscript, fontSize = 0.7.em, fontWeight = FontWeight.SemiBold)) {
                    append(exp.replace("/", "⁄"))
                }
            }
            i = next.range.last + 1
        }
        if (i < text.length) append(text.substring(i))
    }
    return MathParts(annotated, fractions)
}

/** Kalimat dengan pecahan dan pangkat. Pembaca layar membacanya sebagai "3 per 4". */
@Composable
fun MathText(
    text: String,
    modifier: Modifier = Modifier,
    style: TextStyle = MaterialTheme.typography.bodyMedium,
    color: Color = Color.Unspecified,
    fontWeight: FontWeight? = null,
    fontFamily: FontFamily? = null,
    fontSize: TextUnit = TextUnit.Unspecified
) {
    val parts = remember(text) { parseMath(text) }
    if (parts.fractions.isEmpty()) {
        Text(parts.text, modifier, color = color, fontSize = fontSize, fontWeight = fontWeight, fontFamily = fontFamily, style = style)
        return
    }
    val base = if (fontSize.isSpecified) fontSize else if (style.fontSize.isSpecified) style.fontSize else 16.sp
    val ink = if (color != Color.Unspecified) color else if (style.color != Color.Unspecified) style.color else LocalContentColor.current
    val inline = parts.fractions.mapIndexed { idx, (n, d) ->
        "f$idx" to InlineTextContent(
            Placeholder(
                width = (maxOf(n.length, d.length) * 0.62f + 0.5f).em,
                height = 1.9.em,
                placeholderVerticalAlign = PlaceholderVerticalAlign.Center
            )
        ) { Fraction(n, d, base * 0.72f, ink, fontWeight, fontFamily) }
    }.toMap()
    Text(
        parts.text,
        modifier.semantics { contentDescription = text.replace(fractionRe, "$1 per $2") },
        color = color, fontSize = fontSize, fontWeight = fontWeight, fontFamily = fontFamily, style = style,
        inlineContent = inline
    )
}

@Composable
private fun Fraction(n: String, d: String, size: TextUnit, color: Color, weight: FontWeight?, family: FontFamily?) {
    Column(Modifier.fillMaxSize(), horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.Center) {
        Text(n, fontSize = size, lineHeight = size * 1.05f, color = color, fontWeight = weight ?: FontWeight.Medium, fontFamily = family, maxLines = 1, softWrap = false)
        Box(Modifier.padding(vertical = 1.dp).fillMaxWidth(0.9f).height(1.3.dp).background(color))
        Text(d, fontSize = size, lineHeight = size * 1.05f, color = color, fontWeight = weight ?: FontWeight.Medium, fontFamily = family, maxLines = 1, softWrap = false)
    }
}
