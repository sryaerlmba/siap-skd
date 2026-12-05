"""Cek ulang kunci jawaban tiu-verbal-2.json (batch 2, nomor 0036-0070) secara formal.

Silogisme: premis dan tiap opsi ditulis ulang sebagai rumus, lalu kesimpulan
diuji pada semua model himpunan kecil (diagram Venn dengan 2-4 term, ditambah
individu bernama) dan semua baris tabel kebenaran. Kesimpulan sah = benar di
setiap model yang memenuhi premis. Term yang disebut dianggap tidak kosong;
kunci juga dicek tetap sah tanpa anggapan itu. Opsi "Tidak dapat ditarik
kesimpulan" benar jika tidak ada opsi lain yang sah dan hubungan yang ditanya
(daftar `buka`) tidak dapat dipastikan ke arah mana pun.

Analitis: semua permutasi/pembagian/pilihan dienumerasi lalu disaring dengan
syarat soal (ditambah syarat pengandaian "Jika ..." pada pertanyaan, yang dicek
terpisah agar teka-teki dasarnya tetap konsisten).
- "pasti benar": tepat satu opsi benar di semua susunan sah.
- "pasti salah": tepat satu opsi salah di semua susunan sah, opsi lain benar
  di paling sedikit satu susunan dan tidak ada opsi lain yang selalu benar.
- "mungkin": tepat satu opsi benar di paling sedikit satu susunan sah.

Analogi: maknanya tidak bisa diuji mesin. Yang dicek: bentuk opsi sesuai pola
stem (satu kata, pasangan "X : Y", pasangan "X - Y", atau tiga kata), tiap opsi
dicatat jenis relasinya di skrip, opsi kunci memakai relasi yang sama dengan
stem, dan keempat pengecoh memakai relasi yang berbeda.

Opsi dicocokkan dengan teks JSON lewat potongan teks (sama persis lebih dulu,
lalu potongan unik), jadi urutan opsi di JSON bebas. Lolos jika opsi yang
terbukti benar adalah opsi berskor 5.
Pemakaian: python check-tiu-verbal-2.py [file.json]
"""
import json
import re
import sys
from itertools import combinations, permutations, product
from pathlib import Path

PATH = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("tiu-verbal-2.json")
DATA = {q["id"]: q for q in json.loads(PATH.read_text(encoding="utf-8"))}
# Soal analogi kata dipindah ke arsip-2024 (tidak diujikan sejak KepmenPANRB 674/2026); tetap ikut dicek dari sana.
DATA.update({q["id"]: q for q in json.loads((PATH.parent / "arsip-2024" / "tiu-analogi-kata.json").read_text(encoding="utf-8")) if int(q["id"][-4:]) >= 36})
NOMOR = range(36, 71)


# ===================== silogisme: mesin logika =====================

def semua(a, b): return ("semua", a, b)
def sebagian(a, b): return ("sebagian", a, b)
def tidak_ada(a, b): return ("tidak_ada", a, b)
def sebagian_bukan(a, b): return ("sebagian_bukan", a, b)
def adalah(x, a): return ("is", x, a)
def NOT(s): return ("not", s)
def AND(*s): return ("and",) + s
def OR(*s): return ("or",) + s
def IMP(a, b): return ("imp", a, b)
def IFF(a, b): return ("iff", a, b)
def XOR(a, b): return OR(AND(a, NOT(b)), AND(NOT(a), b))


TDK = "TDK"


def ujung(a, b):
    return [semua(a, b), sebagian(a, b), semua(b, a)]


def has(region, term):
    return term[1:] not in region if term.startswith("~") else term in region


def ev(s, m):
    inh, ind, atom = m
    if isinstance(s, str):
        return atom[s]
    op = s[0]
    if op == "semua":
        return all(has(r, s[2]) for r in inh if has(r, s[1]))
    if op == "sebagian":
        return any(has(r, s[1]) and has(r, s[2]) for r in inh)
    if op == "tidak_ada":
        return not any(has(r, s[1]) and has(r, s[2]) for r in inh)
    if op == "sebagian_bukan":
        return any(has(r, s[1]) and not has(r, s[2]) for r in inh)
    if op == "is":
        return has(ind[s[1]], s[2])
    if op == "not":
        return not ev(s[1], m)
    if op == "and":
        return all(ev(x, m) for x in s[1:])
    if op == "or":
        return any(ev(x, m) for x in s[1:])
    if op == "imp":
        return (not ev(s[1], m)) or ev(s[2], m)
    if op == "iff":
        return ev(s[1], m) == ev(s[2], m)
    raise ValueError(op)


def kumpulkan(s, terms, inds, atoms):
    if isinstance(s, str):
        atoms.add(s)
        return
    op = s[0]
    if op in ("semua", "sebagian", "tidak_ada", "sebagian_bukan"):
        terms.update(t.lstrip("~") for t in s[1:])
    elif op == "is":
        inds.add(s[1])
        terms.add(s[2].lstrip("~"))
    else:
        for x in s[1:]:
            kumpulkan(x, terms, inds, atoms)


def model_premis(prem, extra, impor):
    terms, inds, atoms = set(), set(), set()
    for s in list(prem) + list(extra):
        kumpulkan(s, terms, inds, atoms)
    terms, inds, atoms = sorted(terms), sorted(inds), sorted(atoms)
    regions = [frozenset(t for t, b in zip(terms, bits) if b) for bits in product((0, 1), repeat=len(terms))]
    hasil = []
    for mask in range(1, 1 << len(regions)):
        inh = [r for i, r in enumerate(regions) if mask >> i & 1]
        if impor and not all(any(t in r for r in inh) for t in terms):
            continue
        for ia in product(inh, repeat=len(inds)):
            for aa in product((False, True), repeat=len(atoms)):
                m = (inh, dict(zip(inds, ia)), dict(zip(atoms, aa)))
                if all(ev(p, m) for p in prem):
                    hasil.append(m)
    return hasil


def sah(models, s):
    return all(ev(s, m) for m in models)


T_ = "Tidak dapat ditarik kesimpulan"

# Tiap soal: premis, hubungan yang ditanya (untuk opsi TDK), dan
# opsi = [(potongan teks opsi di JSON, rumus)]. Kunci tidak ditulis di sini.
SIL = {
    36: dict(prem=[semua("P", "B"), sebagian("R", "P")], buka=ujung("R", "B"), opsi=[
        ("Sebagian relawan banjir mahir berenang", sebagian("R", "B")),
        ("Semua relawan banjir mahir berenang", semua("R", "B")),
        ("Semua yang mahir berenang", semua("B", "P")),
        ("relawan banjir tidak mahir", sebagian_bukan("R", "B")),
        (T_, TDK)]),
    37: dict(prem=[tidak_ada("R", "P"), semua("K", "R")], buka=ujung("K", "P"), opsi=[
        ("Tidak ada kamus", tidak_ada("K", "P")),
        ("Sebagian kamus", sebagian("K", "P")),
        ("Semua buku referensi adalah kamus", semua("R", "K")),
        ("tidak boleh dipinjam pulang adalah kamus", semua("~P", "K")),
        (T_, TDK)]),
    38: dict(prem=[semua("L", "U"), sebagian_bukan("H", "L")], buka=ujung("H", "U"), opsi=[
        ("Sebagian staf honorer tidak mendapat", sebagian_bukan("H", "U")),
        ("Semua staf honorer mendapat", semua("H", "U")),
        ("Tidak ada staf honorer", tidak_ada("H", "U")),
        ("mendapat uang makan pasti lembur", semua("U", "L")),
        (T_, TDK)]),
    39: dict(prem=[IMP("r", "m"), NOT("m")], buka=["r"], opsi=[
        ("otomatis tidak rusak", NOT("r")),
        ("otomatis rusak", "r"),
        ("sedang libur", "libur"),
        ("secara tunai", "tunai"),
        (T_, TDK)]),
    40: dict(prem=[semua("K", "B"), adalah("yanto", "K")], buka=[adalah("yanto", "B")], opsi=[
        ("Pak Yanto wajib parkir", adalah("yanto", "B")),
        ("Pak Yanto tidak wajib", NOT(adalah("yanto", "B"))),
        ("Semua yang parkir di Gedung B", semua("B", "K")),
        ("halaman depan", "halaman"),
        (T_, TDK)]),
    41: dict(prem=[IMP("p", "q"), IMP("q", "r"), IMP("r", "s")], buka=["p", "s"], opsi=[
        ("Jika harga pupuk naik, pemerintah", IMP("p", "s")),
        ("Jika pemerintah melakukan operasi pasar", IMP("s", "p")),
        ("Jika harga pupuk tidak naik", IMP(NOT("p"), NOT("r"))),
        ("Harga pupuk naik dan", AND("p", "s")),
        (T_, TDK)]),
    42: dict(prem=[OR("s", "p", "e"), NOT("p"), NOT("e")], buka=["s"], opsi=[
        ("Hasil seleksi diumumkan melalui situs resmi", "s"),
        ("papan pengumuman dan situs resmi", AND("p", "s")),
        ("ditunda", "tunda"),
        ("media sosial", "medsos"),
        (T_, TDK)]),
    43: dict(prem=[IMP("j", "m"), "m"], buka=["j"], opsi=[
        ("Jembatan desa sudah diperbaiki", "j"),
        ("Jembatan desa belum diperbaiki", NOT("j")),
        ("sepeda motor", "motor"),
        ("Jika jembatan desa tidak diperbaiki", IMP(NOT("j"), NOT("m"))),
        (T_, TDK)]),
    44: dict(prem=[semua("L", "S"), NOT(adalah("mobil", "L"))], buka=[adalah("mobil", "S")], opsi=[
        ("camat tidak mendapat", NOT(adalah("mobil", "S"))),
        ("camat mendapat", adalah("mobil", "S")),
        ("yang mendapat stiker hijau lolos", semua("S", "L")),
        ("uji ulang", "uji_ulang"),
        (T_, TDK)]),
    45: dict(prem=[semua("S", "T"), sebagian("S", "W")], buka=ujung("W", "T"), opsi=[
        ("Sebagian perempuan", sebagian("W", "T")),
        ("Semua perempuan", semua("W", "T")),
        ("adalah anggota tim SAR", semua("T", "S")),
        ("tim SAR tidak menguasai", sebagian_bukan("S", "T")),
        (T_, TDK)]),
    46: dict(prem=[tidak_ada("K", "P"), sebagian("U", "K")], buka=ujung("U", "P"), opsi=[
        ("layanan tidak berhak", sebagian_bukan("U", "P")),
        ("Tidak ada pegawai di unit layanan", tidak_ada("U", "P")),
        ("layanan berhak", sebagian("U", "P")),
        ("Semua pegawai di unit layanan", semua("U", "K")),
        (T_, TDK)]),
    47: dict(prem=[tidak_ada("H", "M"), adalah("raka", "M")], buka=[adalah("raka", "H")], opsi=[
        ("Raka tidak membawa", NOT(adalah("raka", "H"))),
        ("Raka membawa", adalah("raka", "H")),
        ("Semua yang boleh masuk", semua("M", "H")),
        ("petugas taman", "petugas"),
        (T_, TDK)]),
    48: dict(prem=[IFF("h", "n"), NOT("h")], buka=["n"], opsi=[
        ("Ada sistem yang tidak berjalan normal", NOT("n")),
        ("Semua sistem berjalan normal", "n"),
        ("menyala merah", "merah"),
        ("dimatikan", "mati"),
        (T_, TDK)]),
    49: dict(prem=[IMP("a", "b"), IMP("h", "b"), NOT("b")], buka=["a", "h"], opsi=[
        ("tidak cukup dan tidak ada hibah", AND(NOT("a"), NOT("h"))),
        ("tidak cukup, tetapi ada hibah", AND(NOT("a"), "h")),
        ("cukup atau ada hibah", OR("a", "h")),
        ("menyewa ambulans", "sewa"),
        (T_, TDK)]),
    50: dict(prem=[sebagian_bukan("L", "H"), semua("L", "W")], buka=ujung("W", "H"), opsi=[
        ("Sebagian warga RW 05 tidak", sebagian_bukan("W", "H")),
        ("Semua warga RW 05 tidak", semua("W", "~H")),
        ("Sebagian warga RW 05 mendapat", sebagian("W", "H")),
        ("Semua warga RW 05 adalah peserta", semua("W", "L")),
        (T_, TDK)]),
    51: dict(prem=[sebagian("B", "L"), semua("B", "W")], buka=ujung("W", "L"), opsi=[
        ("Sebagian warga Desa Sukamulya", sebagian("W", "L")),
        ("Semua warga Desa Sukamulya", semua("W", "L")),
        ("Semua lansia", semua("L", "B")),
        ("Tidak ada lansia", tidak_ada("L", "B")),
        (T_, TDK)]),
    52: dict(prem=[OR("a", "u"), IMP("a", "s"), NOT("s"), IMP("u", "k")], buka=["k"], opsi=[
        ("Andi mengikuti SKD di kota domisili", "k"),
        ("Andi mendaftar melalui jalur afirmasi", "a"),
        ("Andi mendaftar melalui jalur afirmasi dan jalur umum", AND("a", "u")),
        ("Andi tidak mengikuti SKD", NOT("k")),
        (T_, TDK)]),
    53: dict(prem=[IMP("j", "l"), IMP("w", "l"), "l"], buka=["j", "w"], opsi=[
        ("Hari ini jalan utama ditutup", "j"),
        ("Hari ini ada pawai", "w"),
        ("Hari ini jalan utama ditutup dan ada pawai", AND("j", "w")),
        ("tidak ditutup dan tidak ada pawai", AND(NOT("j"), NOT("w"))),
        (T_, TDK)]),
    54: dict(prem=[IMP("p", "q"), IMP("q", "r")], buka=["p", "r"], opsi=[
        ("Jika bendahara tidak menyimpan", IMP(NOT("r"), NOT("p"))),
        ("Jika suatu kegiatan tidak menggunakan", IMP(NOT("p"), NOT("r"))),
        ("Jika bendahara menyimpan", IMP("r", "p")),
        ("Ada kegiatan berdana APBD", AND("p", NOT("q"))),
        (T_, TDK)]),
    55: dict(prem=[semua("R", "D"), tidak_ada("L", "D")], buka=ujung("L", "R"), opsi=[
        ("Tidak ada petugas loket", tidak_ada("L", "R")),
        ("Sebagian petugas loket", sebagian("L", "R")),
        ("mengisi presensi daring bekerja dari rumah", semua("D", "R")),
        ("adalah petugas loket", sebagian("R", "L")),
        (T_, TDK)]),
    56: dict(prem=[tidak_ada("B", "A"), sebagian("K", "A")], buka=ujung("K", "B"), opsi=[
        ("bukan penerima bansos", sebagian_bukan("K", "B")),
        ("Tidak ada anggota koperasi", tidak_ada("K", "B")),
        ("koperasi desa menerima bansos", sebagian("K", "B")),
        ("Semua ASN", semua("A", "K")),
        (T_, TDK)]),
    57: dict(prem=[NOT(semua("K", "P")), semua("P", "M")], buka=ujung("K", "M"), opsi=[
        ("belum mengikuti pelatihan", sebagian_bukan("K", "P")),
        ("yang sudah mengikuti pelatihan", tidak_ada("K", "P")),
        ("tidak menerima modul", sebagian_bukan("K", "M")),
        ("Semua kepala sekolah", semua("K", "M")),
        (T_, TDK)]),
    58: dict(prem=[IMP(AND("h", "j"), "g"), "h", NOT("j")], buka=["g"], opsi=[
        ("Permukiman di bantaran sungai tergenang", "g"),
        ("tidak tergenang", NOT("g")),
        ("mengungsi", "ungsi"),
        ("jebol besok", "jebol_besok"),
        (T_, TDK)]),
    59: dict(prem=[XOR("d", "e"), IMP("d", "f"), NOT("f")], buka=["e"], opsi=[
        ("Eva menjadi pembawa acara", "e"),
        ("Dika menjadi pembawa acara", "d"),
        ("sama-sama", AND("d", "e")),
        ("Eva menjadi operator", "eva_operator"),
        (T_, TDK)]),
    60: dict(prem=[semua("A", "B"), semua("B", "C"), NOT(adalah("sd", "C"))], buka=[adalah("sd", "A")], opsi=[
        ("bukan sekolah adiwiyata", NOT(adalah("sd", "A"))),
        ("memiliki bank sampah", adalah("sd", "B")),
        ("SD Harapan adalah sekolah adiwiyata", adalah("sd", "A")),
        ("Semua sekolah yang bekerja sama", semua("C", "A")),
        (T_, TDK)]),
    61: dict(prem=[tidak_ada("C", "A"), tidak_ada("U", "C")], buka=ujung("U", "A"), opsi=[
        ("Sebagian staf bagian umum mengikuti apel pagi", sebagian("U", "A")),
        ("Semua staf bagian umum mengikuti apel pagi", semua("U", "A")),
        ("tidak mengikuti apel", sebagian_bukan("U", "A")),
        ("tidak cuti mengikuti", semua("~C", "A")),
        (T_, TDK)]),
    62: dict(prem=[IMP("s", "w"), IMP("w", "l"), "s"], buka=["l"], opsi=[
        ("diliburkan", "l"),
        ("tetap masuk", NOT("l")),
        ("tidak diungsikan", NOT("w")),
        ("Waspada", "waspada"),
        (T_, TDK)]),
    63: dict(prem=[tidak_ada("O", "B"), semua("R", "B")], buka=ujung("R", "O"), opsi=[
        ("Tidak ada produk", tidak_ada("R", "O")),
        ("Sebagian produk", sebagian("R", "O")),
        ("Semua produk yang dijual bebas", semua("B", "R")),
        ("Sebagian obat keras", sebagian("O", "R")),
        (T_, TDK)]),
    64: dict(prem=[semua("L", "N"), NOT(adalah("lukas", "N"))], buka=[adalah("lukas", "L")], opsi=[
        ("Berkas Lukas tidak lengkap", NOT(adalah("lukas", "L"))),
        ("Berkas Lukas lengkap", adalah("lukas", "L")),
        ("batas waktu", "telat"),
        ("Semua pelamar", semua("N", "L")),
        (T_, TDK)]),
    65: dict(prem=[IMP("p", "k"), IMP(NOT("p"), "t")], buka=["k", "t"], opsi=[
        ("provinsi atau mengikuti", OR("k", "t")),
        ("provinsi dan mengikuti", AND("k", "t")),
        ("Pak Bambang mengikuti tugas belajar", "t"),
        ("Pak Bambang dipromosikan", "p"),
        (T_, TDK)]),
    66: dict(prem=[IMP("a", "b"), NOT("b")], buka=["a"], opsi=[
        ("Bu Wulan tidak dapat", NOT("a")),
        ("Bu Wulan dapat", "a"),
        ("mengulang", "ulang"),
        ("membaik", "membaik"),
        (T_, TDK)]),
    67: dict(prem=[IMP("c", "l"), "l"], buka=["c"], opsi=[
        ("Dana desa Cikadu dapat dicairkan", "c"),
        ("Dana desa Cikadu tidak dapat", NOT("c")),
        ("tahun ini", "laporan_baru"),
        ("dana tambahan", "tambahan"),
        (T_, TDK)]),
    68: dict(prem=[semua("A", "S"), tidak_ada("S", "T"), sebagian("P", "T")], buka=ujung("P", "A"), opsi=[
        ("bukan anggota paskibraka", sebagian_bukan("P", "A")),
        ("Tidak ada pendaftar", tidak_ada("P", "A")),
        ("kabupaten berusia di atas", sebagian("A", "T")),
        ("adalah siswa SMA", semua("P", "S")),
        (T_, TDK)]),
    69: dict(prem=[semua("C", "K"), semua("K", "I")], buka=ujung("C", "I"), opsi=[
        ("Semua desa di Kecamatan Lembahsari menerima", semua("C", "I")),
        ("berada di Kecamatan Lembahsari", semua("I", "C")),
        ("Sebagian desa", sebagian_bukan("C", "I")),
        ("di luar Kabupaten", semua("~K", "~I")),
        (T_, TDK)]),
    70: dict(prem=[sebagian("V", "P"), tidak_ada("U", "V")], buka=ujung("P", "U"), opsi=[
        ("Sebagian pelajar bukan panitia", sebagian_bukan("P", "U")),
        ("Tidak ada panitia", tidak_ada("U", "P")),
        ("Sebagian panitia", sebagian("U", "P")),
        ("Semua pelajar", semua("P", "V")),
        (T_, TDK)]),
}


def cek_silogisme(spec):
    extra = [s for _, s in spec["opsi"] if s != TDK] + spec["buka"]
    mods = model_premis(spec["prem"], extra, impor=True)
    mods_bebas = model_premis(spec["prem"], extra, impor=False)
    if not mods:
        return None, "premis tidak konsisten"
    sah_biasa = []
    for i, (_, s) in enumerate(spec["opsi"]):
        if s != TDK and sah(mods, s):
            if not sah(mods_bebas, s):
                return None, f"opsi '{spec['opsi'][i][0]}' hanya sah dengan anggapan term tidak kosong"
            sah_biasa.append(i)
    benar = []
    for i, (_, s) in enumerate(spec["opsi"]):
        if s == TDK:
            ok = not sah_biasa and all(not sah(mods, b) and not sah(mods, NOT(b)) for b in spec["buka"])
        else:
            ok = i in sah_biasa
        if ok:
            benar.append(i)
    return benar, f"{len(mods)} model"


# ===================== analitis: enumerasi =====================

def urutan(names, slots=None):
    slots = list(slots) if slots is not None else list(range(1, len(names) + 1))
    return [dict(zip(names, p)) for p in permutations(slots, len(names))]


def kelompok(names, groups, sizes):
    return [dict(zip(names, p)) for p in product(groups, repeat=len(names))
            if all(p.count(g) == n for g, n in sizes.items())]


def pilih(names, k):
    return [{n: (n in c) for n in names} for c in combinations(names, k)]


def cocok(names, atribut):
    """Pencocokan: tiap atribut dibagikan satu-satu ke tiap nama (permutasi)."""
    hasil = [{}]
    for a, nilai in atribut.items():
        hasil = [{**h, **{f"{n}_{a}": v for n, v in zip(names, p)}} for h in hasil for p in permutations(nilai)]
    return hasil


def siapa(s, a, v):
    return next(k[: -len(a) - 1] for k, x in s.items() if k.endswith("_" + a) and x == v)


# Meja bundar: kursi 0..n-1 bernomor searah jarum jam (dilihat dari atas),
# semua menghadap ke tengah. Tangan kanan mengarah ke kursi bernomor satu lebih
# kecil, tangan kiri ke kursi bernomor satu lebih besar.
def hadap(a, b, n=6):
    return (a - b) % n == n // 2


def sebelah(a, b, n=6):
    return (a - b) % n in (1, n - 1)


def kanan_dari(a, b, n=6):
    return a == (b - 1) % n


def kiri_dari(a, b, n=6):
    return a == (b + 1) % n


def nama(names, f):
    return [(n, lambda s, n=n: f(s, n)) for n in names]


def himpunan(s, nilai):
    return {k for k, v in s.items() if v == nilai}


def tim(teks, nilai):
    anggota = set(re.split(r",\s*(?:dan\s+)?|\s+dan\s+", teks))
    return (teks, lambda s: himpunan(s, nilai) == anggota)


BENAR, SALAH, MUNGKIN = "pasti benar", "pasti salah", "mungkin"
TDT = ("Tidak dapat ditentukan", lambda s: False)
HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu"]


def hari(x):  # sesi 1..6 = Senin pagi, Senin siang, Selasa pagi, ...
    return (x + 1) // 2


S42 = ["Kemal", "Lusi", "Miko", "Nadya"]
S50 = ["Fira", "Galuh", "Haris", "Ines"]
S61 = ["Ilyas", "Kezia", "Marwan", "Nayla"]
S64 = ["Sutisna", "Taufan", "Ujang", "Yusron", "Zulkifli"]

# Tiap soal: dict(dom, syarat, mode, opsi[, hip]). `hip` = pengandaian pada pertanyaan.
ANA = {
    36: dict(dom=urutan("Fadil Hesa Ilham Jasmin Kirana".split()), syarat=[
        lambda s: s["Ilham"] == 4, lambda s: s["Kirana"] == s["Fadil"] - 1,
        lambda s: s["Hesa"] < s["Kirana"], lambda s: s["Jasmin"] != 1],
        mode=BENAR, opsi=nama("Fadil Hesa Ilham Jasmin Kirana".split(), lambda s, n: s[n] == 5)),
    37: dict(dom=urutan("Elang Rajawali Merpati Kenari Nuri Camar".split()), syarat=[
        lambda s: s["Camar"] == 3, lambda s: s["Elang"] < s["Merpati"] and s["Elang"] < s["Nuri"],
        lambda s: s["Rajawali"] == s["Nuri"] + 1, lambda s: s["Kenari"] != 6],
        mode=BENAR, opsi=[
            ("lebih baik daripada Regu Camar", lambda s: s["Elang"] < s["Camar"]),
            ("Kenari meraih peringkat 2", lambda s: s["Kenari"] == 2),
            ("Nuri meraih peringkat 4", lambda s: s["Nuri"] == 4),
            ("Merpati meraih peringkat 6", lambda s: s["Merpati"] == 6),
            ("Rajawali berperingkat lebih baik", lambda s: s["Rajawali"] < s["Merpati"])]),
    38: dict(dom=urutan("Arga Bening Cakra Dara Elok Fikar".split(), range(6)), syarat=[
        lambda s: hadap(s["Arga"], s["Dara"]), lambda s: kiri_dari(s["Cakra"], s["Arga"]),
        lambda s: hadap(s["Fikar"], s["Cakra"]), lambda s: not sebelah(s["Elok"], s["Cakra"])],
        mode=BENAR, opsi=nama("Arga Bening Cakra Elok Fikar".split(), lambda s, n: kanan_dari(s[n], s["Dara"]))),
    39: dict(dom=urutan("Gani Hilmi Intan Jelita Krisna Laksmi".split()), syarat=[
        lambda s: s["Gani"] == 3, lambda s: s["Intan"] in (1, 6), lambda s: s["Jelita"] == s["Hilmi"] + 1,
        lambda s: abs(s["Krisna"] - s["Laksmi"]) != 1, lambda s: s["Laksmi"] not in (1, 6)],
        mode=BENAR, opsi=[
            ("Intan berdiri di posisi 1", lambda s: s["Intan"] == 1),
            ("Laksmi berdiri di posisi 2", lambda s: s["Laksmi"] == 2),
            ("Hilmi berdiri di posisi 5", lambda s: s["Hilmi"] == 5),
            ("Krisna berdiri di posisi 6", lambda s: s["Krisna"] == 6),
            ("Jelita berdiri bersebelahan dengan Gani", lambda s: abs(s["Jelita"] - s["Gani"]) == 1)]),
    40: dict(dom=urutan("Pangan Koperasi Perikanan Arsip Perpustakaan".split()), syarat=[
        lambda s: s["Perikanan"] == 1, lambda s: s["Arsip"] == s["Perpustakaan"] - 1,
        lambda s: s["Koperasi"] != 5, lambda s: s["Pangan"] < s["Arsip"]],
        mode=BENAR, opsi=[(h, lambda s, i=i: s["Perpustakaan"] == i) for i, h in enumerate(HARI[:5], 1)]),
    41: dict(dom=kelompok("Qonita Rendra Salsa Taufik Umay Vero".split(), "HB", {"H": 3, "B": 3}), syarat=[
        lambda s: s["Rendra"] == s["Taufik"], lambda s: s["Salsa"] != s["Rendra"], lambda s: s["Umay"] == "B",
        lambda s: s["Vero"] != s["Umay"], lambda s: s["Qonita"] != "H" or s["Vero"] == "B"],
        mode=BENAR, opsi=[tim(t, "H") for t in ["Rendra, Taufik, dan Vero", "Rendra, Taufik, dan Qonita",
                                              "Qonita, Salsa, dan Umay", "Rendra, Salsa, dan Vero",
                                              "Taufik, Umay, dan Vero"]]),
    42: dict(dom=cocok(S42, {"m": ["bus", "kereta", "motor", "sepeda"], "d": ["Humas", "Keuangan", "TI", "Hukum"]}),
             syarat=[
        lambda s: s["Kemal_m"] not in ("bus", "kereta"),
        lambda s: s[siapa(s, "m", "sepeda") + "_d"] == "Humas",
        lambda s: s["Lusi_d"] == "Keuangan", lambda s: s["Nadya_m"] == "kereta",
        lambda s: s["Miko_d"] not in ("Humas", "TI"), lambda s: s["Lusi_m"] != "motor"],
        mode=BENAR, opsi=[(d, lambda s, d=d: s[siapa(s, "m", "motor") + "_d"] == d)
                          for d in ["Humas", "Keuangan", "TI", "Hukum"]] + [TDT]),
    43: dict(dom=urutan("Rafi Sekar Tegar Ulya Vino Wira Yasmin Zidan".split(), range(8)), syarat=[
        lambda s: hadap(s["Rafi"], s["Ulya"], 8), lambda s: kanan_dari(s["Sekar"], s["Rafi"], 8),
        lambda s: kiri_dari(s["Tegar"], s["Ulya"], 8), lambda s: hadap(s["Vino"], s["Sekar"], 8),
        lambda s: hadap(s["Yasmin"], s["Zidan"], 8)],
        mode=BENAR, opsi=nama("Sekar Wira Yasmin Zidan Tegar".split(), lambda s, n: kiri_dari(s[n], s["Rafi"], 8))),
    # kursi 0,1,2 = U1,U2,U3; kursi 3,4,5 = S1,S2,S3; kursi i berhadapan dengan i+3
    44: dict(dom=urutan("Hamid Indri Jefri Kania Lingga Malik".split(), range(6)), syarat=[
        lambda s: s["Hamid"] == 0, lambda s: abs(s["Kania"] - s["Jefri"]) == 3, lambda s: s["Jefri"] < 3,
        lambda s: s["Indri"] >= 3 and s["Malik"] // 3 == 1 and abs(s["Indri"] - s["Malik"]) == 1,
        lambda s: abs(s["Lingga"] - s["Hamid"]) != 3],
        mode=BENAR, opsi=nama("Indri Jefri Lingga Malik Kania".split(), lambda s, n: s[n] == 1)),
    45: dict(dom=pilih("Nando Olivia Pandu Rara Satria Tasya".split(), 3), syarat=[
        lambda s: not s["Nando"] or s["Olivia"], lambda s: not (s["Pandu"] and s["Rara"]),
        lambda s: not s["Satria"] or not s["Tasya"], lambda s: s["Pandu"] or s["Tasya"]],
        mode=MUNGKIN, opsi=[tim(t, True) for t in ["Nando, Olivia, dan Tasya", "Nando, Pandu, dan Rara",
                                                 "Nando, Satria, dan Tasya", "Olivia, Rara, dan Satria",
                                                 "Pandu, Satria, dan Tasya"]]),
    46: dict(dom=urutan("Sindang Talaga Wanareja Bojong Kertajaya Lebaksari".split()), syarat=[
        lambda s: s["Bojong"] < s["Talaga"], lambda s: s["Wanareja"] == s["Sindang"] + 1,
        lambda s: s["Kertajaya"] == 3, lambda s: s["Lebaksari"] != 1],
        hip=[lambda s: s["Talaga"] == 5],
        mode=BENAR, opsi=nama("Sindang Wanareja Bojong Lebaksari Kertajaya".split(), lambda s, n: s[n] == 6)),
    47: dict(dom=urutan("Ahmad Budiman Chandra Darsono Effendi".split()), syarat=[
        lambda s: s["Effendi"] < s["Budiman"] < s["Chandra"], lambda s: s["Ahmad"] != 1,
        lambda s: s["Darsono"] == s["Ahmad"] + 1, lambda s: s["Chandra"] != 5],
        mode=BENAR, opsi=nama("Ahmad Budiman Chandra Darsono Effendi".split(), lambda s, n: s[n] == 4)),
    # pernyataan: Wahyu "bukan saya", Yanti "Zainal", Zainal "Asri", Asri "Zainal berbohong"
    48: dict(dom=pilih("Wahyu Yanti Zainal Asri".split(), 1), syarat=[
        lambda s: sum([not s["Wahyu"], s["Zainal"], s["Asri"], not s["Asri"]]) == 1],
        mode=BENAR, opsi=nama("Wahyu Yanti Zainal Asri".split(), lambda s, n: s[n]) + [TDT]),
    49: dict(dom=urutan("Etika Anggaran Arsip Komunikasi Pengadaan Statistik".split()), syarat=[
        lambda s: s["Etika"] == 1,
        lambda s: hari(s["Anggaran"]) == hari(s["Pengadaan"]) and s["Anggaran"] < s["Pengadaan"],
        lambda s: s["Statistik"] % 2 == 0 and hari(s["Statistik"]) != 1,
        lambda s: s["Arsip"] % 2 == 1, lambda s: hari(s["Komunikasi"]) != 3],
        mode=BENAR, opsi=[
            ("Komunikasi dijadwalkan Senin siang", lambda s: s["Komunikasi"] == 2),
            ("Arsip Digital dijadwalkan Selasa pagi", lambda s: s["Arsip"] == 3),
            ("Statistik dijadwalkan Rabu siang", lambda s: s["Statistik"] == 6),
            ("Anggaran dijadwalkan Selasa pagi", lambda s: s["Anggaran"] == 3),
            ("Pengadaan dijadwalkan Rabu siang", lambda s: s["Pengadaan"] == 6)]),
    50: dict(dom=cocok(S50, {"p": ["Stunting", "Sanitasi", "Literasi", "UMKM"],
                             "k": ["Kenanga", "Melati", "Mawar", "Anggrek"]}), syarat=[
        lambda s: s["Fira_p"] == "Literasi", lambda s: s["Haris_p"] == "Stunting",
        lambda s: s[siapa(s, "p", "UMKM") + "_k"] == "Mawar",
        lambda s: s["Galuh_k"] not in ("Mawar", "Kenanga"),
        lambda s: s[siapa(s, "p", "Stunting") + "_k"] != "Melati", lambda s: s["Fira_k"] != "Anggrek"],
        mode=BENAR, opsi=[
            ("Ines bertugas di Kelurahan Mawar", lambda s: s["Ines_k"] == "Mawar"),
            ("Haris bertugas di Kelurahan Anggrek", lambda s: s["Haris_k"] == "Anggrek"),
            ("Fira bertugas di Kelurahan Kenanga", lambda s: s["Fira_k"] == "Kenanga"),
            ("Galuh bertugas di Kelurahan Melati", lambda s: s["Galuh_k"] == "Melati"),
            ("Program Sanitasi", lambda s: s[siapa(s, "p", "Sanitasi") + "_k"] == "Anggrek")]),
    # peringkat 1 = paling tinggi
    51: dict(dom=urutan("Bagas Cinta Dodi Elsa Fajri".split()), syarat=[
        lambda s: s["Bagas"] < s["Cinta"], lambda s: s["Dodi"] < s["Bagas"], lambda s: s["Cinta"] < s["Elsa"],
        lambda s: s["Fajri"] < s["Elsa"], lambda s: s["Bagas"] < s["Fajri"]],
        mode=BENAR, opsi=[
            ("Elsa adalah atlet paling pendek", lambda s: s["Elsa"] == 5),
            ("Cinta adalah atlet tertinggi ketiga", lambda s: s["Cinta"] == 3),
            ("Fajri lebih tinggi daripada Cinta", lambda s: s["Fajri"] < s["Cinta"]),
            ("Bagas adalah atlet paling tinggi", lambda s: s["Bagas"] == 1),
            ("Cinta lebih pendek daripada Elsa", lambda s: s["Cinta"] > s["Elsa"])]),
    52: dict(dom=urutan("Ratih Sandi Teddy Vira Yogi".split(), range(5)), syarat=[
        lambda s: kanan_dari(s["Sandi"], s["Ratih"], 5), lambda s: not sebelah(s["Teddy"], s["Ratih"], 5),
        lambda s: kiri_dari(s["Vira"], s["Teddy"], 5)],
        mode=BENAR, opsi=nama("Sandi Teddy Vira Yogi".split(), lambda s, n: kiri_dari(s[n], s["Ratih"], 5)) + [TDT]),
    53: dict(dom=kelompok("Arya Bilqis Ciko Dinda Eza Febi Gibran".split(), "ABC", {"A": 3, "B": 2, "C": 2}), syarat=[
        lambda s: s["Arya"] == s["Bilqis"], lambda s: s["Ciko"] == "C", lambda s: s["Febi"] == "A",
        lambda s: s["Gibran"] != s["Ciko"], lambda s: s["Eza"] != "A"],
        mode=SALAH, opsi=[
            ("Arya naik Mobil B dan Dinda", lambda s: s["Arya"] == "B" and s["Dinda"] == "C"),
            ("Eza naik Mobil C", lambda s: s["Eza"] == "C"),
            ("Gibran naik Mobil A", lambda s: s["Gibran"] == "A"),
            ("Dinda satu mobil dengan Ciko", lambda s: s["Dinda"] == s["Ciko"]),
            ("Arya naik Mobil A dan Eza", lambda s: s["Arya"] == "A" and s["Eza"] == "B")]),
    54: dict(dom=urutan("Anjani Banyu Cempaka Danang Erlin Fauzan Gendis".split()), syarat=[
        lambda s: s["Danang"] == 4, lambda s: s["Erlin"] == 7,
        lambda s: s["Banyu"] < s["Anjani"] and s["Banyu"] < s["Gendis"],
        lambda s: s["Cempaka"] == s["Gendis"] + 1, lambda s: s["Fauzan"] != 1],
        mode=BENAR, opsi=[
            ("Banyu tampil pertama", lambda s: s["Banyu"] == 1),
            ("Cempaka tampil keenam", lambda s: s["Cempaka"] == 6),
            ("Anjani tampil kelima", lambda s: s["Anjani"] == 5),
            ("Gendis tampil kedua", lambda s: s["Gendis"] == 2),
            ("Fauzan tampil ketiga", lambda s: s["Fauzan"] == 3)]),
    55: dict(dom=urutan("Musrenbang Bimtek Rakor Monev".split(), range(1, 7)), syarat=[
        lambda s: s["Rakor"] == 3, lambda s: s["Monev"] == s["Bimtek"] + 2,
        lambda s: s["Musrenbang"] < s["Rakor"], lambda s: 1 not in s.values()],
        mode=BENAR, opsi=[(b, lambda s, m=m: m not in s.values())
                          for m, b in zip(range(2, 7), ["Februari", "Maret", "April", "Mei", "Juni"])]),
    56: dict(dom=pilih("Laila Mahes Novi Prima Qais Rosi Sakti".split(), 4), syarat=[
        lambda s: s["Sakti"], lambda s: not (s["Laila"] and s["Mahes"]), lambda s: not s["Novi"] or s["Prima"],
        lambda s: s["Qais"] == s["Rosi"], lambda s: not s["Laila"] or not s["Sakti"]],
        hip=[lambda s: not s["Mahes"]],
        mode=BENAR, opsi=[
            ("Prima dipilih", lambda s: s["Prima"]),
            ("Novi dipilih", lambda s: s["Novi"]),
            ("Laila dipilih", lambda s: s["Laila"]),
            ("Qais tidak dipilih", lambda s: not s["Qais"]),
            ("Novi dan Prima dipilih", lambda s: s["Novi"] and s["Prima"])]),
    57: dict(dom=urutan("ambulans pemadam truk bus derek".split()), syarat=[
        lambda s: s["ambulans"] in (1, 5), lambda s: abs(s["pemadam"] - s["ambulans"]) == 1,
        lambda s: s["truk"] not in (1, 5) and abs(s["truk"] - s["pemadam"]) != 1,
        lambda s: s["derek"] < s["bus"]],
        mode=BENAR, opsi=[
            ("Truk sampah diparkir bersebelahan", lambda s: abs(s["truk"] - s["derek"]) == 1),
            ("Ambulans diparkir di slot 1", lambda s: s["ambulans"] == 1),
            ("Bus sekolah diparkir di slot 5", lambda s: s["bus"] == 5),
            ("Mobil pemadam diparkir di slot 2", lambda s: s["pemadam"] == 2),
            ("Bus sekolah diparkir bersebelahan", lambda s: abs(s["bus"] - s["ambulans"]) == 1)]),
    # peringkat 1 = balita terbanyak
    58: dict(dom=urutan("Melur Dahlia Teratai Kamboja Seruni".split()), syarat=[
        lambda s: s["Dahlia"] < s["Teratai"], lambda s: s["Kamboja"] < s["Melur"] < s["Dahlia"],
        lambda s: s["Dahlia"] < s["Seruni"] < s["Teratai"]],
        mode=BENAR, opsi=nama("Melur Dahlia Teratai Kamboja Seruni".split(), lambda s, n: s[n] == 3)),
    59: dict(dom=urutan("Bagja Cantika Dharma Eriska Faisal Hasna".split(), range(6)), syarat=[
        lambda s: hadap(s["Bagja"], s["Eriska"]), lambda s: sebelah(s["Cantika"], s["Bagja"]),
        lambda s: kanan_dari(s["Faisal"], s["Eriska"]), lambda s: not sebelah(s["Dharma"], s["Cantika"])],
        mode=SALAH, opsi=[
            ("Hasna bersebelahan dengan Faisal", lambda s: sebelah(s["Hasna"], s["Faisal"])),
            ("Dharma bersebelahan dengan Eriska", lambda s: sebelah(s["Dharma"], s["Eriska"])),
            ("Cantika duduk tepat di sebelah kiri Bagja", lambda s: kiri_dari(s["Cantika"], s["Bagja"])),
            ("Hasna berhadapan dengan Cantika", lambda s: hadap(s["Hasna"], s["Cantika"])),
            ("Dharma berhadapan dengan Faisal", lambda s: hadap(s["Dharma"], s["Faisal"]))]),
    # urutan 1..5 = pukul 06.00..10.00
    60: dict(dom=urutan("Bandung Cirebon Garut Tasikmalaya Sukabumi".split()), syarat=[
        lambda s: s["Cirebon"] == 3, lambda s: s["Garut"] < s["Bandung"],
        lambda s: s["Sukabumi"] == s["Tasikmalaya"] + 1, lambda s: s["Bandung"] != 5],
        mode=BENAR, opsi=[(f"{i + 5:02d}.00", lambda s, i=i: s["Tasikmalaya"] == i) for i in range(1, 6)]),
    61: dict(dom=cocok(S61, {"d": ["Kepemimpinan", "Keuangan Daerah", "Pengadaan", "Kearsipan"],
                             "k": ["Bogor", "Bandung", "Yogyakarta", "Makassar"]}), syarat=[
        lambda s: s["Ilyas_k"] == "Bandung", lambda s: s[siapa(s, "d", "Pengadaan") + "_k"] == "Makassar",
        lambda s: s["Kezia_d"] not in ("Kepemimpinan", "Kearsipan"), lambda s: s["Marwan_d"] == "Kearsipan",
        lambda s: s["Nayla_k"] != "Yogyakarta", lambda s: s[siapa(s, "d", "Kepemimpinan") + "_k"] != "Bogor"],
        mode=BENAR, opsi=[
            ("Ilyas mengikuti diklat Kepemimpinan", lambda s: s["Ilyas_d"] == "Kepemimpinan"),
            ("Kezia mengikuti diklat di Makassar", lambda s: s["Kezia_k"] == "Makassar"),
            ("Nayla mengikuti diklat Pengadaan", lambda s: s["Nayla_d"] == "Pengadaan"),
            ("Marwan mengikuti diklat di Yogyakarta", lambda s: s["Marwan_k"] == "Yogyakarta"),
            ("Diklat Keuangan Daerah", lambda s: s[siapa(s, "d", "Keuangan Daerah") + "_k"] == "Bogor")]),
    62: dict(dom=kelompok("Cikole Dawuan Gempol Jatisari Karangsari Pasirjaya".split(), (1, 2, 3), {1: 2, 2: 2, 3: 2}),
             syarat=[
        lambda s: s["Cikole"] < s["Dawuan"], lambda s: s["Gempol"] == 2,
        lambda s: s["Jatisari"] == s["Karangsari"], lambda s: s["Pasirjaya"] != 1],
        mode=BENAR, opsi=nama("Cikole Dawuan Gempol Jatisari Karangsari".split(),
                              lambda s, n: s[n] == s["Pasirjaya"])),
    # posisi 1 = paling bawah
    63: dict(dom=urutan("2019 2020 2021 2022 2023".split()), syarat=[
        lambda s: s["2019"] == 2, lambda s: s["2021"] == s["2019"] + 1,
        lambda s: s["2023"] not in (1, 5), lambda s: s["2020"] < s["2022"]],
        mode=BENAR, opsi=nama("2019 2020 2021 2022 2023".split(), lambda s, n: s[n] == 5)),
    64: dict(dom=cocok(S64, {"n": [1, 2, 3, 4, 5], "w": ["hijau", "kuning", "biru", "putih", "merah"]}), syarat=[
        lambda s: s["Taufan_n"] == 1, lambda s: s[siapa(s, "n", 3) + "_w"] == "merah",
        lambda s: s[siapa(s, "w", "hijau") + "_n"] == s[siapa(s, "w", "putih") + "_n"] - 1,
        lambda s: s["Zulkifli_w"] == "putih", lambda s: s["Ujang_w"] == "biru",
        lambda s: s["Sutisna_w"] != "kuning", lambda s: s["Yusron_w"] != "merah"],
        mode=BENAR, opsi=[
            ("Sutisna tinggal di rumah berwarna merah", lambda s: s["Sutisna_w"] == "merah"),
            ("Rumah Taufan berwarna kuning", lambda s: s["Taufan_w"] == "kuning"),
            ("Yusron tinggal di rumah hijau", lambda s: s["Yusron_w"] == "hijau"),
            ("Ujang tinggal di rumah nomor 2", lambda s: s["Ujang_n"] == 2),
            ("Zulkifli tinggal di rumah nomor 5", lambda s: s["Zulkifli_n"] == 5)]),
    65: dict(dom=urutan("Alamanda Bougenville Cendana Gardenia Edelweis Flamboyan".split()), syarat=[
        lambda s: s["Cendana"] < s["Alamanda"], lambda s: s["Edelweis"] == 3,
        lambda s: s["Flamboyan"] == s["Bougenville"] + 1, lambda s: s["Gardenia"] not in (1, 6)],
        hip=[lambda s: s["Bougenville"] == 1],
        mode=BENAR, opsi=[(h, lambda s, i=i: s["Alamanda"] == i) for i, h in enumerate(HARI, 1) if i >= 2]),
    # catatan laci 1-4; tepat satu yang benar
    66: dict(dom=[{"k": i} for i in range(1, 5)], syarat=[
        lambda s: sum([s["k"] in (2, 3), s["k"] != 1, s["k"] == 4, s["k"] != 2]) == 1],
        mode=BENAR, opsi=[(f"Laci {i}", lambda s, i=i: s["k"] == i) for i in range(1, 5)] + [TDT]),
    67: dict(dom=urutan("Abel Bonar Cecil Dafa Edo".split()), syarat=[
        lambda s: s["Bonar"] == 1, lambda s: s["Edo"] in (2, 4), lambda s: s["Dafa"] not in (1, 5),
        lambda s: abs(s["Abel"] - s["Cecil"]) == 1, lambda s: abs(s["Cecil"] - s["Dafa"]) != 1],
        mode=BENAR, opsi=nama("Abel Cecil Dafa Edo".split(), lambda s, n: s[n] == 4) + [TDT]),
    68: dict(dom=urutan("Kendari Mataram Palu Sorong Tarakan Bengkulu".split()), syarat=[
        lambda s: s["Palu"] == s["Mataram"] + 2, lambda s: s["Bengkulu"] in (1, 6),
        lambda s: s["Sorong"] > s["Palu"], lambda s: s["Tarakan"] < s["Mataram"], lambda s: s["Kendari"] != 2],
        mode=BENAR, opsi=[
            ("Kendari dikunjungi tepat setelah Mataram", lambda s: s["Kendari"] == s["Mataram"] + 1),
            ("Sorong dikunjungi terakhir", lambda s: s["Sorong"] == 6),
            ("Tarakan dikunjungi kedua", lambda s: s["Tarakan"] == 2),
            ("Palu dikunjungi kelima", lambda s: s["Palu"] == 5),
            ("Bengkulu dikunjungi pertama", lambda s: s["Bengkulu"] == 1)]),
    69: dict(dom=urutan("Aji Bonita Cahaya Daniel Eka Firman Gema Hening".split(), range(8)), syarat=[
        lambda s: hadap(s["Aji"], s["Eka"], 8), lambda s: kanan_dari(s["Bonita"], s["Aji"], 8),
        lambda s: sebelah(s["Daniel"], s["Eka"], 8), lambda s: hadap(s["Hening"], s["Daniel"], 8),
        lambda s: hadap(s["Cahaya"], s["Gema"], 8)],
        mode=BENAR, opsi=nama("Aji Bonita Cahaya Gema Hening".split(), lambda s, n: hadap(s[n], s["Firman"], 8))),
    70: dict(dom=kelompok("Irawan Juli Kamila Mirna Nabil Oktavia".split(), "PSM", {"P": 2, "S": 2, "M": 2}), syarat=[
        lambda s: s["Irawan"] != s["Juli"], lambda s: s["Kamila"] == "M",
        lambda s: s["Mirna"] == s["Nabil"], lambda s: s["Oktavia"] != "P"],
        hip=[lambda s: s["Irawan"] == "M"],
        mode=BENAR, opsi=[tim(t, "P") for t in ["Mirna dan Nabil", "Juli dan Oktavia", "Juli dan Mirna",
                                              "Nabil dan Oktavia", "Juli dan Nabil"]]),
}


def cek_analitis(spec):
    dasar = [s for s in spec["dom"] if all(c(s) for c in spec["syarat"])]
    if not dasar:
        return None, "tidak ada susunan yang memenuhi syarat"
    sols = [s for s in dasar if all(c(s) for c in spec.get("hip", []))]
    if not sols:
        return None, "pengandaian pada pertanyaan bertentangan dengan syarat"
    benar = []
    for i, (_, f) in enumerate(spec["opsi"]):
        nilai = [bool(f(s)) for s in sols]
        if spec["mode"] == BENAR and all(nilai):
            benar.append(i)
        elif spec["mode"] == SALAH:
            if not any(nilai):
                benar.append(i)
            elif all(nilai):
                return None, f"opsi '{spec['opsi'][i][0]}' selalu benar, padahal soal menanyakan yang pasti salah"
        elif spec["mode"] == MUNGKIN and any(nilai):
            benar.append(i)
    info = f"{len(sols)} susunan sah" + (f" (dari {len(dasar)} sebelum pengandaian)" if spec.get("hip") else "")
    return benar, info


# ===================== analogi: struktur dan jenis relasi =====================

# Tiap soal: (relasi stem, [(potongan teks opsi, relasi opsi)]).
ANL = {
    36: ("alat - fungsi", [("Bor : melubangi", "alat - fungsi"), ("Kayu : tukang", "bahan - pelaku"),
         ("Paku : palu", "pasangan alat"), ("Meja : kayu", "produk - bahan"), ("Tukang : bengkel", "profesi - tempat")]),
    37: ("bagian - keseluruhan", [("Baling-baling : helikopter", "bagian - keseluruhan"), ("Benang : kain", "bahan - produk"),
         ("Pilot : helikopter", "pelaku - kendaraan"), ("Hanggar : pesawat", "tempat - benda"),
         ("Bensin : mesin", "bahan bakar - pemakai")]),
    38: ("sebab - akibat", [("Korsleting listrik : kebakaran", "sebab - akibat"), ("Abu vulkanik : masker", "bahaya - pelindung"),
         ("Kawah : gunung", "bagian - keseluruhan"), ("Pemadam : api", "alat - sasaran"),
         ("Asap : cerobong", "benda - tempat keluar")]),
    39: ("profesi - tempat kerja", [("Apoteker : apotek", "profesi - tempat kerja"), ("Penulis : buku", "profesi - hasil"),
         ("Kurator : lukisan", "profesi - objek"), ("Kasir : uang", "profesi - objek"), ("Hakim : palu", "profesi - alat")]),
    40: ("tingkat intensitas", [("Berbisik : berteriak", "tingkat intensitas"), ("Berlari kencang : berhenti", "gerak - berhenti"),
         ("Berenang : menyelam", "dua kegiatan berbeda"), ("Duduk : berdiri", "perubahan posisi"),
         ("Berjalan : trotoar", "kegiatan - tempat")]),
    41: ("bahan - produk", [("Pasir silika : kaca", "bahan - produk"), ("Benang : penjahit", "bahan - pemakai"),
         ("Gelas : air", "wadah - isi"), ("Kain : gunting", "bahan - alat"), ("Kaca : bening", "benda - sifat")]),
    42: ("profesi - alat - tempat kerja", [("Penata rambut : gunting : salon", "profesi - alat - tempat kerja"),
         ("Guru : murid : sekolah", "profesi - sasaran - tempat"), ("Pelukis : kanvas : lukisan", "profesi - media - hasil"),
         ("Petugas pemadam : selang : api", "profesi - alat - sasaran"),
         ("Montir : bengkel : obeng", "profesi - tempat - alat")]),
    43: ("antonim", [("Konkret", "antonim"), ("Teoretis", "kata berkaitan"), ("Khayal", "makna mirip"),
         ("Samar", "makna mirip"), ("Rumit", "kata berkaitan")]),
    44: ("sinonim", [("Lugas : terus terang", "sinonim"), ("Terang : gelap", "antonim"), ("Lampu : cahaya", "sumber - hasil"),
         ("Redup : padam", "tingkat intensitas"), ("Bulan purnama : malam hari", "benda - waktu")]),
    45: ("alat ukur - besaran", [("Barometer : tekanan udara", "alat ukur - besaran"), ("Kincir : angin", "benda - tenaga penggerak"),
         ("Timbangan : pasar", "alat - tempat"), ("Teropong : bintang", "alat - objek amatan"),
         ("Meteran : penjahit", "alat - pemakai")]),
    46: ("hewan - habitat", [("Penguin : Antarktika", "hewan - habitat"), ("Gurun : kaktus", "habitat - penghuni"),
         ("Kuda : pelana", "hewan - perlengkapan"), ("Ikan : sisik", "hewan - bagian tubuh"), ("Sapi perah : rumput gajah", "hewan - makanan")]),
    47: ("profesi - hasil kerja", [("Pandai besi : parang", "profesi - hasil kerja"), ("Penjahit : jarum", "profesi - alat"),
         ("Besi : parang", "bahan - produk"), ("Tukang kebun : taman", "profesi - tempat kerja"),
         ("Penerjemah : kamus", "profesi - alat bantu")]),
    48: ("kekurangan - akibat", [("Kalsium : pengeroposan tulang", "kekurangan - akibat"), ("Garam : hipertensi", "kelebihan - akibat"),
         ("Gula : energi", "zat - hasil"), ("Obat : penyakit", "penawar - sasaran"), ("Susu : kalsium", "sumber - kandungan")]),
    49: ("jenis - golongan", [("Hiu : ikan", "jenis - golongan"), ("Planet : tata surya", "bagian - sistem"),
         ("Ikan : laut", "hewan - habitat"), ("Matahari : panas", "benda - hasil"), ("Bumi : bulan", "planet - satelit")]),
    50: ("kegiatan - hasil", [("Berwawasan", "kegiatan - hasil"), ("Buku", "kegiatan - objek"),
         ("Perpustakaan", "kegiatan - tempat"), ("Huruf", "kegiatan - unsur"), ("Penulis", "kegiatan - pelaku lain")]),
    51: ("bagian - keseluruhan", [("Pasal : undang-undang", "bagian - keseluruhan"), ("Notaris : akta", "profesi - hasil"),
         ("Undang-undang : DPR", "produk - pembuat"), ("Pasal : ayat", "keseluruhan - bagian"),
         ("Kontrak kerja : perjanjian kerja", "sinonim")]),
    52: ("profesi - tempat kerja", [("Pramusaji : restoran", "profesi - tempat kerja"), ("Narapidana : penjara", "penghuni - tempat"),
         ("Koki : resep", "profesi - pedoman"), ("Pelayan : nampan", "profesi - alat"), ("Restoran : menu", "tempat - isi")]),
    53: ("tingkat intensitas", [("Dingin", "tingkat intensitas"), ("Segar", "kesan"), ("Angin", "penyebab"),
         ("Hangat", "lawan arah"), ("Pagi", "waktu")]),
    54: ("tingkatan wilayah", [("Kabupaten : provinsi", "tingkatan wilayah"), ("Camat : kecamatan", "pejabat - wilayah"),
         ("Desa : kepala desa", "wilayah - pejabat"), ("Kecamatan : kelurahan", "tingkatan terbalik"),
         ("RT : warga", "wadah - anggota")]),
    55: ("alat - fungsi", [("Mengukur sudut", "alat - fungsi"), ("Penggaris", "alat lain"), ("Menghitung luas", "fungsi lain"),
         ("Geometri", "alat - bidang ilmu"), ("Membuat lingkaran", "fungsi alat lain")]),
    56: ("urutan tahap pertumbuhan", [("Telur : anak ayam : ayam", "urutan tahap pertumbuhan"),
         ("Anak ayam : telur : ayam", "urutan salah"), ("Akar : batang : daun", "bagian tumbuhan"),
         ("Sawah : padi : beras", "tempat - tanaman - hasil olahan"), ("Bayi : dewasa : anak-anak", "urutan salah")]),
    57: ("simbol - makna", [("Timbangan : keadilan", "simbol - makna"), ("Burung : sayap", "keseluruhan - bagian"),
         ("Bunga : taman", "benda - tempat"), ("Gedung pengadilan : hakim", "tempat - profesi"), ("Rantai : besi", "benda - bahan")]),
    58: ("bahan - produk", [("Kelapa : santan", "bahan - produk"), ("Tapioka : singkong", "produk - bahan"),
         ("Pisang : kulit", "keseluruhan - bagian"), ("Padi : sawah", "tanaman - tempat"), ("Jagung : kuning", "benda - warna")]),
    59: ("profesi - alat", [("Pelukis : kuas", "profesi - alat"), ("Kuas : cat", "alat - bahan"),
         ("Penyanyi : panggung", "profesi - tempat"), ("Radio : siaran", "media - isi"), ("Penulis : novel", "profesi - hasil")]),
    60: ("sebab - akibat", [("Serangan hama - kecelakaan lalu lintas", "sebab - akibat"), ("Petani - polisi", "pelaku"),
         ("Sawah - jalan raya", "tempat"), ("Pupuk - kendaraan", "sarana"), ("Panen raya - jalan tol", "kejadian - tempat")]),
    61: ("antonim", [("Inklusif : eksklusif", "antonim"), ("Implisit : tersirat", "sinonim"), ("Konkret : nyata", "sinonim"),
         ("Eksternal : dari luar", "sinonim"), ("Eksplisit : tegas", "sinonim")]),
    62: ("anggota - kumpulan", [("Pulau : kepulauan", "anggota - kumpulan"), ("Lebah : madu", "hewan - hasil"),
         ("Laut : pulau", "pengelilingi - yang dikelilingi"), ("Pulau : pantai berpasir", "keseluruhan - bagian"),
         ("Sarang : lebah", "tempat - penghuni")]),
    63: ("benda - sifat", [("Kaca : rapuh", "benda - sifat"), ("Lentur : kaku", "antonim"), ("Karet : ban", "bahan - produk"),
         ("Besi : karat", "benda - hasil proses"), ("Kayu : pohon", "bahan - asal")]),
    64: ("sinonim", [("Meskipun", "sinonim"), ("Karena", "hubungan sebab"), ("Sehingga", "hubungan akibat"),
         ("Bahkan", "hubungan penguatan"), ("Apabila", "hubungan syarat")]),
    65: ("alat - fungsi", [("Pengeras suara : menguatkan bunyi", "alat - fungsi"), ("Kacamata : mata", "alat - bagian tubuh"),
         ("Mikrofon : penyanyi", "alat - pemakai"), ("Suara : telinga", "rangsang - indra"), ("Lensa : kaca", "benda - bahan")]),
    66: ("pelaku - tindakan", [("Mediator : mendamaikan", "pelaku - tindakan"), ("Penyidik : tersangka", "pelaku - objek"),
         ("Notulis : rapat", "pelaku - acara"), ("Bendahara : uang", "pelaku - objek"), ("Juru bicara : kantor pemerintah", "pelaku - tempat")]),
    67: ("satuan bertingkat naik", [("Miligram : gram : kilogram", "satuan bertingkat naik"),
         ("Gram : ons : miligram", "urutan acak"), ("Detik : jam : menit", "urutan acak"),
         ("Liter : meter : gram", "besaran berbeda"), ("Mililiter : kilogram : liter", "besaran campur")]),
    68: ("awal - akhir", [("Pembukaan : penutup", "awal - akhir"), ("Bab : buku", "bagian - keseluruhan"),
         ("Prolog : pendahuluan", "sinonim"), ("Kata pengantar : daftar isi", "sama-sama bagian awal"),
         ("Sinopsis : novel", "ringkasan - karya")]),
    69: ("alat - objek kerja", [("Kunci pas : mur", "alat - objek kerja"), ("Palu : tukang", "alat - pemakai"),
         ("Obeng : memutar", "alat - fungsi"), ("Paku : kayu", "pengikat - bahan"), ("Sekrup : besi", "benda - bahan")]),
    70: ("sinonim", [("Restorasi : pemulihan", "sinonim"), ("Akselerasi : perlambatan", "antonim"),
         ("Inovasi : penemu", "hasil - pelaku"), ("Restorasi : restoran", "kemiripan bunyi"),
         ("Evakuasi : bencana", "tindakan - penyebab")]),
}


def bentuk_ok(stem, teks):
    if "... : ... : ..." in stem:
        return teks.count(" : ") == 2
    if "... : ..." in stem:
        return teks.count(" : ") == 1 and " - " not in teks
    if stem.count("...") == 2:
        return teks.count(" - ") == 1 and ":" not in teks
    if stem.count("...") == 1:
        return ":" not in teks and " - " not in teks
    return False


def cek_analogi(q, spec):
    rel_stem, opsi = spec
    masalah = []
    if " = " not in q["stem"] and " :: " not in q["stem"]:
        masalah.append("stem tidak berbentuk A : B = C : D")
    for o in q["options"]:
        if not bentuk_ok(q["stem"], o["text"]):
            masalah.append(f"bentuk opsi {o['key']} tidak sesuai pola stem")
    benar = [i for i, (_, r) in enumerate(opsi) if r == rel_stem]
    return benar, masalah


# ===================== utama =====================

def kunci_json(q):
    return next(o["key"] for o in q["options"] if o["score"] == 5)


def petakan(q, opsi):
    """Kembalikan huruf JSON untuk tiap opsi spesifikasi, atau daftar masalah."""
    huruf, masalah = [], []
    for potongan, _ in opsi:
        sama = [o["key"] for o in q["options"] if o["text"].lower() == potongan.lower()]
        cocok_ = sama or [o["key"] for o in q["options"] if potongan.lower() in o["text"].lower()]
        if len(cocok_) != 1:
            masalah.append(f"potongan '{potongan}' cocok dengan {len(cocok_)} opsi")
        huruf.append(cocok_[0] if cocok_ else "?")
    if not masalah and sorted(huruf) != list("ABCDE"):
        masalah.append(f"pemetaan opsi tidak lengkap: {huruf}")
    return huruf, masalah


def main():
    gagal = 0
    relasi_stem = set()
    for tag in ("analogi", "silogisme", "analitis"):
        print(f"== {tag} ==")
        for no in NOMOR:
            qid = f"tiu-verbal-{tag}-{no:04d}"
            q = DATA.get(qid)
            spec = {"analogi": ANL, "silogisme": SIL, "analitis": ANA}[tag].get(no)
            if q is None or spec is None:
                print(f"  {qid}: GAGAL, soal atau spesifikasi tidak ada")
                gagal += 1
                continue
            opsi = spec[1] if tag == "analogi" else spec["opsi"]
            huruf, masalah = petakan(q, opsi)
            if tag == "analogi":
                relasi_stem.add(spec[0])
                idx, m2 = cek_analogi(q, spec)
                masalah += m2
                info = spec[0]
            elif tag == "silogisme":
                idx, info = cek_silogisme(spec)
            else:
                idx, info = cek_analitis(spec)
            kunci = kunci_json(q)
            if idx is None:
                masalah.append(info)
            elif not masalah and [huruf[i] for i in idx] != [kunci]:
                masalah.append(f"opsi benar menurut cek = {[huruf[i] for i in idx]}, kunci JSON = {kunci}")
            if masalah:
                gagal += 1
                print(f"  {qid}: GAGAL ({info}); " + "; ".join(masalah))
            else:
                print(f"  {qid}: ok, kunci {kunci} ({info})")
    print(f"\nanalogi: {len(relasi_stem)} jenis relasi stem: {', '.join(sorted(relasi_stem))}")
    if len(relasi_stem) < 15:
        print("  GAGAL: jenis relasi kurang dari 15")
        gagal += 1
    print(f"\n{'SEMUA LOLOS' if not gagal else f'GAGAL: {gagal} soal'}")
    sys.exit(1 if gagal else 0)


if __name__ == "__main__":
    main()
