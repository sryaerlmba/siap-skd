package com.belajar.cpns.data.content

import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/** Menjaga agar bank soal yang dikirim di APK selalu terbaca penuh oleh aplikasi. */
class BankAssetTest {

    @Test
    fun `seluruh bank terbaca dan id unik`() {
        val json = File("src/main/assets/bank-soal.json").readText()
        val bank = BankParser.parseBank(json)
        assertEquals(JSONObject(json).getInt("count"), bank.questions.size)
        assertEquals(bank.questions.size, bank.questions.map { it.id }.toSet().size)
        assertTrue(bank.questions.all { it.options.size == 5 })
    }
}
