# Brief penulisan soal batch 2

Tujuan: menambah 1.100 soal ke bank yang sudah berisi 1.100 soal, tanpa mengulang skenario atau fakta yang sudah ada.

## Wajib dibaca dulu
1. `SCHEMA.md` di folder ini: format JSON, taksonomi tag, aturan skor.
2. File batch 1 untuk tag yang sama (disebut di tugasmu). Cetak semua `stem`-nya dulu, misalnya:
   `python -c "import json;[print(q['id'],'|',q['stem'][:120]) for q in json.load(open('F:/belajar/cpns/soal/<file>.json',encoding='utf-8'))]"`
   lalu JANGAN membuat soal dengan skenario, kasus, angka, atau fakta yang sama. Cari sudut baru.
3. Materi di `F:/belajar/cpns/materi/` untuk referensi konsep (jangan salin contoh soalnya).

## Penomoran
Id batch 2 melanjutkan batch 1. Tugasmu menyebut rentang id-nya. Nama file batch 2 diberi akhiran `-2`, contoh `tkp-tik-2.json`.

## Aturan kualitas (pelajaran dari batch 1)
- Kunci/skor-5 tersebar merata di A sampai E (selisih maksimal 2 per huruf).
- Kunci TIDAK boleh dominan jadi opsi terpanjang: maksimal 40% soal. Untuk TKP, rata-rata skor jika peserta selalu memilih opsi terpanjang harus di bawah 3,40 (validator mencetak angkanya). Caranya: tulis opsi skor 5 sama ringkasnya dengan yang lain, beri pengecoh skor 1-3 detail yang terdengar meyakinkan.
- Opsi terpendek juga jangan hampir selalu skor rendah; sebarkan.
- TKP: kelima opsi masuk akal secara permukaan; rationale tiap opsi WAJIB satu kalimat; explanation menyebut nilai BerAKHLAK/asas yang dinilai.
- TWK: jangan jadikan fakta bertanda "(perlu verifikasi)" di materi sebagai kunci. Tulis rujukan pasal di `source` hanya jika yakin; kalau dari ingatan, tulis "ditulis sendiri".
- TIU numerik/verbal/figural: WAJIB cek kunci dengan skrip Python; skrip batch 1 ada di `check-tiu-*.py`, boleh diperluas (buat salinan `check-tiu-<nama>-2.py`).
- Difficulty campuran sekitar 30% mudah, 50% sedang, 20% sulit.
- Tanda kutip lurus, bahasa baku, tanpa emoji, tanpa karakter kutip lengkung.
- Tulis file dengan Write tool dalam 2-3 bagian lalu gabungkan dengan python jika terlalu panjang.

## Sebelum lapor
```
python F:/belajar/cpns/soal/validate.py F:/belajar/cpns/soal/<file>.json
```
harus "OK" tanpa PERINGATAN. Jalankan juga validator untuk seluruh folder (`python validate.py` tanpa argumen) untuk memastikan id tidak bentrok. Laporkan singkat: jumlah soal per tag, hasil validator, hasil skrip cek (TIU), dan 2 hal paling rawan subjektif.
