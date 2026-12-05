package com.belajar.cpns.domain

import com.belajar.cpns.data.model.Subtest

/** Ringkasan soal untuk menyusun jalur belajar tanpa memuat isi soal. */
data class QuestionRef(val id: String, val subtest: Subtest, val group: String, val tag: String, val difficulty: Int)

data class PathLesson(val id: String, val tag: String, val index: Int, val questionIds: List<String>)

/** Satu unit = satu sub-materi (tag), berisi beberapa pelajaran pendek dari mudah ke sulit. */
data class PathUnit(
    val subtest: Subtest,
    val group: String,
    val tag: String,
    val title: String,
    val totalQuestions: Int,
    val lessons: List<PathLesson>
)

/**
 * Jalur belajar bergaya pelajaran pendek: tiap sub-materi dipecah jadi paling banyak [MAX_LESSONS]
 * pelajaran berisi [PER_LESSON] soal. Isi pelajaran tetap (bukan acak) supaya bisa diulang, dan
 * diurutkan dari soal mudah ke sulit. Soal sisanya dipakai latihan acak, kuis harian, dan tryout.
 */
object LearningPath {
    const val PER_LESSON = 8
    const val MAX_LESSONS = 5

    /** Urutan unit per subtes, dari dasar ke penerapan. Tag yang tidak tercantum ditaruh di akhir. */
    private val ORDER = listOf(
        "pancasila", "uud_1945", "nkri", "bhinneka_tunggal_ika",
        "sejarah_pergerakan", "proklamasi_kemerdekaan", "identitas_nasional", "wawasan_nusantara",
        "antikorupsi", "kode_etik_asn", "konflik_kepentingan",
        "dasar_hukum", "nilai_bela_negara", "sishankamrata",
        "ejaan", "kata_baku", "kalimat_efektif", "paragraf", "pemahaman_bacaan",
        "berhitung", "deret_angka", "perbandingan_kuantitatif", "soal_cerita",
        "silogisme", "penalaran_induktif", "analitis",
        "serial", "analogi_gambar", "matriks",
        "pelayanan_publik", "jejaring_kerja", "sosial_budaya", "tik", "profesionalisme", "anti_radikalisme"
    )
    private val RANK = ORDER.withIndex().associate { it.value to it.index }

    private val TITLES = mapOf(
        "uud_1945" to "UUD 1945",
        "nkri" to "NKRI dan ketatanegaraan",
        "bhinneka_tunggal_ika" to "Bhinneka Tunggal Ika",
        "kode_etik_asn" to "Kode etik ASN",
        "dasar_hukum" to "Dasar hukum bela negara",
        "nilai_bela_negara" to "Nilai bela negara",
        "sishankamrata" to "Sishankamrata",
        "deret_angka" to "Deret angka dan huruf",
        "penalaran_induktif" to "Penalaran induktif",
        "analogi_gambar" to "Analogi gambar",
        "matriks" to "Penalaran matriks",
        "serial" to "Serial gambar",
        "pemahaman_bacaan" to "Pemahaman bacaan",
        "tik" to "Adaptasi TIK",
        "anti_radikalisme" to "Anti radikalisme"
    )

    fun title(tag: String): String = TITLES[tag] ?: tagLabel(tag)

    fun lessonId(tag: String, index: Int): String = "$tag:$index"

    fun build(refs: List<QuestionRef>): List<PathUnit> =
        refs.groupBy { it.tag }.values.map(::unit)
            .sortedWith(compareBy({ it.subtest.ordinal }, { RANK[it.tag] ?: Int.MAX_VALUE }, { it.tag }))

    private fun unit(items: List<QuestionRef>): PathUnit {
        val first = items.first()
        val count = (items.size / PER_LESSON).coerceIn(1, MAX_LESSONS)
        val take = if (items.size < PER_LESSON) items.size else count * PER_LESSON
        // Sampel tetap (urutan hash id) supaya tingkat kesulitan ikut proporsional, lalu urutkan mudah ke sulit.
        val chosen = items.sortedBy { mix(it.id) }.take(take).sortedWith(compareBy({ it.difficulty }, { mix(it.id) }))
        val lessons = chosen.chunked(if (items.size < PER_LESSON) items.size else PER_LESSON).mapIndexed { i, chunk ->
            PathLesson(lessonId(first.tag, i), first.tag, i, chunk.map { it.id })
        }
        return PathUnit(first.subtest, first.group, first.tag, title(first.tag), items.size, lessons)
    }

    private fun mix(id: String): Int = id.hashCode() * -1640531535
}
