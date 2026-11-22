package com.belajar.cpns.domain

import com.belajar.cpns.data.model.AnswerOption
import com.belajar.cpns.data.model.Question
import com.belajar.cpns.data.model.Subtest
import java.math.BigDecimal
import kotlin.random.Random

/** Bentuk soal di pelajaran. Semuanya dibangun dari soal bank yang sama, tanpa konten tambahan. */
sealed interface Exercise {
    val question: Question

    /** Pilihan ganda biasa, A sampai E. */
    data class Choice(override val question: Question) : Exercise

    /** Satu jawaban ditawarkan, peserta menilai tepat atau tidak. */
    data class TrueFalse(override val question: Question, val shown: AnswerOption) : Exercise {
        val shownIsKey: Boolean get() = shown.score == question.maxScore
    }

    /** Hitungan dengan jawaban angka: peserta mengetik sendiri, tanpa melihat opsi. */
    data class TypeAnswer(override val question: Question, val answer: NumericAnswer) : Exercise

    /** TKP: dua respons ditampilkan, pilih yang lebih tepat. Salah satunya selalu respons skor 5. */
    data class PickBetter(override val question: Question, val first: AnswerOption, val second: AnswerOption) : Exercise
}

sealed interface Response {
    data class Key(val key: String) : Response
    data class Judgement(val saysCorrect: Boolean) : Response
    data class Typed(val text: String) : Response
}

/**
 * Hasil satu jawaban. [recordedKey] adalah opsi yang dicatat ke statistik seolah dipilih di pilihan ganda,
 * supaya peta kekuatan dan antrian pengulangan tetap memakai satu ukuran.
 */
data class Outcome(val correct: Boolean, val recordedKey: String?, val score: Int)

/** Jawaban angka dalam format Indonesia: "1.920", "47,5 tahun", "Rp204.000", "−34". */
data class NumericAnswer(val value: BigDecimal, val prefix: String, val suffix: String, val display: String) {
    fun matches(input: String): Boolean = parseNumber(input)?.compareTo(value) == 0

    companion object {
        private val ANSWER = Regex("""^(Rp\s?)?([-−]?\d{1,3}(?:\.\d{3})+|[-−]?\d+)(?:,(\d+))?(\s*[A-Za-z%²³/ ]+)?$""")

        fun parse(text: String): NumericAnswer? {
            val t = text.trim()
            val m = ANSWER.matchEntire(t) ?: return null
            val whole = m.groupValues[2].replace(".", "").replace('−', '-')
            val frac = m.groupValues[3]
            val value = (if (frac.isEmpty()) whole else "$whole.$frac").toBigDecimalOrNull() ?: return null
            return NumericAnswer(value, m.groupValues[1].trim(), m.groupValues[4].trim(), t)
        }

        /** Masukan peserta: titik ribuan boleh ada atau tidak, koma sebagai desimal. */
        fun parseNumber(input: String): BigDecimal? {
            val t = input.trim().replace('−', '-').replace(" ", "")
            if (t.isEmpty() || t == "-") return null
            return t.replace(".", "").replace(',', '.').toBigDecimalOrNull()
        }
    }
}

object Exercises {
    private val TYPE_TAGS = setOf("berhitung", "deret_angka", "soal_cerita")

    /** Soal yang meminta memilih dari opsi (perkiraan, "kecuali", "paling") tidak bisa dijawab dengan mengetik. */
    private val CHOOSE_WORDS = Regex(
        """\b(berikut|kecuali|bukan|manakah|pilihan|di antara|terbesar|terkecil|paling|benar|salah|tidak)\b""",
        RegexOption.IGNORE_CASE
    )

    fun key(q: Question): AnswerOption = q.options.first { it.score == q.maxScore }

    fun typeable(q: Question): NumericAnswer? =
        if (q.subtest == Subtest.TIU && q.tag in TYPE_TAGS && !CHOOSE_WORDS.containsMatchIn(q.stem)) NumericAnswer.parse(key(q).text) else null

    fun build(questions: List<Question>, random: Random): List<Exercise> =
        questions.mapIndexed { i, q -> forQuestion(q, i, random) }

    /** Campuran bentuk soal. Soal pertama pelajaran tidak pernah benar/salah supaya pembukaannya jelas. */
    fun forQuestion(q: Question, position: Int, random: Random): Exercise {
        val key = key(q)
        if (q.subtest == Subtest.TKP) {
            return if (random.nextInt(100) < 40) pickBetter(q, key, random) else Exercise.Choice(q)
        }
        typeable(q)?.let { if (random.nextBoolean()) return Exercise.TypeAnswer(q, it) }
        if (position > 0 && random.nextInt(100) < 30) {
            val shown = if (random.nextBoolean()) key else q.options.filter { it.key != key.key }.random(random)
            return Exercise.TrueFalse(q, shown)
        }
        return Exercise.Choice(q)
    }

    /** Pengecoh makin dekat skornya dengan respons terbaik seiring tingkat kesulitan soal. */
    private fun pickBetter(q: Question, key: AnswerOption, random: Random): Exercise {
        val wanted = when (q.difficulty) { 1 -> setOf(1, 2); 2 -> setOf(2, 3); else -> setOf(3, 4) }
        val others = q.options.filter { it.key != key.key }
        val other = others.filter { it.score in wanted }.ifEmpty { others }.random(random)
        return if (random.nextBoolean()) Exercise.PickBetter(q, key, other) else Exercise.PickBetter(q, other, key)
    }

    /** Soal yang salah diulang di akhir pelajaran sebagai pilihan ganda, kecuali soal ketik tetap diketik. */
    fun retry(e: Exercise): Exercise = if (e is Exercise.TypeAnswer) e else Exercise.Choice(e.question)

    fun evaluate(e: Exercise, r: Response): Outcome {
        val q = e.question
        val key = key(q)
        return when {
            e is Exercise.Choice && r is Response.Key -> {
                val score = q.scoreFor(r.key)
                Outcome(if (q.subtest == Subtest.TKP) score >= 4 else score == q.maxScore, r.key, score)
            }
            e is Exercise.TrueFalse && r is Response.Judgement -> {
                val correct = r.saysCorrect == e.shownIsKey
                // Benar: anggap peserta mengenali kunci. Salah karena menerima pengecoh: catat pengecoh itu.
                val recorded = when { correct -> key.key; r.saysCorrect -> e.shown.key; else -> null }
                Outcome(correct, recorded, q.scoreFor(recorded))
            }
            e is Exercise.TypeAnswer && r is Response.Typed -> {
                val correct = e.answer.matches(r.text)
                Outcome(correct, if (correct) key.key else null, if (correct) q.maxScore else 0)
            }
            e is Exercise.PickBetter && r is Response.Key -> {
                val chosen = q.options.first { it.key == r.key }
                val other = if (chosen.key == e.first.key) e.second else e.first
                Outcome(chosen.score > other.score, chosen.key, chosen.score)
            }
            else -> Outcome(false, null, 0)
        }
    }
}

/**
 * Antrian satu pelajaran. Soal yang salah dimasukkan lagi ke belakang (paling banyak [maxRetries] kali),
 * jadi pelajaran selesai setelah semua soal pernah dijawab benar atau jatah ulangnya habis.
 */
class LessonQueue(initial: List<Exercise>, private val maxRetries: Int = 2) {
    val total: Int = initial.size
    private val items = initial.toMutableList()
    private val retries = mutableMapOf<String, Int>()

    var position: Int = 0
        private set
    var cleared: Int = 0
        private set
    var mistakes: Int = 0
        private set

    val current: Exercise? get() = items.getOrNull(position)
    val finished: Boolean get() = position >= items.size
    val isRetry: Boolean get() = position >= total
    val progress: Float get() = if (total == 0) 1f else cleared.toFloat() / total

    /** Mengembalikan true jika soal ini dijadwalkan muncul lagi di akhir pelajaran. */
    fun answer(correct: Boolean): Boolean {
        val e = current ?: return false
        if (correct) { cleared++; return false }
        mistakes++
        val n = retries[e.question.id] ?: 0
        if (n < maxRetries) {
            retries[e.question.id] = n + 1
            items += Exercises.retry(e)
            return true
        }
        cleared++
        return false
    }

    fun advance() { if (!finished) position++ }
}
