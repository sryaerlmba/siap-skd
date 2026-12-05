## Penalaran Matriks

### Apa yang diuji

KepmenPANRB 674/2026 memasukkan penalaran matriks ke dalam kemampuan figural TIU, menggantikan soal ketidaksamaan gambar. Tujuannya:

> "penalaran matriks, dengan tujuan mengukur kemampuan individu dalam memahami pola melalui berbagai macam perspektif dan menentukan perspektif mana yang dapat menyelesaikan permasalahan yang dihadapi"

Soalnya berupa kotak 3 x 3 berisi delapan gambar. Sel kanan bawah kosong dan diberi tanda tanya. Tugasmu mencari gambar yang tepat untuk sel itu.

"Berbagai macam perspektif" berarti matriks bisa dibaca dari beberapa arah: per baris, per kolom, per diagonal, atau per atribut (bentuk, warna, arah, jumlah, posisi). "Menentukan perspektif mana" berarti memilih cara baca yang berlaku untuk semua baris atau semua kolom, bukan hanya cocok di satu tempat.

### Cara membaca soal di aplikasi

Gambar 1 sampai 3 adalah baris pertama, Gambar 4 sampai 6 baris kedua, Gambar 7 dan 8 baris ketiga, lalu sel tanda tanya. Jadi kolom pertama berisi Gambar 1, 4, 7, dan kolom ketiga berisi Gambar 3, 6, dan sel tanda tanya.

Di bab ini, matriks ditulis dengan notasi yang sama dengan bank soal:

| Notasi | Arti |
|---|---|
| Grid | Tiga baris tiga karakter: `.` kosong, `#` kotak hitam, `o` lingkaran, `x` silang, `/` dan `\` garis miring, `^` segitiga |
| Bentuk | `bentuk=...; isi=...; rotasi=...; titik=...; panah=...; ukuran=...; garis=...` |

Pada baris opsi, gambar grid ditulis satu baris dengan tanda `|` sebagai pemisah baris gambar. Contoh `#..|.#.|..#` adalah diagonal kotak hitam dari kiri atas ke kanan bawah.

### Jenis-jenis soal

1. **Perubahan per baris.** Dari kiri ke kanan, gambar diputar, digeser, ditambah elemen, atau diganti warnanya dengan langkah yang sama.
2. **Perubahan per kolom.** Sama seperti per baris, tetapi langkahnya dari atas ke bawah.
3. **Aturan baris dan kolom sekaligus.** Satu atribut mengikuti baris, atribut lain mengikuti kolom. Contoh: baris menentukan bangun, kolom menentukan warna.
4. **Sebaran tiap jenis.** Seperti sudoku kecil: setiap baris dan setiap kolom memuat tiga jenis gambar, masing-masing tepat satu kali. Kadang dua sebaran berjalan bersamaan, misalnya bangun dan warna.
5. **Gabungan dan selisih.** Gambar ketiga adalah hasil menumpuk dua gambar pertama. Aturan tumpukannya ada di tabel berikut.
6. **Pola hitung.** Jumlah titik, garis, atau simbol mengikuti hitungan: bertambah tetap, dijumlahkan, total per baris tetap, nomor baris dikali nomor kolom, atau sama dengan jumlah sisi bangun.

| Aturan tumpukan | Sel yang terisi di kedua gambar | Sel yang terisi di satu gambar |
|---|---|---|
| Gabungan | tetap terisi | tetap terisi |
| Selisih | menjadi kosong | tetap terisi |
| Irisan | tetap terisi | menjadi kosong |
| Pengurangan (pertama dikurangi kedua) | menjadi kosong | hanya isi gambar pertama yang tetap |
| Penjumlahan (o + o) | menjadi kotak hitam | tetap lingkaran |

Soal sulit biasanya memakai dua aturan sekaligus. Misalnya warna mengikuti kolom, sedangkan panah berputar per baris.

### Langkah mengerjakan

1. Lihat baris pertama. Tulis perubahannya dalam satu kalimat pendek, misalnya "putar 90 derajat searah jarum jam".
2. Uji kalimat itu pada baris kedua. Jika tidak cocok, aturannya bukan itu.
3. Jika baris tidak menjelaskan, ulangi dengan kolom, lalu dengan diagonal.
4. Pisahkan atribut. Periksa bentuk, warna, arah, jumlah, dan posisi satu per satu. Setiap atribut boleh punya aturan sendiri.
5. Cocokkan aturan dengan Gambar 7 ke Gambar 8 sebelum menentukan sel tanda tanya.
6. Bentuk jawabannya di kepala, lalu cari opsinya. Coret opsi yang salah di satu atribut saja.

### Jebakan umum

- **Hanya memakai aturan baris.** Pengecoh favorit benar untuk aturan baris, tetapi salah untuk aturan kolom. Selalu cek kolom ketiga juga.
- **Arah putar terbalik.** Searah jarum jam dan berlawanan arah jarum jam menghasilkan opsi yang mirip.
- **Kurang atau lebih satu langkah.** Opsi yang sama dengan Gambar 8 berarti "belum berubah". Opsi yang berubah dua kali berarti "kelebihan langkah".
- **Sebaran dikira putaran.** Tiga arah bangun dalam satu baris belum tentu putaran bertahap. Cek apakah baris kedua memakai langkah yang sama.
- **Sel yang bertumpuk.** Gabungan, selisih, dan irisan hanya berbeda pada sel yang terisi di kedua gambar. Lihat sel itu lebih dulu.
- **Garis miring ikut berputar.** Jika gambar diputar 90 derajat, garis `/` menjadi `\` dan sebaliknya.
- **Simetri.** Lingkaran yang diputar tampak sama, persegi yang diputar 90 derajat juga tampak sama. Aturan putaran selalu memakai bangun yang perubahannya terlihat, misalnya segitiga, trapesium, layang-layang, atau panah.
- **Kebetulan cocok.** Kolom ketiga saja bisa tampak seperti deret. Pastikan aturannya berlaku juga di kolom pertama dan kedua.

### Tips waktu

- Jatah sekitar 60 detik per soal. SKD berisi 110 soal dalam 100 menit, dan TIU 35 soal.
- Jika dalam 30 detik belum ada aturan yang cocok, tandai, pilih tebakan terbaik, lalu lanjut.
- Mulai dari atribut yang paling mudah dilihat: warna dan bentuk dulu, lalu arah, lalu jumlah.
- Jangan memeriksa kelima opsi satu per satu dari awal. Tentukan dulu jawabannya, lalu cari opsinya.

### Contoh soal

```
[matriks] Pilih gambar yang tepat untuk mengisi tanda ? pada matriks berikut.
Gambar 1:
#.#
.#.
...
Gambar 2:
...
###
...
Gambar 3:
..#
.##
...
Gambar 4:
.#.
.#.
.#.
Gambar 5:
#..
#..
#..
Gambar 6:
..#
...
.##
Gambar 7:
###
...
.#.
Gambar 8:
#..
.##
#..
Gambar yang tepat untuk mengisi tanda ? adalah ...
```

**1.** Perhatikan matriks grid di atas. Gambar yang tepat untuk mengisi tanda ? adalah ...
A. `..#|.##|.##` · B. `...|.##|.##` · C. `..#|...|...` · D. `...|.##|...` · E. `...|...|.##`
**Kunci B.** Pada setiap kolom, gambar bawah adalah selisih gambar atas dan tengah: sel yang terisi di keduanya menjadi kosong, sel yang terisi di salah satunya tetap hitam. Di kolom ketiga, pojok kanan atas terisi di Gambar 3 dan 6 sehingga hilang. A adalah gabungan, C irisan, D Gambar 3 dikurangi Gambar 6, dan E Gambar 6 dikurangi Gambar 3.

```
[matriks] Pilih gambar yang tepat untuk mengisi tanda ? pada matriks berikut.
Gambar 1: bentuk=lingkaran; ukuran=kecil
Gambar 2: bentuk=persegi; ukuran=kecil
Gambar 3: bentuk=segilima; ukuran=kecil
Gambar 4: bentuk=segilima; ukuran=sedang
Gambar 5: bentuk=lingkaran; ukuran=sedang
Gambar 6: bentuk=persegi; ukuran=sedang
Gambar 7: bentuk=persegi; ukuran=besar
Gambar 8: bentuk=segilima; ukuran=besar
Gambar yang tepat untuk mengisi tanda ? adalah ...
```

**2.** Perhatikan matriks bentuk di atas. Gambar yang tepat untuk mengisi tanda ? adalah ...
A. lingkaran sedang · B. persegi besar · C. lingkaran besar · D. segilima besar · E. segienam besar
**Kunci C.** Setiap baris dan kolom memuat lingkaran, persegi, dan segilima masing-masing sekali, dan ukuran ditentukan baris: kecil, sedang, besar. Baris ketiga belum punya lingkaran dan semuanya besar. A memakai ukuran baris kedua, B dan D sudah ada di baris ketiga, dan E bukan salah satu dari tiga bangun.

```
[matriks] Pilih gambar yang tepat untuk mengisi tanda ? pada matriks berikut.
Gambar 1: bentuk=persegi; titik=1
Gambar 2: bentuk=persegi; titik=3
Gambar 3: bentuk=persegi; titik=4
Gambar 4: bentuk=persegi; titik=2
Gambar 5: bentuk=persegi; titik=1
Gambar 6: bentuk=persegi; titik=3
Gambar 7: bentuk=persegi; titik=3
Gambar 8: bentuk=persegi; titik=4
Gambar yang tepat untuk mengisi tanda ? adalah ...
```

**3.** Perhatikan jumlah titik pada matriks di atas. Gambar yang tepat untuk mengisi tanda ? adalah ...
A. persegi 5 titik · B. persegi 1 titik · C. persegi 7 titik · D. persegi 12 titik · E. persegi 3 titik
**Kunci C.** Pada setiap kolom, titik gambar bawah sama dengan titik atas ditambah titik tengah (1 + 2 = 3, 3 + 1 = 4), jadi kolom ketiga 4 + 3 = 7. Baris juga memberi hasil sama: 3 + 4 = 7. A menganggap deret bertambah 1, B memakai selisih, D memakai perkalian, dan E menyalin Gambar 6.

```
[matriks] Pilih gambar yang tepat untuk mengisi tanda ? pada matriks berikut.
Gambar 1:
#..
...
.o.
Gambar 2:
.#.
...
.o.
Gambar 3:
..#
...
.o.
Gambar 4:
#..
...
..o
Gambar 5:
.#.
...
..o
Gambar 6:
..#
...
..o
Gambar 7:
#..
..o
...
Gambar 8:
.#.
..o
...
Gambar yang tepat untuk mengisi tanda ? adalah ...
```

**4.** Perhatikan posisi kotak hitam dan lingkaran pada matriks di atas. Gambar yang tepat untuk mengisi tanda ? adalah ...
A. `..#|...|..o` · B. `..#|..o|...` · C. `.#.|..o|...` · D. `#..|..o|...` · E. `..o|..#|...`
**Kunci B.** Dua aturan berjalan bersamaan. Kotak hitam mengikuti kolom: bergeser satu sel ke kanan di baris atas gambar (kiri, tengah, kanan). Lingkaran mengikuti baris matriks: bergeser satu sel berlawanan arah jarum jam di tepi grid (tengah bawah, pojok kanan bawah, tengah kanan). A belum menggeser lingkaran (sama dengan Gambar 6), C dan D menyalin posisi kotak hitam dari Gambar 8 dan Gambar 7, dan E menukar kedua simbol.
