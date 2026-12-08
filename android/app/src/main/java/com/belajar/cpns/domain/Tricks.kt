package com.belajar.cpns.domain

/** Trik cepat per jenis soal TIU, tampil di bawah pembahasan. Ditulis pendek supaya terbaca dalam beberapa detik. */
object Tricks {
    private val BY_TAG = mapOf(
        "berhitung" to listOf(
            "Sederhanakan dulu sebelum menghitung: coret faktor yang sama di pembilang dan penyebut.",
            "Kali 25 = kali 100 lalu bagi 4. Kali 5 = kali 10 lalu bagi 2.",
            "a² − b² = (a − b)(a + b) dan a² + b² = (a + b)² − 2ab.",
            "Soal \"paling dekat\": bulatkan angkanya dulu, lalu pilih opsi terdekat."
        ),
        "deret_angka" to listOf(
            "Tulis selisih antarsuku. Belum berpola? Cari selisih tingkat dua, atau coba kali dan bagi.",
            "Cek deret loncat: suku ke-1, 3, 5 dan suku ke-2, 4, 6 bisa punya pola sendiri.",
            "Hafalkan kuadrat (1, 4, 9, 16, 25), kubik (1, 8, 27, 64), dan prima (2, 3, 5, 7, 11, 13).",
            "Deret huruf: ubah ke angka, A = 1 sampai Z = 26.",
            "Lewat 30 detik belum ketemu? Tebak, tandai ragu, lanjut."
        ),
        "perbandingan_kuantitatif" to listOf(
            "Ada variabel? Uji 2 sampai 3 nilai, termasuk 0, 1, pecahan, atau negatif bila diizinkan.",
            "Urutannya berubah saat nilai diganti? Jawabannya \"tidak dapat ditentukan\".",
            "Jangan pilih P = Q hanya karena bentuknya mirip. Hitung atau uji nilainya.",
            "Bandingkan pecahan dengan kali silang: a/b dan c/d, bandingkan a × d dengan b × c.",
            "Tiga data: ubah ke bentuk yang sama (desimal atau penyebut sama), lalu urutkan."
        ),
        "soal_cerita" to listOf(
            "Tulis yang diketahui sebagai satu persamaan sebelum menghitung.",
            "Kerja bersama: 1/t = 1/a + 1/b.",
            "Kecepatan rata-rata pulang-pergi = 2 × v₁ × v₂ ÷ (v₁ + v₂), bukan rata-rata biasa.",
            "Selisih umur dua orang selalu tetap dari tahun ke tahun.",
            "Himpunan: n(A ∪ B) = n(A) + n(B) − n(A ∩ B).",
            "Bingung menyusun persamaan? Masukkan opsi jawaban ke soal satu per satu."
        ),
        "silogisme" to listOf(
            "Semua A adalah B, dan x adalah A: pasti x adalah B.",
            "Jika p maka q, dan q tidak terjadi: pasti p tidak terjadi.",
            "Jika p maka q, dan q terjadi: belum tentu p. Pilih \"tidak dapat disimpulkan\" bila tak ada opsi lain yang pasti.",
            "Dua premis \"tidak ada\" tidak menghasilkan kesimpulan.",
            "Pakai isi premis saja, abaikan pengetahuan umum."
        ),
        "penalaran_induktif" to listOf(
            "Pilih kesimpulan yang didukung semua data, bukan sebagian.",
            "Waspadai \"semua\", \"pasti\", \"selalu\" kalau datanya hanya sampel.",
            "Tren: cek yang tetap itu selisihnya atau persentasenya.",
            "Klaim sebab-akibat butuh pembanding. Kalau kelompok pembanding naik sama besar, sebabnya hal lain.",
            "Sampel yang tidak acak tidak bisa mewakili semua orang."
        ),
        "analitis" to listOf(
            "Gambar tabel atau garis posisi dulu, isi syarat yang pasti lebih awal.",
            "Mulai dari syarat paling membatasi, misalnya \"di ujung\" atau \"tidak bersebelahan\".",
            "Soal \"pasti benar\": cari satu susunan sah yang menggugurkan opsi.",
            "Meja bundar: tetapkan satu orang sebagai patokan supaya putaran tidak dihitung dobel."
        ),
        "analogi_gambar" to listOf(
            "Bandingkan gambar 1 dan 2: apa yang berputar, bergeser, berubah isi, atau bertambah?",
            "Terapkan perubahan yang sama, ke arah yang sama, pada gambar 3.",
            "Lacak satu elemen dulu (misalnya kotak hitam), baru elemen lain."
        ),
        "serial" to listOf(
            "Lacak satu elemen dari gambar ke gambar: arah putar dan besar langkahnya.",
            "Pola bisa bergantian antara gambar ganjil dan genap.",
            "Putaran 45° per langkah kembali ke posisi awal setelah 8 langkah."
        ),
        "matriks" to listOf(
            "Baca per baris dulu, lalu per kolom. Jawaban harus cocok dengan keduanya.",
            "Cari atribut yang muncul tepat sekali di setiap baris: bentuk, isi, atau jumlah.",
            "Grid: coba aturan gabung, sel ketiga = gabungan sel pertama dan kedua, atau hanya bagian yang berbeda.",
            "Coret opsi yang hanya cocok dengan aturan baris tetapi tidak dengan kolom."
        )
    )

    fun forTag(tag: String): List<String> = BY_TAG[tag].orEmpty()
}
