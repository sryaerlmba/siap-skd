"""Cek tiu-penalaran-induktif.json (TIU verbal, tag penalaran_induktif, 70 soal).

(a) Jenis tiap soal dicatat di JENIS:
    1 generalisasi dari pengamatan/sampel, 2 penjelasan paling mungkin,
    3 perkiraan dari tren data kecil, 4 prinsip umum/pola hubungan dari beberapa kasus,
    5 menilai kekuatan simpulan induktif (sampel bias/kecil, sebab-akibat keliru,
    informasi yang memperkuat/memperlemah).
    Gagal bila ada soal tanpa jenis, atau jumlah satu jenis di luar 80-120% dari rata-rata.
(b) Semua soal jenis 3 (dan beberapa soal lain yang kuncinya bisa dihitung) ditulis ulang di
    ANGKA: datanya, model polanya, dan nilai perkiraannya dihitung ulang. Skrip memastikan
    data cocok dengan pola, angka data memang tertulis di stem, opsi kunci adalah satu-satunya
    opsi yang angkanya berada dalam toleransi perkiraan, dan opsi lain berada di luar toleransi.
    Soal pola tabel (0013, 0048, 0054, 0056) dicek dengan aturan yang sama dengan pembahasannya.
(c) Kata kehati-hatian (daftar HATI): gagal bila kata itu hanya muncul di kunci (tidak ada di
    pengecoh mana pun) pada lebih dari 30% soal. Juga gagal bila kunci tanpa kata kehati-hatian
    kurang dari 25% soal, atau soal yang pengecohnya memuat kata kehati-hatian kurang dari 30%.
    Arah sebaliknya juga dicek: dari semua opsi yang memuat kata kehati-hatian, bagian yang
    menjadi kunci harus 10-30% (peluang dasar 20%), supaya peserta juga tidak bisa menebak
    dengan menghindari opsi yang berhati-hati.
    "sekitar" pada opsi angka tidak dihitung karena dipakai di semua opsi soal itu.
Tambahan dari BRIEF-BATCH2: kunci terpanjang maksimal 40% soal, dan pembahasan wajib menyebut
paling sedikit satu huruf pengecoh (kenapa pengecoh lemah).

Pemakaian: python check-tiu-penalaran-induktif.py [file.json]
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

PATH = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("tiu-penalaran-induktif.json")
SOAL = json.loads(PATH.read_text(encoding="utf-8"))
PREFIX = "tiu-verbal-penalaran_induktif-"

# ===================== (a) jenis tiap soal =====================
JENIS = {
    1: (1, "berkas KTP dikembalikan, 38 dari 50 kurang KK"),
    2: (1, "uji petik lampu jalan 9 dari 60"),
    3: (1, "uji petik 25 karung beras"),
    4: (1, "survei pengguna bus 3 kecamatan acak"),
    5: (1, "surat kurir pos 11 dari 12 tepat waktu"),
    6: (1, "kekeruhan air PDAM hanya musim kemarau"),
    7: (1, "papan APBDes 9 dari 10 desa"),
    8: (1, "10 judul buku terlaris perpustakaan"),
    9: (1, "LPG empat kecamatan, rata-rata berbobot"),
    10: (1, "timbangan pasar 3 dari 20"),
    11: (1, "tinta isi ulang di enam merek printer"),
    12: (1, "formulir daring di 5 kelurahan beragam"),
    13: (1, "kelulusan berkas kota vs desa (base rate)"),
    14: (1, "penyetor bank sampah, cakupan generalisasi"),
    15: (2, "loket PBB pindah ke lantai 3"),
    16: (2, "lonjakan diare dua RT satu sumur"),
    17: (2, "pengaduan naik setelah fitur aplikasi baru"),
    18: (2, "perpustakaan keliling pindah ke Sabtu"),
    19: (2, "konsumsi listrik naik saat suhu naik"),
    20: (2, "helm: kematian turun, pasien cedera naik"),
    21: (2, "tempat sampah ditambah di taman"),
    22: (2, "kasus TBC naik setelah pemeriksaan aktif"),
    23: (2, "SMS pengingat antrean dua kelurahan"),
    24: (2, "pendampingan puskesmas vs pembanding (kembali ke rata-rata)"),
    25: (2, "lonjakan karung pasir saat peringatan banjir"),
    26: (2, "kuis rutin kelas 5A"),
    27: (2, "warung internet dan siswa PTN (faktor ketiga)"),
    28: (2, "jalur sepeda satu jalan, pesepeda kota naik"),
    29: (3, "permohonan paspor, pertambahan tetap"),
    30: (3, "unduhan aplikasi, berlipat dua"),
    31: (3, "kunjungan Maret kantor pajak, musiman"),
    32: (3, "peserta latsar tidak lulus, persentase tetap"),
    33: (3, "kendaraan listrik, beda tingkat dua"),
    34: (3, "pojok baca hari Jumat"),
    35: (3, "pemilih RW, persentase tetap"),
    36: (3, "gudang arsip penuh"),
    37: (3, "UMKM tumbuh 20% per tahun"),
    38: (3, "seragam SD, buang kejadian satu kali"),
    39: (3, "dua unit, kapan bersilang"),
    40: (3, "surat per hari kerja"),
    41: (3, "stok vaksin habis"),
    42: (3, "persentase nontunai x jumlah transaksi"),
    43: (4, "petunjuk visual di tiga layanan"),
    44: (4, "pengingat menjelang jadwal"),
    45: (4, "angka sasaran mengalahkan tujuan"),
    46: (4, "biaya naik, pindah ke pengganti"),
    47: (4, "tempat yang mudah diawasi"),
    48: (4, "program warga vs dana (empat kasus)"),
    49: (4, "praktik langsung vs ceramah"),
    50: (4, "pilihan bawaan"),
    51: (4, "permintaan dan persediaan"),
    52: (4, "tahap paling lambat menentukan"),
    53: (4, "mengikuti kebanyakan orang"),
    54: (4, "tambahan dengan manfaat makin kecil"),
    55: (4, "layanan digital butuh jaringan dan perangkat"),
    56: (4, "tabel empat kantor, faktor penentu kepuasan"),
    57: (5, "kuesioner hanya untuk yang selesai dilayani (bias)"),
    58: (5, "kursi dicoba satu orang seminggu (sampel kecil)"),
    59: (5, "pengaduan turun setelah pelantikan (post hoc)"),
    60: (5, "posbindu dan tekanan darah (sebab terbalik)"),
    61: (5, "les dan nilai (seleksi)"),
    62: (5, "lampu gang, pembanding (memperkuat)"),
    63: (5, "varietas padi dan irigasi (memperlemah)"),
    64: (5, "jajak pendapat pengikut akun (bias)"),
    65: (5, "kotak saran, kecamatan mewakili (memperkuat)"),
    66: (5, "kamera tilang, pelanggaran pindah (memperlemah)"),
    67: (5, "empat rekan seruangan (sampel kecil)"),
    68: (5, "pengingat obat TBC, pembanding (memperkuat)"),
    69: (5, "pengunjung Desember x 12 (bias waktu)"),
    70: (5, "tiga SD unggulan (memperlemah)"),
}
NAMA_JENIS = {1: "generalisasi", 2: "penjelasan", 3: "perkiraan tren", 4: "prinsip/pola", 5: "kekuatan simpulan"}


# ===================== (b) hitung ulang angka =====================

def selisih(xs):
    return [b - a for a, b in zip(xs, xs[1:])]


def tetap(xs, nama):
    assert len(set(xs)) == 1, f"{nama} tidak tetap: {xs}"
    return xs[0]


def linear(xs):
    return xs[-1] + tetap(selisih(xs), "selisih")


def rasio(xs):
    r = [b / a for a, b in zip(xs, xs[1:])]
    assert max(r) - min(r) < 1e-9, f"rasio tidak tetap: {r}"
    return xs[-1] * r[0]


def beda2(xs):
    d = selisih(xs)
    return xs[-1] + d[-1] + tetap(selisih(d), "selisih tingkat dua")


def persen_tetap(pasangan, basis):
    r = [a / b for a, b in pasangan]
    assert max(r) - min(r) < 1e-9, f"persentase tidak tetap: {r}"
    return r[0] * basis


def tahun_penuh(xs, tahun_akhir, kapasitas):
    d, v, t = tetap(selisih(xs), "selisih"), xs[-1], tahun_akhir
    while v < kapasitas:
        v, t = v + d, t + 1
    return t


def minggu_habis(xs, minggu_akhir):
    d, v, m = tetap(selisih(xs), "selisih"), xs[-1], minggu_akhir
    while v > 0:
        v, m = v + d, m + 1
    return m


def triwulan_silang(naik, turun):
    da, db = tetap(selisih(naik), "selisih Barat"), tetap(selisih(turun), "selisih Timur")
    a, b, k = naik[-1], turun[-1], 0
    while a <= b:
        a, b, k = a + da, b + db, k + 1
        assert k < 20, "tidak pernah bersilang"
    return f"Triwulan {['I', 'II', 'III', 'IV'][(k - 1) % 4]} {2026 + (k - 1) // 4}"


# id: (data yang harus tertulis di stem, fungsi perkiraan, toleransi)
# toleransi None = 2% dari perkiraan; angka = toleransi mutlak; "label" = cocokkan teks opsi.
ANGKA = {
    2: ([600, 60, 9], lambda: 9 / 60 * 600, None),
    9: ([80, 40, 45, 35], lambda: (80 + (40 + 45 + 35) / 3) / 2, None),  # Kota = separuh rumah tangga
    29: ([420, 460, 500, 540], lambda: linear([420, 460, 500, 540]), None),
    30: ([2000, 4000, 8000], lambda: rasio([2000, 4000, 8000]), None),
    31: ([3000, 3300, 3600], lambda: linear([3000, 3300, 3600]), None),  # Maret dibanding Maret
    32: ([10, 200, 13, 260, 15, 300, 360], lambda: persen_tetap([(10, 200), (13, 260), (15, 300)], 360), None),
    33: ([50, 70, 110, 170, 250], lambda: beda2([50, 70, 110, 170, 250]), None),
    34: ([25, 26], lambda: (25 + 26) / 2, 1),  # rata-rata hari Jumat
    35: ([300, 500, 330, 550, 360, 600, 700], lambda: persen_tetap([(300, 500), (330, 550), (360, 600)], 700), None),
    36: ([10000, 6200, 6900, 7600, 8300], lambda: tahun_penuh([6200, 6900, 7600, 8300], 2025, 10000), 0.5),
    37: ([1000, 1200, 1440], lambda: rasio([1000, 1200, 1440]), None),
    38: ([800, 780, 820, 60, 740], lambda: 2 * linear([800, 780, 820 - 60, 740]), None),
    39: ([60, 65, 70, 75, 90, 88, 86, 84], lambda: triwulan_silang([60, 65, 70, 75], [90, 88, 86, 84]), "label"),
    40: ([264, 22, 240, 20, 252, 21, 18], lambda: persen_tetap([(264, 22), (240, 20), (252, 21)], 18), None),
    41: ([1200, 1050, 900, 750], lambda: minggu_habis([1200, 1050, 900, 750], 4), 0.5),
    42: ([30, 36, 42, 48, 2000], lambda: linear([30, 36, 42, 48]) / 100 * 2000, None),
}

ANGKA_RE = re.compile(r"\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:,\d+)?")


def angka_opsi(teks):
    m = ANGKA_RE.search(teks)
    return float(m.group().replace(".", "").replace(",", ".")) if m else None


def tulis_id(x):
    return f"{x:,}".replace(",", ".")


def pola_tabel(nomor, q, kunci):
    """Soal pola yang kuncinya bisa diuji dengan aturan pembahasannya. Mengembalikan daftar error."""
    err = []
    if nomor == 13:
        kota, desa = 40 / 400, 10 / 100
        if not (abs(kota - desa) < 1e-9 and "sama" in kunci):
            err.append("0013: peluang kota vs desa harus sama dan kunci menyebut 'sama'")
    if nomor in (48, 56):
        # baris: faktor-faktor -> hasil; cari faktor yang selalu sejalan dengan hasil
        if nomor == 48:
            baris = [({"warga": 1, "dana_besar": 0, "rw_ganjil": 1}, 1),
                     ({"warga": 1, "dana_besar": 1, "rw_ganjil": 1}, 1),
                     ({"warga": 0, "dana_besar": 1, "rw_ganjil": 1}, 0),
                     ({"warga": 0, "dana_besar": 0, "rw_ganjil": 0}, 0)]
            harus, kata = "warga", "warga"
        else:
            baris = [({"kota": 1, "loket5": 0, "daring": 1}, 1),
                     ({"kota": 0, "loket5": 1, "daring": 1}, 1),
                     ({"kota": 1, "loket5": 1, "daring": 0}, 0),
                     ({"kota": 0, "loket5": 0, "daring": 0}, 0)]
            harus, kata = "daring", "antrean daring"
        cocok = [f for f in baris[0][0]
                 if all(r[f] == h for r, h in baris) or all(r[f] != h for r, h in baris)]
        if cocok != [harus] or kata not in kunci:
            err.append(f"{nomor:04d}: faktor yang sejalan dengan hasil = {cocok}, harus [{harus}] dan kunci menyebut '{kata}'")
    if nomor == 54:
        pupuk, tunggu = [4.0, 5.0, 5.4, 5.5], [60, 30, 22, 20]
        d1 = [round(x, 2) for x in selisih(pupuk)]
        d2 = [-x for x in selisih(tunggu)]
        ok = all(x > 0 for x in d1 + d2) and d1 == sorted(d1, reverse=True) and d2 == sorted(d2, reverse=True)
        if not (ok and len(set(d1)) == 3 and len(set(d2)) == 3 and "makin kecil" in kunci):
            err.append("0054: perbaikan harus positif dan makin kecil, kunci menyebut 'makin kecil'")
    return err


# ===================== (c) kata kehati-hatian =====================
HATI = ["kemungkinan besar", "besar kemungkinan", "kemungkinan", "mungkin", "cenderung", "pada umumnya",
        "umumnya", "secara umum", "biasanya", "lazimnya", "berpeluang", "diperkirakan", "diduga",
        "barangkali", "boleh jadi", "tampaknya", "agaknya", "sebagian besar", "kebanyakan"]
MUTLAK = ["semua", "seluruh", "pasti", "selalu", "hanya", "tidak ada", "tidak pernah", "satu-satunya",
          "sama sekali", "tidak akan pernah"]


def pola_kata(daftar):
    return re.compile(r"\b(" + "|".join(sorted(map(re.escape, daftar), key=len, reverse=True)) + r")\b", re.I)


HATI_RE, MUTLAK_RE = pola_kata(HATI), pola_kata(MUTLAK)


def main():
    gagal = []
    n = len(SOAL)
    if n != 70:
        gagal.append(f"jumlah soal {n}, harus 70")
    for i, q in enumerate(SOAL, 1):
        if q["id"] != f"{PREFIX}{i:04d}" or (q["subtest"], q["group"], q["tag"]) != ("TIU", "verbal", "penalaran_induktif"):
            gagal.append(f"{q['id']}: id/subtest/group/tag tidak sesuai urutan atau taksonomi")

    # (a)
    jenis_n, diff_per_jenis = Counter(), {j: Counter() for j in NAMA_JENIS}
    for q in SOAL:
        nomor = int(q["id"][-4:])
        if nomor not in JENIS:
            gagal.append(f"{q['id']}: jenis belum dicatat di JENIS")
            continue
        j = JENIS[nomor][0]
        jenis_n[j] += 1
        diff_per_jenis[j][q["difficulty"]] += 1
    rata = n / 5
    print("(a) Sebaran jenis:")
    for j, nama in NAMA_JENIS.items():
        d = diff_per_jenis[j]
        print(f"    {j} {nama:18s} {jenis_n[j]:3d} soal  (mudah {d[1]}, sedang {d[2]}, sulit {d[3]})")
        if not (0.8 * rata <= jenis_n[j] <= 1.2 * rata):
            gagal.append(f"jenis {j} ({nama}) = {jenis_n[j]} soal, di luar {0.8 * rata:.1f}-{1.2 * rata:.1f}")

    # (b)
    print("(b) Hitung ulang kunci angka:")
    for q in SOAL:
        nomor = int(q["id"][-4:])
        opsi = q["options"]
        kunci_i = [o["score"] for o in opsi].index(5)
        kunci = opsi[kunci_i]["text"]
        if JENIS.get(nomor, (0,))[0] == 3 and nomor not in ANGKA:
            gagal.append(f"{q['id']}: soal tren belum dihitung ulang di ANGKA")
        gagal.extend(pola_tabel(nomor, q, kunci))
        if nomor not in ANGKA:
            continue
        data, f, tol = ANGKA[nomor]
        for x in data:
            if tulis_id(x) not in q["stem"]:
                gagal.append(f"{q['id']}: angka data {tulis_id(x)} tidak ada di stem")
        try:
            pred = f()
        except AssertionError as e:
            gagal.append(f"{q['id']}: data tidak mengikuti pola ({e})")
            continue
        if tol == "label":
            cocok = [o["key"] for o in opsi if o["text"] == pred]
            hasil = "OK" if cocok == [opsi[kunci_i]["key"]] else "SALAH"
            print(f"    {nomor:04d} perkiraan {pred!s:>18s} -> opsi {cocok}  kunci {opsi[kunci_i]['key']}  {hasil}")
        else:
            tol = 0.02 * abs(pred) if tol is None else tol
            nilai = [angka_opsi(o["text"]) for o in opsi]
            dekat = [o["key"] for o, v in zip(opsi, nilai) if v is not None and abs(v - pred) <= tol]
            hasil = "OK" if dekat == [opsi[kunci_i]["key"]] else "SALAH"
            print(f"    {nomor:04d} perkiraan {pred:18,.2f} -> opsi dalam toleransi {dekat}  kunci {opsi[kunci_i]['key']}  {hasil}")
        if hasil != "OK":
            gagal.append(f"{q['id']}: kunci hasil hitung ulang tidak cocok")
    print("    Pola tabel 0013, 0048, 0054, 0056 dicek dengan aturan pembahasannya.")

    # (c)
    hanya_kunci = kunci_tanpa = pengecoh_ada = kunci_ada = mutlak_hanya_pengecoh = opsi_hati = 0
    daftar_hanya = []
    for q in SOAL:
        opsi = q["options"]
        kunci = next(o["text"] for o in opsi if o["score"] == 5)
        pengecoh = [o["text"] for o in opsi if o["score"] != 5]
        kh = bool(HATI_RE.search(kunci))
        ph = any(HATI_RE.search(t) for t in pengecoh)
        opsi_hati += sum(bool(HATI_RE.search(o["text"])) for o in opsi)
        kunci_ada += kh
        kunci_tanpa += not kh
        pengecoh_ada += ph
        if kh and not ph:
            hanya_kunci += 1
            daftar_hanya.append(q["id"][-4:])
        if not MUTLAK_RE.search(kunci) and any(MUTLAK_RE.search(t) for t in pengecoh):
            mutlak_hanya_pengecoh += 1
    print("(c) Kata kehati-hatian:")
    print(f"    kunci memuat kata kehati-hatian      : {kunci_ada} soal ({kunci_ada / n:.0%})")
    print(f"    pengecoh memuat kata kehati-hatian   : {pengecoh_ada} soal ({pengecoh_ada / n:.0%}, minimal 30%)")
    print(f"    kunci tanpa kata kehati-hatian       : {kunci_tanpa} soal ({kunci_tanpa / n:.0%}, minimal 25%)")
    print(f"    hanya di kunci                       : {hanya_kunci} soal ({hanya_kunci / n:.0%}, maksimal 30%) {daftar_hanya}")
    jadi_kunci = kunci_ada / opsi_hati if opsi_hati else 0
    print(f"    opsi berkata kehati-hatian jadi kunci: {kunci_ada} dari {opsi_hati} ({jadi_kunci:.0%}, wajar 10-30%)")
    print(f"    info: kata mutlak hanya di pengecoh  : {mutlak_hanya_pengecoh} soal ({mutlak_hanya_pengecoh / n:.0%})")
    if not 0.10 <= jadi_kunci <= 0.30:
        gagal.append(f"opsi berkata kehati-hatian menjadi kunci {jadi_kunci:.0%} (wajar 10-30%)")
    if hanya_kunci / n > 0.30:
        gagal.append(f"kata kehati-hatian hanya di kunci pada {hanya_kunci / n:.0%} soal (> 30%)")
    if kunci_tanpa / n < 0.25:
        gagal.append(f"kunci tanpa kata kehati-hatian hanya {kunci_tanpa / n:.0%} (< 25%)")
    if pengecoh_ada / n < 0.30:
        gagal.append(f"pengecoh berkata kehati-hatian hanya {pengecoh_ada / n:.0%} (< 30%)")

    # tambahan
    posisi = Counter(next(o["key"] for o in q["options"] if o["score"] == 5) for q in SOAL)
    terpanjang = 0
    for q in SOAL:
        opsi = q["options"]
        ki = [o["score"] for o in opsi].index(5)
        panjang = [len(o["text"]) for o in opsi]
        if panjang[ki] > max(p for j, p in enumerate(panjang) if j != ki):
            terpanjang += 1
        huruf = set(re.findall(r"\b([A-E])\b", q["explanation"])) - {opsi[ki]["key"]}
        if not huruf:
            gagal.append(f"{q['id']}: pembahasan tidak menyebut pengecoh mana pun")
    print(f"Tambahan: kunci A-E = {dict(sorted(posisi.items()))}; kunci terpanjang {terpanjang} soal ({terpanjang / n:.0%}, maksimal 40%)")
    if terpanjang / n > 0.40:
        gagal.append(f"kunci terpanjang {terpanjang / n:.0%} (> 40%)")

    if gagal:
        print("\n".join(gagal))
        print(f"\nGAGAL: {len(gagal)} masalah")
        sys.exit(1)
    print(f"\nLOLOS: {n} soal")


if __name__ == "__main__":
    main()
