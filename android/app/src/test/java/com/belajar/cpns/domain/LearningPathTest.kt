package com.belajar.cpns.domain

import com.belajar.cpns.data.content.BankParser
import com.belajar.cpns.data.model.Subtest
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File
import kotlin.random.Random

class LearningPathTest {

    private fun refs(tag: String, n: Int, subtest: Subtest = Subtest.TWK) =
        List(n) { QuestionRef("$tag-%04d".format(it + 1), subtest, "g", tag, it % 3 + 1) }

    @Test
    fun `unit dipecah jadi pelajaran 8 soal, paling banyak 5`() {
        val units = LearningPath.build(refs("pancasila", 120) + refs("paragraf", 10) + refs("konflik_kepentingan", 5))
        val byTag = units.associateBy { it.tag }
        assertEquals(5, byTag.getValue("pancasila").lessons.size)
        assertTrue(byTag.getValue("pancasila").lessons.all { it.questionIds.size == 8 })
        assertEquals(1, byTag.getValue("paragraf").lessons.size)
        assertEquals(8, byTag.getValue("paragraf").lessons[0].questionIds.size)
        // Kurang dari 8 soal: satu pelajaran berisi semuanya.
        assertEquals(listOf(5), byTag.getValue("konflik_kepentingan").lessons.map { it.questionIds.size })
    }

    @Test
    fun `urutan unit mengikuti kurikulum dan isi pelajaran tetap`() {
        val input = refs("paragraf", 10) + refs("pancasila", 20) + refs("serial", 16, Subtest.TIU) + refs("tik", 16, Subtest.TKP)
        val a = LearningPath.build(input)
        val b = LearningPath.build(input.shuffled(Random(3)))
        assertEquals(listOf("pancasila", "paragraf", "serial", "tik"), a.map { it.tag })
        assertEquals(a, b)
        assertEquals("pancasila:1", a[0].lessons[1].id)
    }

    @Test
    fun `pelajaran berurutan dari mudah ke sulit tanpa soal ganda`() {
        val unit = LearningPath.build(refs("nkri", 100)).single()
        val diff = refs("nkri", 100).associate { it.id to it.difficulty }
        val order = unit.lessons.flatMap { it.questionIds }
        assertEquals(order.size, order.toSet().size)
        assertEquals(order.map { diff.getValue(it) }.sorted(), order.map { diff.getValue(it) })
    }

    @Test
    fun `bank asli menghasilkan jalur untuk semua tag dan semua bentuk soal`() {
        val qs = BankParser.parseBank(File("src/main/assets/bank-soal.json").readText()).questions
        val units = LearningPath.build(qs.map { QuestionRef(it.id, it.subtest, it.group, it.tag, it.difficulty) })
        assertEquals(qs.map { it.tag }.toSet(), units.map { it.tag }.toSet())
        assertEquals(qs.map { it.tag }.toSet().size, units.size)
        val byId = qs.associateBy { it.id }
        val all = units.flatMap { u -> u.lessons.flatMap { l -> Exercises.build(l.questionIds.map { byId.getValue(it) }, Random(7)) } }
        assertTrue(all.any { it is Exercise.TypeAnswer })
        assertTrue(all.any { it is Exercise.TrueFalse })
        assertTrue(all.any { it is Exercise.PickBetter })
        // Setiap soal ketik punya kunci angka yang cocok dengan teks kuncinya sendiri.
        all.filterIsInstance<Exercise.TypeAnswer>().forEach { e ->
            assertTrue(e.question.id, e.answer.matches(e.answer.value.toPlainString().replace('.', ',')))
        }
    }
}
