"""Cek kunci tiu-perbandingan-tiga-data.json (perbandingan kuantitatif tiga data).

Untuk setiap soal skrip ini:
- memastikan stem persis sama dengan teks soal yang tercatat di PROBLEMS
  (kalimat konteks, baris P, Q, R, dan kalimat tanya), sehingga yang dihitung
  memang yang ditanyakan;
- menghitung ulang P, Q, R secara eksak (Fraction atau sympy) untuk satu nilai
  tetap atau untuk banyak nilai yang diizinkan syarat soal;
- mem-parse kelima teks opsi menjadi relasi urutan (misalnya "R < P = Q" atau
  "Q > P > R") atau opsi "tidak dapat ditentukan";
- menentukan opsi yang benar TANPA membaca skor: relasi urutan benar jika
  berlaku untuk semua contoh, opsi "tidak dapat ditentukan" benar jika
  urutannya berubah di antara contoh;
- memastikan tepat satu opsi benar dan opsi itulah yang berskor 5.

Pemakaian: python check-tiu-perbandingan-tiga-data.py [tiu-perbandingan-tiga-data.json]
"""
import json
import sys
from collections import Counter
from fractions import Fraction as F
from pathlib import Path

import sympy as sp

sys.stdout.reconfigure(encoding="utf-8")

ASK = "Hubungan yang tepat antara P, Q, dan R adalah ..."
TDD = "hubungan P, Q, dan R tidak dapat ditentukan"
MIN_VAR_SAMPLES = 6  # soal bervariabel diuji dengan minimal sekian nilai, kecuali semua nilai dicacah (exhaustive)


# ---------- alat hitung ----------
def mean(xs):
    return F(sum(xs), len(xs))


def median(xs):
    s = sorted(xs)
    n = len(s)
    return F(s[n // 2]) if n % 2 else F(s[n // 2 - 1] + s[n // 2], 2)


def mode(xs):
    c = Counter(xs).most_common()
    assert len(c) == 1 or c[0][1] > c[1][1], "modus tidak tunggal"
    return F(c[0][0])


def pct(x):
    return F(x) / 100


def S(x):
    x = F(x)
    return sp.Rational(x.numerator, x.denominator)


def sgn(a, b):
    if isinstance(a, (int, F)) and isinstance(b, (int, F)):
        return (a > b) - (a < b)
    d = sp.sympify(a) - sp.sympify(b)
    if sp.simplify(d) == 0:
        return 0
    v = d.evalf(60)
    return 1 if v > 0 else -1


def sig(P, Q, R):
    """Urutan lemah ketiga besaran: (tanda P−Q, tanda Q−R, tanda P−R)."""
    return (sgn(P, Q), sgn(Q, R), sgn(P, R))


def sig_text(s):
    """Tulis urutan lemah sebagai rantai naik, misalnya 'R < P = Q'."""
    a, b, c = s
    cmp = {("P", "Q"): a, ("Q", "R"): b, ("P", "R"): c}
    cmp.update({(y, x): -v for (x, y), v in list(cmp.items())})
    rank = {x: sum(cmp[(x, y)] > 0 for y in "PQR" if y != x) for x in "PQR"}
    names = sorted("PQR", key=lambda n: (rank[n], n))
    out = names[0]
    for x, y in zip(names, names[1:]):
        out += (" = " if cmp[(x, y)] == 0 else " < ") + y
    return out


def parse_option(text):
    """'P < Q = R', 'Q > P > R', dst. -> signature; opsi tak tentu -> 'TDD'."""
    if text == TDD:
        return "TDD"
    tok = text.split(" ")
    if len(tok) != 5 or sorted(tok[0::2]) != ["P", "Q", "R"] or any(op not in ("<", ">", "=") for op in tok[1::2]):
        raise ValueError(f"opsi tidak dikenali: {text!r}")
    if {"<", ">"} <= set(tok[1::2]):
        raise ValueError(f"opsi mencampur < dan > dalam satu rantai: {text!r}")
    rank, r = {tok[0]: 0}, 0
    for op, name in zip(tok[1::2], tok[2::2]):
        r += {"<": 1, ">": -1, "=": 0}[op]
        rank[name] = r
    c = lambda x, y: (rank[x] > rank[y]) - (rank[x] < rank[y])  # noqa: E731
    return (c("P", "Q"), c("Q", "R"), c("P", "R"))


def exhaustive(f):
    """Penanda: sampler mencacah SEMUA nilai yang diizinkan, jadi jumlahnya boleh sedikit."""
    f.exhaustive = True
    return f


def rng(a, b, n):
    """n bilangan rasional di selang terbuka (a, b), termasuk yang dekat ujung."""
    a, b = F(a), F(b)
    inner = [a + (b - a) * F(i, n + 1) for i in range(1, n + 1)]
    return inner + [a + (b - a) / 1000, b - (b - a) / 1000]


# ---------- soal: konteks, baris data, dan cara menghitung ----------
PI = F(22, 7)


def s093():
    # 2x + y = 17, x + 2y = 13, aturan Cramer
    det = 2 * 2 - 1 * 1
    x = F(17 * 2 - 1 * 13, det)
    y = F(2 * 13 - 17 * 1, det)
    assert 2 * x + y == 17 and x + 2 * y == 13
    return [(f"x={x}, y={y}", x, y**2, x + y)]


def s102():
    k = 24
    s = F(k, 4)
    p = 8
    l_ = F(k, 2) - p
    a, b, c = 6, 8, 10
    assert a + b + c == k and a * a + b * b == c * c
    return [("tetap", s * s, p * l_, F(a * b, 2))]


def s105():
    out = []
    for s in [F(1, 2), 1, 3, F(7, 2), 10, 25, 100]:
        s = F(s)
        s2 = F(6, 5) * s
        out.append((f"s={s}", (4 * s2 - 4 * s) / (4 * s) * 100, (s2**2 - s**2) / s**2 * 100, F(40)))
    return out


def s106():
    t = F(180, 50 + 40)
    return [(f"t={t} jam", F(180, 2), 50 * t, 40 * t)]


def s114():
    # P tidak bergantung pada jarak; R tidak bergantung pada lama perjalanan. Keduanya diuji untuk banyak nilai.
    out = []
    for d, T in zip([30, 60, 100, 120, 150, 240, F(25, 2)], [F(1, 2), 1, F(3, 2), 2, 3, 5, F(7, 4)]):
        d, T = F(d), F(T)
        P = 2 * d / (d / 60 + d / 40)
        R = (60 * (T / 2) + 40 * (T / 2)) / T
        out.append((f"jarak={d}, waktu kedua={T}", P, F(50), R))
    return out


@exhaustive
def s117():
    out = []
    for a in range(1, 29):
        for b in range(a, 29):
            c = 30 - a - b
            if c >= b:
                out.append((f"{a},{b},{c}", F(c), F(b), F(10)))
    return out


def s118():
    p, d = 8, 10
    w = sp.sqrt(d**2 - p**2)
    assert w == 6
    luas = p * w
    return [("tetap", 2 * (p + w), 4 * sp.sqrt(luas), 2 * d)]


PROBLEMS = {
    81: (None, ("P = 3/5", "Q = 0,62", "R = 58%"),
         lambda: [("tetap", F(3, 5), F(62, 100), pct(58))]),
    82: (None, ("P = 2⁵", "Q = 5²", "R = 3³"),
         lambda: [("tetap", F(2**5), F(5**2), F(3**3))]),
    83: (None, ("P = rata-rata dari 12, 15, dan 18", "Q = rata-rata dari 10, 14, 18, dan 22",
                "R = median dari 19, 12, 25, 16, dan 14"),
         lambda: [("tetap", mean([12, 15, 18]), mean([10, 14, 18, 22]), median([19, 12, 25, 16, 14]))]),
    84: (None, ("P = luas persegi dengan sisi 6 cm", "Q = luas persegi panjang dengan panjang 9 cm dan lebar 4 cm",
                "R = luas segitiga dengan alas 10 cm dan tinggi 7 cm"),
         lambda: [("tetap", F(6 * 6), F(9 * 4), F(10 * 7, 2))]),
    85: ("Sebuah toko menjual sabun mandi yang sama dalam tiga kemasan.",
         ("P = harga satu sabun pada kemasan isi 3 seharga Rp12.600",
          "Q = harga satu sabun pada kemasan isi 5 seharga Rp20.500",
          "R = harga satu sabun pada kemasan isi 12 seharga Rp49.200"),
         lambda: [("tetap", F(12600, 3), F(20500, 5), F(49200, 12))]),
    86: (None, ("P = 25% dari 480", "Q = 40% dari 300", "R = 3/8 dari 320"),
         lambda: [("tetap", pct(25) * 480, pct(40) * 300, F(3, 8) * 320)]),
    87: (None, ("P = √(9 + 16)", "Q = √9 + √16", "R = √(100 − 64)"),
         lambda: [("tetap", sp.sqrt(9 + 16), sp.sqrt(9) + sp.sqrt(16), sp.sqrt(100 - 64))]),
    88: ("Diketahui data: 9, 6, 12, 6, 7.",
         ("P = rata-rata data tersebut", "Q = median data tersebut", "R = modus data tersebut"),
         lambda: [("tetap", mean([9, 6, 12, 6, 7]), median([9, 6, 12, 6, 7]), mode([9, 6, 12, 6, 7]))]),
    89: ("Tiga pedagang membeli dan menjual barang dengan harga berikut.",
         ("P = persentase untung pedagang yang membeli seharga Rp40.000 dan menjual seharga Rp50.000",
          "Q = persentase untung pedagang yang membeli seharga Rp60.000 dan menjual seharga Rp75.000",
          "R = persentase untung pedagang yang membeli seharga Rp50.000 dan menjual seharga Rp65.000"),
         lambda: [("tetap (%)", F(50000 - 40000, 40000) * 100, F(75000 - 60000, 60000) * 100,
                   F(65000 - 50000, 50000) * 100)]),
    90: (None, ("P = 10% dari 250", "Q = 20% dari 30% dari 500", "R = 30% dari 20% dari 500"),
         lambda: [("tetap", pct(10) * 250, pct(20) * (pct(30) * 500), pct(30) * (pct(20) * 500))]),
    91: ("Sebuah tangki berisi 360 liter air.",
         ("P = 2/9 bagian isi tangki", "Q = 25% isi tangki",
          "R = sisa air setelah 7/9 bagian isi tangki dipakai"),
         lambda: [("tetap", F(2, 9) * 360, pct(25) * 360, 360 - F(7, 9) * 360)]),
    92: (None, ("P = harga celana Rp160.000 setelah diskon 30%", "Q = harga jaket Rp180.000 setelah diskon 35%",
                "R = harga baju Rp150.000 setelah diskon 20%"),
         lambda: [("tetap", 160000 * (1 - pct(30)), 180000 * (1 - pct(35)), 150000 * (1 - pct(20)))]),
    93: ("2x + y = 17 dan x + 2y = 13", ("P = x", "Q = y²", "R = x + y"), s093),
    94: (None, ("P = keliling persegi dengan sisi 9 cm",
                "Q = keliling persegi panjang dengan panjang 12 cm dan lebar 5 cm",
                "R = keliling segitiga siku-siku dengan sisi siku-siku 9 cm dan 12 cm"),
         lambda: [("tetap", 4 * 9, 2 * (12 + 5), 9 + 12 + sp.sqrt(9**2 + 12**2))]),
    95: (None, ("P = √1,21", "Q = (1,1)²", "R = ∛1,331"),
         lambda: [("tetap", sp.sqrt(S(F(121, 100))), F(11, 10) ** 2, sp.root(S(F(1331, 1000)), 3))]),
    96: ("Data awal: 3, 4, 5, 6, 7. Kemudian bilangan 20 ditambahkan ke data tersebut.",
         ("P = rata-rata data baru", "Q = rata-rata data awal", "R = median data baru"),
         lambda: [("tetap", mean([3, 4, 5, 6, 7, 20]), mean([3, 4, 5, 6, 7]), median([3, 4, 5, 6, 7, 20]))]),
    97: ("Gunakan π = 22/7.",
         ("P = keliling lingkaran dengan jari-jari 14 cm", "Q = keliling persegi dengan sisi 22 cm",
          "R = keliling bangun setengah lingkaran (busur dan diameternya) dengan jari-jari 21 cm"),
         lambda: [("tetap", 2 * PI * 14, F(4 * 22), PI * 21 + 2 * 21)]),
    98: (None, ("P = kecepatan mobil yang menempuh 180 km dalam 2,5 jam",
                "Q = kecepatan kereta 25 meter per detik",
                "R = kecepatan bus yang menempuh 1,25 km setiap menit"),
         lambda: [("tetap (km/jam)", F(180) / F(5, 2), F(25) * 3600 / 1000, F(5, 4) * 60)]),
    99: ("0 < x < 1", ("P = x", "Q = x²", "R = 1/x"),
         lambda: [(f"x={x}", x, x**2, 1 / x) for x in rng(0, 1, 40)]),
    100: ("Harga awal sebuah barang Rp400.000.",
          ("P = harga barang setelah dinaikkan 50%, lalu diturunkan 30%",
           "Q = harga barang setelah diturunkan 20%, lalu dinaikkan 20%",
           "R = harga barang setelah diturunkan 4%"),
          lambda: [("tetap", 400000 * (1 + pct(50)) * (1 - pct(30)), 400000 * (1 - pct(20)) * (1 + pct(20)),
                    400000 * (1 - pct(4)))]),
    101: (None, ("P = 2¹⁵", "Q = 3¹⁰", "R = 7⁵"),
          lambda: [("tetap", F(2**15), F(3**10), F(7**5))]),
    102: ("Ketiga bangun datar berikut masing-masing memiliki keliling 24 cm.",
          ("P = luas persegi", "Q = luas persegi panjang dengan panjang 8 cm",
           "R = luas segitiga siku-siku dengan panjang sisi 6 cm, 8 cm, dan 10 cm"), s102),
    103: (None, ("P = 0,9", "Q = 7/8", "R = 2/3 + 1/4"),
          lambda: [("tetap", F(9, 10), F(7, 8), F(2, 3) + F(1, 4))]),
    104: (None, ("P = 2⁻²", "Q = 4⁻¹", "R = (−4)⁻¹"),
          lambda: [("tetap", F(2) ** -2, F(4) ** -1, F(-4) ** -1)]),
    105: ("Panjang sisi sebuah persegi diperpanjang 20%.",
          ("P = persentase pertambahan keliling persegi", "Q = persentase pertambahan luas persegi", "R = 40%"),
          s105),
    106: ("Mobil A dan mobil B berangkat pada saat yang sama dari dua kota yang berjarak 180 km dan bergerak "
          "saling mendekat. Kecepatan mobil A 50 km/jam dan kecepatan mobil B 40 km/jam.",
          ("P = setengah jarak kedua kota", "Q = jarak yang ditempuh mobil A sampai berpapasan",
           "R = jarak yang ditempuh mobil B sampai berpapasan"), s106),
    107: ("a dan b bilangan bulat positif dengan a + b = 10 dan a > b.", ("P = b", "Q = 5", "R = a"),
          exhaustive(lambda: [(f"a={a}, b={10 - a}", F(10 - a), F(5), F(a)) for a in range(1, 10) if a > 10 - a])),
    108: ("Jumlah pegawai sebuah kantor naik dari 80 orang menjadi 100 orang, lalu tahun berikutnya turun dari "
          "100 orang menjadi 80 orang.",
          ("P = persentase kenaikan jumlah pegawai", "Q = persentase penurunan jumlah pegawai", "R = 22%"),
          lambda: [("tetap (%)", F(100 - 80, 80) * 100, F(100 - 80, 100) * 100, F(22))]),
    109: (None, ("P = √48 − √12", "Q = (√3)³", "R = √3 × √12"),
          lambda: [("tetap", sp.sqrt(48) - sp.sqrt(12), sp.sqrt(3) ** 3, sp.sqrt(3) * sp.sqrt(12))]),
    110: ("x bilangan real positif.", ("P = x", "Q = x²", "R = 1"),
          lambda: [(f"x={x}", x, x**2, F(1)) for x in rng(0, 1, 15) + [F(1)] + rng(1, 10, 15)]),
    111: ("Sebuah persegi panjang memiliki keliling 28 cm. Panjang dan lebarnya bilangan bulat dalam cm.",
          ("P = luas persegi panjang tersebut", "Q = 40 cm²", "R = 48 cm²"),
          exhaustive(lambda: [(f"{p} x {14 - p}", F(p * (14 - p)), F(40), F(48)) for p in range(1, 14)])),
    112: ("a bilangan real dan a ≠ 0.", ("P = a²", "Q = −a²", "R = (−a)²"),
          lambda: [(f"a={a}", a**2, -(a**2), (-a) ** 2)
                   for a in rng(-10, 0, 20) + rng(0, 10, 20) + [F(-1), F(1)]]),
    113: ("Rata-rata nilai siswa kelas A adalah 70 dan rata-rata nilai siswa kelas B adalah 80. "
          "Banyak siswa di setiap kelas tidak diketahui.",
          ("P = rata-rata nilai gabungan siswa kedua kelas", "Q = 70", "R = 80"),
          lambda: [(f"nA={m}, nB={n}", F(70 * m + 80 * n, m + n), F(70), F(80))
                   for m in range(1, 41) for n in range(1, 41)]),
    114: ("Seorang pengendara pergi dari kota A ke kota B dengan kecepatan 60 km/jam dan pulang melalui jalan "
          "yang sama dengan kecepatan 40 km/jam.",
          ("P = kecepatan rata-rata pengendara tersebut untuk perjalanan pulang-pergi",
           "Q = 50 km/jam",
           "R = kecepatan rata-rata pengendara lain yang melaju 60 km/jam selama separuh waktu perjalanannya "
           "dan 40 km/jam selama separuh waktu sisanya"), s114),
    115: ("−1 < x < 0", ("P = x", "Q = x²", "R = x³"),
          lambda: [(f"x={x}", x, x**2, x**3) for x in rng(-1, 0, 40)]),
    116: (None, ("P = 5/7", "Q = 7/10", "R = 12/17"),
          lambda: [("tetap", F(5, 7), F(7, 10), F(12, 17))]),
    117: ("Rata-rata tiga bilangan bulat positif adalah 10.",
          ("P = bilangan terbesar di antara ketiga bilangan tersebut", "Q = median ketiga bilangan tersebut",
           "R = 10"), s117),
    118: ("Sebuah persegi panjang memiliki panjang 8 cm dan diagonal 10 cm.",
          ("P = keliling persegi panjang tersebut",
           "Q = keliling persegi yang luasnya sama dengan luas persegi panjang tersebut",
           "R = jumlah panjang kedua diagonal persegi panjang tersebut"), s118),
    119: (None, ("P = √5 + √3", "Q = √6 + √2", "R = √7 + 1"),
          lambda: [("tetap", sp.sqrt(5) + sp.sqrt(3), sp.sqrt(6) + sp.sqrt(2), sp.sqrt(7) + 1)]),
    120: ("Harga sebuah buku Rp2.000 lebih mahal daripada harga sebuah pensil.",
          ("P = harga 2 pensil", "Q = harga 1 buku", "R = Rp4.000"),
          lambda: [(f"pensil={p}", F(2 * p), F(p + 2000), F(4000)) for p in range(100, 10001, 100)]),
}


def expected_stem(ctx, lines):
    return "\n".join(([ctx] if ctx else []) + list(lines) + [ASK])


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("tiu-perbandingan-tiga-data.json")
    data = json.loads(path.read_text(encoding="utf-8"))
    fails = []
    by_id = {q["id"]: q for q in data}
    want_ids = {f"tiu-numerik-perbandingan_kuantitatif-{n:04d}" for n in PROBLEMS}
    if set(by_id) != want_ids or len(data) != len(PROBLEMS):
        fails.append(f"himpunan id tidak cocok: lebih {sorted(set(by_id) - want_ids)}, kurang {sorted(want_ids - set(by_id))}")

    tally = Counter()
    for n, (ctx, lines, sampler) in PROBLEMS.items():
        qid = f"tiu-numerik-perbandingan_kuantitatif-{n:04d}"
        q = by_id.get(qid)
        if q is None:
            continue
        if (q["subtest"], q["group"], q["tag"]) != ("TIU", "numerik", "perbandingan_kuantitatif"):
            fails.append(f"{qid}: subtest/group/tag salah")
        if q["stem"] != expected_stem(ctx, lines):
            fails.append(f"{qid}: stem berbeda dari teks yang dihitung skrip\n  file : {q['stem']!r}\n  skrip: {expected_stem(ctx, lines)!r}")

        samples = sampler()
        variable = len(samples) > 1
        if variable and len(samples) < MIN_VAR_SAMPLES and not getattr(sampler, "exhaustive", False):
            fails.append(f"{qid}: contoh nilai terlalu sedikit ({len(samples)})")
        sigs = [sig(P, Q, R) for _, P, Q, R in samples]
        constant = len(set(sigs)) == 1

        # parse opsi dan nilai kebenarannya, tanpa melihat skor
        truth, parsed = {}, {}
        for o in q["options"]:
            try:
                rel = parse_option(o["text"])
            except ValueError as e:
                fails.append(f"{qid}: {e}")
                continue
            parsed[o["key"]] = rel
            truth[o["key"]] = (not constant) if rel == "TDD" else all(s == rel for s in sigs)
        rels = list(parsed.values())
        if len(set(rels)) != len(rels):
            fails.append(f"{qid}: ada dua opsi dengan relasi yang sama")

        correct = [k for k, t in truth.items() if t]
        key = next(o["key"] for o in q["options"] if o["score"] == 5)
        if len(correct) != 1:
            fails.append(f"{qid}: opsi benar = {correct}, harus tepat satu")
        elif correct[0] != key:
            fails.append(f"{qid}: kunci file {key}, hitungan {correct[0]}")
        status = "OK " if correct == [key] else "SALAH"

        if constant:
            lab, P, Q, R = samples[0]
            how = f"{sig_text(sigs[0])} untuk {'semua ' + str(len(samples)) + ' nilai' if variable else 'nilai tetap'}"
            vals = f"(mis. {lab}: P={P}, Q={Q}, R={R})"
            tally["tentu"] += 1
        else:
            first = {}
            for smp, s in zip(samples, sigs):
                first.setdefault(s, smp)
            how = f"urutan berubah, {len(first)} pola: " + " | ".join(
                f"{v[0]} -> {sig_text(s)}" for s, v in list(first.items())[:3])
            vals = ""
            tally["tak tentu"] += 1
        tally[key] += 1
        print(f"{status} {n:04d} kunci {key} = {q['options'][ord(key) - 65]['text']!r}: {how} {vals}".rstrip())

    print(f"\nRingkas: {len(PROBLEMS)} soal, {tally['tentu']} urutan tetap, {tally['tak tentu']} tidak dapat ditentukan; "
          f"kunci A-E = {[tally[k] for k in 'ABCDE']}")
    if fails:
        print("\n".join(fails))
        print(f"\nGAGAL: {len(fails)} masalah")
        sys.exit(1)
    print("SEMUA KUNCI BENAR")


if __name__ == "__main__":
    main()
