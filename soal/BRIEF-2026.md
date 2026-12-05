# Brief soal kisi-kisi 2026

Dasar: KepmenPANRB 674/2026 Lampiran I huruf F (ditetapkan 20 November 2026). Teks resminya untuk materi yang kamu tulis dikutip di tugasmu. Bank lama sudah berisi 2.090 soal aktif; soal analogi kata dan ketidaksamaan gambar sudah dipindah ke `arsip-2024/` karena tidak diujikan lagi.

## Wajib dibaca dulu
1. `SCHEMA.md` di folder ini: format JSON, taksonomi 2026, notasi figural (termasuk `[matriks]`).
2. `BRIEF-BATCH2.md`: aturan kualitas yang tetap berlaku (sebaran kunci, kunci bukan opsi terpanjang, rationale TKP, difficulty 30/50/20, tanda kutip lurus, tanpa emoji).
3. File contoh yang disebut di tugasmu, untuk meniru format persis (indentasi 2 spasi, urutan field, gaya pembahasan).

## Yang kamu serahkan
1. File soal JSON baru di `F:/belajar/cpns/soal/` sesuai tugasmu.
2. Skrip cek kunci `check-<nama>.py` bila tugasmu memintanya.
3. Satu bab materi untuk aplikasi di `F:/belajar/cpns/materi/tambahan-2026/<nama>.md`:
   - Mulai dengan `## <Judul bab>` (tanpa nomor), lalu subbab `###`.
   - Isi: apa yang diuji (kutip tujuan dari Kepmen), jenis-jenis soal, langkah mengerjakan, jebakan umum, tips waktu.
   - Tiga sampai lima contoh soal ORISINAL (bukan salinan dari file soalmu), masing-masing tepat tiga baris rapat:
     `**N.** teks soal` lalu `A. ... · B. ... · C. ... · D. ... · E. ...` lalu `**Kunci X.** pembahasan singkat`.
     Untuk contoh figural, tulis notasinya dalam blok kode dan jelaskan polanya dengan kalimat.
   - Tabel boleh, tetapi pendek. Bahasa Indonesia baku, kalimat pendek, tanpa emoji.

## Sebelum lapor
```
python F:/belajar/cpns/soal/validate.py F:/belajar/cpns/soal/<file>.json
python F:/belajar/cpns/soal/validate.py
```
Keduanya harus OK tanpa PERINGATAN (abaikan error dari file baru milik agen lain yang sedang ditulis). Jalankan skrip cekmu bila ada.

Hanya buat file milikmu. Jangan ubah file lain, `validate.py`, `SCHEMA.md`, `bank-soal.json`, kode Android, atau file materi yang sudah ada. Jangan git commit.

Laporan akhir singkat: jumlah soal per tingkat kesulitan, keluaran validator, hasil skrip cek, path bab materi, dan daftar id yang paling perlu ditinjau manusia beserta alasannya.
