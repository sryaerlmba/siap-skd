package com.belajar.cpns.ui.components

import org.junit.Assert.assertEquals
import org.junit.Test

class MathFormatTest {
    @Test
    fun `pecahan memakai garis pecahan tipografis, desimal dan tanggal tidak tersentuh`() {
        assertEquals("Hasil dari 3⁄4 + 5⁄6 adalah", formatMath("Hasil dari 3/4 + 5/6 adalah").text)
        assertEquals("2 1⁄3 × 1 2⁄7", formatMath("2 1/3 × 1 2/7").text)
        assertEquals("0,6 + 20%", formatMath("0,6 + 20%").text)
        assertEquals("17/08/1945", formatMath("17/08/1945").text)
    }

    @Test
    fun `pangkat jadi superskrip tanpa tanda pangkat`() {
        val a = formatMath("27^(2/3) + 16^(3/4)")
        assertEquals("272⁄3 + 163⁄4", a.text)
        assertEquals(2, a.spanStyles.size)
        assertEquals("x2 + y3", formatMath("x^2 + y^3").text)
    }

    @Test
    fun `pecahan bersusun hanya untuk pecahan sungguhan`() {
        assertEquals(listOf("3" to "4", "5" to "6"), parseMath("Hasil dari 3/4 + 5/6 adalah").fractions)
        assertEquals(emptyList<Pair<String, String>>(), parseMath("Kecepatan 36 km/jam pada 17/08/1945, dan/atau Rp120.000/kg").fractions)
        assertEquals(listOf("x" to "2"), parseMath("Nilai x/2 adalah").fractions)
        assertEquals(emptyList<Pair<String, String>>(), parseMath("Menurut UU 23/2014 dan KepmenPANRB 674/2026").fractions)
        // Bilangan campuran dirapatkan: "2 1/3" -> "2" lalu pecahan tanpa spasi.
        val mixed = parseMath("2 1/3")
        assertEquals(listOf("1" to "3"), mixed.fractions)
        assertEquals("21/3", mixed.text.text)
    }

    @Test
    fun `pecahan materi bertipografi, nomor peraturan tetap`() {
        assertEquals("³⁄₄ bagian dan ¹²⁄₂₅", prettyFractions("3/4 bagian dan 12/25"))
        assertEquals("UU 25/2009 dan 17/08/1945", prettyFractions("UU 25/2009 dan 17/08/1945"))
    }

    @Test
    fun `pangkat pecahan tetap superskrip dan tanda kali dirapikan`() {
        val p = parseMath("27^(2/3) + 60% x 700")
        assertEquals(emptyList<Pair<String, String>>(), p.fractions)
        assertEquals("272⁄3 + 60% × 700", p.text.text)
    }
}
