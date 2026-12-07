# Catatan review bank soal v2026.11

1.100 soal, semua berstatus `draft`. Validator (`validate.py`) dan empat skrip cek TIU lolos. Yang tercatat di sini adalah hal yang **tidak bisa dicek mesin** dan ditandai sendiri oleh penulis tiap file. Prioritaskan ini saat review manusia; ubah `status` ke `reviewed` per soal setelah dicek.

## Cara kerja review

1. Buka file per subtes, cari id yang disebut di bawah.
2. TKP: cek urutan skor 5 sampai 1 masuk akal; kalau menukar dua skor, pastikan tetap 1-2-3-4-5 lengkap dan perbarui `rationale`.
3. TWK: cek fakta dan nomor pasal di `source` ke teks aturan (peraturan.bpk.go.id, jdih).
4. Jalankan `python validate.py` setelah mengedit.

## TKP: kunci yang rawan subjektif

Kunci resmi BKN tidak pernah dipublikasikan. Skor di bank ini dirancang dari prinsip BerAKHLAK, UU 25/2009, dan pola pembahasan publik (lihat `materi/tkp.md` bagian A). Pola yang paling sering diperdebatkan:

| Pola | Keputusan di bank ini | Soal yang terkena |
| --- | --- | --- |
| Rekan melanggar: ingatkan dulu vs langsung lapor atasan | "Ingatkan dulu, lapor bila berlanjut" = 5; "langsung lapor dengan bukti" = 4. Kecuali ancaman nyata/uang negara besar, lapor jalur resmi = 5 | profesionalisme (mobil dinas, toko daring, daftar hadir fiktif, pungli RS, pengadaan), pelayanan_publik-0022, jejaring_kerja-0004/0015/0031 |
| Gratifikasi: tolak langsung vs terima lalu lapor UPG | Bila bisa ditolak tanpa mempermalukan = tolak (5). Bila sudah terlanjur diterima/keluarga = lapor UPG (5), tolak = 4 | sosial_budaya-0070, profesionalisme (parsel, tiket konser) |
| Lapor atasan tanpa dialog dulu | 3 atau 2 bila masalah masih bisa dibicarakan; 4 bila ancaman nyata | jejaring_kerja-0004/0015, anti_radikalisme-0012/0045/0059 (4 vs 3) |
| Skor 1 vs 2: main hakim sendiri vs diam | Tidak konsisten antar soal, sengaja mengikuti konteks | anti_radikalisme-0016/0075 vs 0031/0046 |
| Koreksi atasan di forum saat itu vs setelahnya | Saat itu, santun = 5; setelah rapat = 4 | jejaring_kerja-0033, sosial_budaya-0031 |
| Adat vs kesetaraan gender / protokol | Menghormati adat tanpa mengorbankan tugas = 5 | sosial_budaya-0043, 0074 |
| Beda skor 4 dan 5 hanya satu unsur tambahan | Jalur resmi yang lebih lengkap = 5 | tik-0017/0041/0042/0060/0063/0067/0074 |
| Komitmen tugas vs hak pribadi (hari libur, lembur tak dibayar) | Menolak = 2, mengikuti kebiasaan kunci TKP | profesionalisme (beberapa soal) |
| Benturan kepentingan: layani sendiri sesuai SOP vs serahkan ke rekan | Layani sendiri sesuai SOP = 5 | pelayanan_publik-0070 |

Pola tebakan yang sudah dinetralkan: kunci bukan lagi opsi terpanjang (rata-rata "asal pilih terpanjang" 2,96 sampai 3,37 per file, di bawah PG 3,69). Yang belum dinetralkan: opsi terpendek jarang skor 5 (tik: 2 dari 75), jadi peserta yang menghindari opsi terpendek sedikit diuntungkan. Perbaiki bertahap saat review.

## TWK: fakta dan nomor pasal yang ditulis dari ingatan

Kunci tidak memakai fakta bertanda "(perlu verifikasi)" di materi, tetapi beberapa nomor pasal di `source`/`explanation` belum dicocokkan ke teks aturan.

| File | Id | Yang perlu dicek |
| --- | --- | --- |
| twk-pancasila | 0013, 0014, 0016 | UU 24/2009 Pasal 48 (materi hanya menyebut 46-49) |
| twk-pancasila | 0013 | "kiri atas" untuk beringin memakai sudut pandang Garuda, bukan pembaca |
| twk-pancasila | 0015 | Makna rantai bulat/persegi: apakah ada di UU 24/2009 |
| twk-pancasila | 0021 | Tanggal pembentukan PPKI 7 Agustus 1945 |
| twk-pancasila | 0027, 0029, 0051 | Kunci sila bisa diperdebatkan (1 vs 2, 2 vs 5) |
| twk-uud1945 | 0002 | UUDS 1950 Pasal 134 (tugas Konstituante) |
| twk-uud1945 | 0004, 0005 | Penpres 3/1960; suara Konstituante tidak capai 2/3 |
| twk-uud1945 | 0052 | Pasal 28I ayat 1 vs Putusan MK 065/PUU-II/2004 |
| twk-nkri | banyak | Nomor pasal: UU 7/2017 Ps 186 & 196, UU 17/2014 Ps 79(3), UU 22/2004 Ps 6, UU 15/2006 Ps 4-5, UU 12/2011 Ps 64(1a)(1b), UU 5/1983 Ps 2, UNCLOS Ps 17/33/57 |
| twk-nkri | 0043 | TAP MPR IV/1973 sebagai asal Wawasan Nusantara di GBHN |
| twk-nkri | 0021 | Pengganti hakim MK diajukan lembaga pengusul: dari praktik, bukan pasal UU MK |
| twk-nasionalisme | wawasan_nusantara-0002, 0003 | "Landasan visional" dan asas solidaritas: dari buku PKn, tidak ada di materi |
| twk-nasionalisme | identitas_nasional-0001 | Klasifikasi fundamental/instrumental/alamiah (skema buku berbeda-beda) |
| twk-nasionalisme | beberapa `source` | Keppres 316/1959; UU 24/2009 Ps 33/36/38; Perpres 16/2018 jo. 12/2021; UU 3/2014; UU 5/2017 |
| twk-integritas-belanegara | kode_etik_asn-0002 | Bunyi persis UU 20/2023 Pasal 24 ("pemerintah" vs "pemerintahan yang sah") |
| twk-integritas-belanegara | antikorupsi-0009, 0010 | Peraturan KPK 1/2026: Rp1,5 juta/tahun per pemberi atau total; tenggat 20 vs 30 hari kerja |
| twk-integritas-belanegara | kode_etik_asn-0005 | Netralitas medsos diatur SKB, bukan UU 20/2023 |
| twk-integritas-belanegara | sishankamrata-0002, 0004 | Rujukan "UU 3/2002 Ps 1 angka 2" untuk ciri sishankamrata; Komcad usia 18-35 dan latihan 3 bulan |
| twk-bhinneka-bahasa | bhinneka-0005, 0007, 0008, 0015 | PP 66/1951; Keppres 6/2000 mencabut Inpres 14/1967; UU 24/2009 Ps 24 dan Ps 36(3) |
| twk-bhinneka-bahasa | ejaan-0006, 0008; kalimat_efektif-0004; kata_baku-0006 | Diftong ei di PUEBI 2015; "kacang bogor" huruf kecil; "dibahas oleh kami" dianggap tidak baku; "mengonsumsi/menyosialisasikan" |
| twk-bhinneka-bahasa | bhinneka-0012 | "Penerimaan terhadap tradisi" vs "toleransi" |

## TIU: catatan

Semua kunci numerik, silogisme, analitis, dan figural sudah dibuktikan dengan skrip (`check-tiu-*.py`). Yang tersisa adalah soal rasa:

| File | Id | Catatan |
| --- | --- | --- |
| tiu-numerik-a | deret_angka-0041 | Pola prima x n, mungkin terlalu sulit untuk 60 detik |
| tiu-numerik-a | deret_angka-0034, 0042 | Deret huruf memutar setelah Z |
| tiu-numerik-a | berhitung-0004, 0006, 0017, 0026, 0036; deret-0009, 0011, 0045 | Pengecoh agak lemah atau tampilan opsi mencolok (pecahan di antara bulat, `27^(2/3)` butuh render superskrip) |
| tiu-numerik-b | perbandingan_kuantitatif-0005, 0013, 0020, 0027, 0034, 0040 | Kunci E (relasi khusus) padahal D juga bisa dibela; ikuti konvensi CAT |
| tiu-numerik-b | soal_cerita-0014, 0015, 0019, 0043, 0049, 0050 | Pengecoh lemah |
| tiu-numerik-b | soal_cerita-0002 | Jarak Jakarta-Cirebon 210 km adalah perkiraan |
| tiu-verbal | analogi-0027, 0035 | Relasi intensitas dan sebab-akibat ekonomi, rawan debat |
| tiu-verbal | analitis-0004, 0020, 0026 | Meja bundar: kanan = berlawanan arah jarum jam (konvensi tiu.md) |
| tiu-verbal | analitis-0013 | Teka-teki pembohong, bukan urutan/posisi |

## Catatan untuk aplikasi

- **Figural** memakai notasi teks, `image` null. Stem diawali `[grid]` atau `[bentuk]`. Aturan render lengkap ada di laporan agen; ringkasnya: grid 3x3 dengan `.` kosong, `#` kotak hitam, `o` lingkaran, `x` silang, `/` dan `\` diagonal, `^` segitiga tegak; bentuk ditulis `bentuk=...; isi=...; rotasi=...; titik=...; panah=...; ukuran=...; garis=...` dengan default putih/0/tanpa/sedang. Lihat `check-tiu-figural.py` untuk parser referensi.
- **Perbandingan kuantitatif** memakai format opsi baku A "P > Q", B "P < Q", C "P = Q", D "tidak dapat ditentukan", E relasi khusus.
- `bank-soal.json` = gabungan 16 file dengan metadata `version`, `generatedAt`, `count`. Bangun ulang dengan skrip gabung bila file sumber diedit.
- Untuk 10 paket tryout tanpa pengulangan dan kuis harian, bank ini cukup untuk sekitar 10 tryout + 2 minggu kuis harian. Target berikutnya 2.200 soal.

## Batch 2 (15 November 2026)

Batch 2 menambah 1.100 soal (id melanjutkan batch 1, file berakhiran `-2`), sehingga bank berisi 2.200 soal. Semua file lolos `validate.py`; kunci TIU dibuktikan dengan `check-tiu-*-2.py`. Fakta TWK ditulis dari ingatan model dan belum dicocokkan dengan naskah resmi, jadi daftar di bawah adalah prioritas tinjauan manusia. File `tkp-*-2.json` dan `tiu-numerik-a-2.json` tidak punya catatan khusus selain yang sudah dicek validator.

| File | Id | Catatan |
| --- | --- | --- |
| twk-pancasila-2 | pancasila-0098 | Butir "memelihara ketertiban dunia" dikunci ke sila ketiga (versi 45 butir); banyak peserta menebak sila kedua |
| twk-pancasila-2 | pancasila-0074, 0075, 0066 | Inpres 12/1968, bunyi Dekrit 5 Juli 1959, dan peran Hatta pagi 18 Agustus: cocokkan dengan sumber |
| twk-pancasila-2 | pancasila-0099, 0109, 0111 | Soal kasus; sila lain bisa dibela (sila 4, 2, 5) |
| twk-uud1945-2 | uud_1945-0068, 0070 | Tanggal Perubahan Ketiga (9 November 2001; sebagian sumber menulis 10 November) dan Pasal 6A ayat (4) dari Perubahan Keempat |
| twk-uud1945-2 | uud_1945-0084, 0091 | Bunyi Pasal 9 ayat (2) dan Pasal 23E ayat (2): cocokkan dengan naskah |
| twk-uud1945-2 | uud_1945-0099, 0111, 0063 | Soal kasus/tafsir dengan frasa "paling langsung" |
| twk-nkri-2 | nkri-0085, 0086 | Putusan MK 93/PUU-XV/2017 ("dihentikan" dimaknai "ditunda") dan 138/PUU-VII/2009 (Perppu): cek nomor putusan |
| twk-nkri-2 | nkri-0071, 0072, 0082 | Nomor pasal UU 2/2002, UU 23/2014, dan status UU 2/2021 sebagai perubahan kedua UU Otsus Papua |
| twk-nasionalisme-2 | identitas_nasional-0013, 0014, 0019 | Nomor pasal UU 24/2009 (Pasal 4, 28, 55); frasa "dengan juru bahasa" adalah tambahan penulis |
| twk-nasionalisme-2 | wawasan_nusantara-0011, 0012, 0014 | Unsur wadah/isi/tata laku berbeda antarbuku; asas "kesetiaan terhadap kesepakatan" dekat dengan "kerja sama" |
| twk-nasionalisme-2 | proklamasi_kemerdekaan-0019, 0020 | Kantor berita Domei, RRI 11 September 1945, dan nama gubernur pertama |
| twk-integritas-belanegara-2 | kode_etik_asn-0008, 0012 | Fungsi ASN di UU 20/2023 dan larangan sewenang-wenang di PP 94/2021 Pasal 5: cek rumusan |
| twk-integritas-belanegara-2 | sishankamrata-0008, 0012; dasar_hukum-0012, 0013 | Pemberontakan bersenjata = ancaman militer (TNI); usia Komcad 18-35; nomor ayat UU 3/2002 dan UU 23/2019 |
| twk-integritas-belanegara-2 | konflik_kepentingan-0005, 0006 | Rujukan UU 30/2014 ditulis tanpa angka/ayat |
| twk-bhinneka-bahasa-2 | bhinneka_tunggal_ika-0018, 0019, 0020 | PP 66/1951 Pasal 5, UU 24/2009 Pasal 46, tipologi integrasi vertikal/horizontal |
| twk-bhinneka-bahasa-2 | paragraf-0007; kalimat_efektif-0008; kata_baku-0009; ejaan-0009 | Paragraf campuran vs deduktif; "di mana" dan "antara ... dengan"; "hierarkis"; huruf miring vs tanda petik menurut EYD V |
| tiu-numerik-b-2 | perbandingan_kuantitatif-0050, 0063 | P >= Q dikunci D; |m| vs m dikunci E (P² = Q²) |
| tiu-numerik-b-2 | soal_cerita-0071, 0077, 0098; 0084, 0099 | Tafsir cerita (promo kelipatan, anak sudah lahir, "sejak awal menabung"); dua pengecoh lemah |
| tiu-verbal-2 | analogi-0040, 0048, 0062, 0063 | Relasi rawan debat (intensitas, kekurangan-akibat, anggota-kumpulan, benda-sifat) |
| tiu-verbal-2 | silogisme-0058, 0061, 0067 | Kunci "Tidak dapat ditarik kesimpulan" sah secara logika tetapi berlawanan dengan intuisi |
| tiu-figural-2 | analogi_gambar-0028, 0029, 0034, 0038, 0046, 0048; serial-0026, 0047 | Aturan baru: geser sel melingkar dan geser satu sel di tepi grid; nilai kewajarannya untuk peserta |
| tiu-figural-2 | serial-0040, 0045; ketidaksamaan-0021, 0036, 0037 | Kesan visual pada bangun simetris; kunci menonjol karena dua ciri sekaligus. Lihat hasil gambar di aplikasi |

## Kisi-kisi 2026 (7 Desember 2026)

KepmenPANRB 674/2026 menghapus analogi kata dan ketidaksamaan gambar (110 soal dipindah ke `arsip-2024/`) dan menambah penalaran induktif, penalaran matriks, perbandingan kuantitatif tiga data, serta menegaskan pemahaman bacaan dan adaptasi TIK. 245 soal baru ditulis; bank menjadi 2.335 soal. Kunci TIU dicek skrip `check-tiu-penalaran-*.py` dan `check-tiu-perbandingan-tiga-data.py`.

| File | Id | Catatan |
| --- | --- | --- |
| tiu-penalaran-induktif | penalaran_induktif-0035, 0024, 0064 | Perkiraan 60% vs pertambahan tetap; konsep kembali ke rata-rata; bias cara memilih responden |
| tiu-penalaran-induktif | penalaran_induktif-0014, 0018, 0019, 0068 | Pengecoh yang terdengar mungkin; anggapan Sabtu pagi libur sekolah |
| tiu-penalaran-induktif | penalaran_induktif-0009, 0029 s.d. 0042 | Soal tren terasa dekat dengan numerik; putuskan apakah tetap di verbal |
| tiu-penalaran-matriks | matriks (semua) | Bentuk soal resmi belum ada; cek tampilan kotak 3 x 3 di HP, terutama aturan gabungan/selisih grid |
| tiu-perbandingan-tiga-data | perbandingan_kuantitatif-0120, 0113, 0111 | Kunci "tidak dapat ditentukan" dan syarat yang tersirat |
| tiu-perbandingan-tiga-data | perbandingan_kuantitatif-0097, 0114 | Definisi keliling setengah lingkaran; baris R panjang |
| twk-pemahaman-bacaan | pemahaman_bacaan-0019, 0020, 0022, 0028 | Kata "semua" di kunci tersirat; soal asumsi dan sikap penulis agak subjektif |
| twk-pemahaman-bacaan | pemahaman_bacaan-0040, 0012, 0002, 0006 | Data yang memperkuat dekat dengan klaim; simpulan data; letak kalimat utama |
| tkp-tik-3 | tik-0155, 0179, 0185, 0164, 0166 | Urutan skor 4 dan 5 (atau 3 dan 4) bisa diperdebatkan |
| tkp-tik-3 | tik-0172, 0180 | Skor 4 dan 5 hanya beda satu unsur |
