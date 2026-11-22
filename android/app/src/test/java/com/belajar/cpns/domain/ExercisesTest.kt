package com.belajar.cpns.domain

import com.belajar.cpns.data.model.AnswerOption
import com.belajar.cpns.data.model.Question
import com.belajar.cpns.data.model.Subtest
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.math.BigDecimal
import kotlin.random.Random

class ExercisesTest {

    private fun q(subtest: Subtest, tag: String, stem: String, texts: List<String>, scores: List<Int>, difficulty: Int = 2) = Question(
        id = "$tag-0001", subtest = subtest, group = "g", tag = tag, stem = stem,
        options = texts.indices.map { AnswerOption("ABCDE"[it].toString(), texts[it], scores[it], "") },
        explanation = "", difficulty = difficulty, source = ""
    )

    private val cerita = q(Subtest.TIU, "soal_cerita", "Usia ayah sekarang adalah ...", listOf("30 tahun", "35 tahun", "47,5 tahun", "50 tahun", "55 tahun"), listOf(0, 0, 0, 0, 5))
    private val tkp = q(Subtest.TKP, "tik", "Sistem baru diterapkan di kantor ...", listOf("a", "b", "c", "d", "e"), listOf(3, 5, 1, 4, 2))
    private val twk = q(Subtest.TWK, "pancasila", "Sila ketiga Pancasila berbunyi ...", listOf("v", "w", "x", "y", "z"), listOf(0, 5, 0, 0, 0))

    @Test
    fun `angka format Indonesia terbaca`() {
        val rp = NumericAnswer.parse("Rp204.000")!!
        assertEquals(0, rp.value.compareTo(BigDecimal(204000))); assertEquals("Rp", rp.prefix)
        val th = NumericAnswer.parse("47,5 tahun")!!
        assertEquals(0, th.value.compareTo(BigDecimal("47.5"))); assertEquals("tahun", th.suffix)
        assertEquals(0, NumericAnswer.parse("−34")!!.value.compareTo(BigDecimal(-34)))
        assertEquals(0, NumericAnswer.parse("1.920")!!.value.compareTo(BigDecimal(1920)))
        assertNull(NumericAnswer.parse("3/4"))
        assertNull(NumericAnswer.parse("07.45"))
        assertNull(NumericAnswer.parse("Selasa"))
        assertTrue(rp.matches("204000")); assertTrue(rp.matches("204.000")); assertFalse(rp.matches("20400"))
        assertTrue(th.matches("47,5")); assertFalse(th.matches("")); assertFalse(th.matches("-"))
    }

    @Test
    fun `soal pilih dari opsi tidak dijadikan soal ketik`() {
        assertNotNull(Exercises.typeable(cerita))
        assertNull(Exercises.typeable(cerita.copy(stem = "Nilai yang paling dekat dengan 49,8 × 20,3 adalah ...")))
        assertNull(Exercises.typeable(cerita.copy(stem = "Bilangan berikut yang habis dibagi 7 adalah ...")))
        assertNotNull(Exercises.typeable(cerita.copy(tag = "deret_angka", stem = "Suku berikutnya dari 2, 4, 8 adalah ...")))
        assertNull(Exercises.typeable(cerita.copy(tag = "perbandingan_kuantitatif")))
    }

    @Test
    fun `bentuk soal sesuai subtes`() {
        repeat(200) { seed ->
            val r = Random(seed)
            val tkpEx = Exercises.forQuestion(tkp, 3, r)
            assertTrue(tkpEx is Exercise.Choice || tkpEx is Exercise.PickBetter)
            if (tkpEx is Exercise.PickBetter) assertTrue(tkpEx.first.score == 5 || tkpEx.second.score == 5)
            val twkEx = Exercises.forQuestion(twk, 3, r)
            assertTrue(twkEx is Exercise.Choice || twkEx is Exercise.TrueFalse)
            assertTrue(Exercises.forQuestion(twk, 0, r) is Exercise.Choice)
        }
    }

    @Test
    fun `penilaian tiap bentuk soal`() {
        assertEquals(Outcome(true, "B", 5), Exercises.evaluate(Exercise.Choice(twk), Response.Key("B")))
        assertEquals(Outcome(false, "A", 0), Exercises.evaluate(Exercise.Choice(twk), Response.Key("A")))
        // TKP: skor 4 dianggap cukup tepat, skor 3 belum.
        assertTrue(Exercises.evaluate(Exercise.Choice(tkp), Response.Key("D")).correct)
        assertFalse(Exercises.evaluate(Exercise.Choice(tkp), Response.Key("A")).correct)

        val shownKey = Exercise.TrueFalse(twk, twk.options[1])
        val shownWrong = Exercise.TrueFalse(twk, twk.options[0])
        assertEquals(Outcome(true, "B", 5), Exercises.evaluate(shownKey, Response.Judgement(true)))
        assertEquals(Outcome(false, null, 0), Exercises.evaluate(shownKey, Response.Judgement(false)))
        assertEquals(Outcome(false, "A", 0), Exercises.evaluate(shownWrong, Response.Judgement(true)))
        assertEquals(Outcome(true, "B", 5), Exercises.evaluate(shownWrong, Response.Judgement(false)))

        val typed = Exercise.TypeAnswer(cerita, NumericAnswer.parse("55 tahun")!!)
        assertEquals(Outcome(true, "E", 5), Exercises.evaluate(typed, Response.Typed("55")))
        assertEquals(Outcome(false, null, 0), Exercises.evaluate(typed, Response.Typed("50")))

        val pick = Exercise.PickBetter(tkp, tkp.options[1], tkp.options[0])
        assertEquals(Outcome(true, "B", 5), Exercises.evaluate(pick, Response.Key("B")))
        assertEquals(Outcome(false, "A", 3), Exercises.evaluate(pick, Response.Key("A")))
    }

    @Test
    fun `soal salah diulang di akhir, paling banyak dua kali`() {
        val tf = Exercise.TrueFalse(twk, twk.options[0])
        val queue = LessonQueue(listOf(Exercise.Choice(tkp), tf))
        queue.answer(true); queue.advance()            // soal 1 benar
        queue.answer(false); queue.advance()           // soal 2 salah -> diulang sebagai pilihan ganda
        assertTrue(queue.isRetry)
        assertTrue(queue.current is Exercise.Choice)
        assertEquals(0.5f, queue.progress)
        queue.answer(false); queue.advance()           // salah lagi -> diulang sekali lagi
        queue.answer(false); queue.advance()           // jatah habis -> dianggap selesai
        assertTrue(queue.finished)
        assertEquals(1f, queue.progress)
        assertEquals(3, queue.mistakes)
    }
}
