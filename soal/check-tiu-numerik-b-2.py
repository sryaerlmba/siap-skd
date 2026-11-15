"""Cek kunci tiu-numerik-b-2.json dengan menghitung ulang.

- Perbandingan kuantitatif: P dan Q dihitung (eksak) untuk satu nilai atau
  sekumpulan contoh yang memenuhi informasi soal. Kunci yang diharapkan:
  A/B/C jika urutan P vs Q selalu sama (dan relasi opsi E tidak selalu
  berlaku); E jika urutan berubah tetapi relasi opsi E selalu berlaku; D jika
  urutan berubah dan relasi E tidak selalu berlaku.
- Soal cerita: jawaban dihitung ulang dan setiap pengecoh dihitung dari
  rumus kesalahannya; himpunan teks opsi harus sama persis dan tepat satu
  opsi (yang berskor 5) sama dengan jawaban.

Pemakaian: python check-tiu-numerik-b-2.py [tiu-numerik-b-2.json]
"""
import itertools
import json
import sys
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction as F
from math import comb
from pathlib import Path

import sympy as sp

sys.stdout.reconfigure(encoding="utf-8")
PATH = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("tiu-numerik-b-2.json")
DATA = json.loads(PATH.read_text(encoding="utf-8"))
BY_ID = {q["id"]: q for q in DATA}
FAILS = []


def key_of(q):
    return next(o["key"] for o in q["options"] if o["score"] == 5)


def text(q, k):
    return next(o["text"] for o in q["options"] if o["key"] == k)


# ---------- format angka gaya Indonesia ----------
def num(x, nd=None):
    x = F(x)
    if nd is None:
        if x.denominator == 1:
            nd = 0
        else:
            for k in range(1, 7):
                if (x * 10**k).denominator == 1:
                    nd = k
                    break
            else:
                raise ValueError(f"perlu pembulatan: {x}")
    d = (Decimal(x.numerator) / Decimal(x.denominator)).quantize(Decimal(1).scaleb(-nd), rounding=ROUND_HALF_UP)
    return f"{d:,.{nd}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def rp(x):
    assert F(x).denominator == 1, x
    return "Rp" + num(x)


def hhmm(minutes):
    m = F(minutes)
    assert m.denominator == 1, m
    h, mm = divmod(int(m), 60)
    return f"{h:02d}.{mm:02d}"


def jam(hours):
    m = F(hours) * 60
    assert m.denominator == 1, m
    h, mm = divmod(int(m), 60)
    if mm == 0:
        return f"{h} jam"
    return f"{h} jam {mm} menit" if h else f"{mm} menit"


def fr(x):
    x = F(x)
    return f"{x.numerator}/{x.denominator}"


def pct(x, nd=None):
    return f"{num(F(x) * 100, nd)}%"


# ---------- perbandingan kuantitatif ----------
def eq(a, b):
    if isinstance(a, (int, F)) and isinstance(b, (int, F)):
        return a == b
    return sp.simplify(sp.expand(sp.sympify(a) - sp.sympify(b))) == 0


def sgn(a, b):
    if isinstance(a, (int, F)) and isinstance(b, (int, F)):
        return (a > b) - (a < b)
    if eq(a, b):
        return 0
    return 1 if (sp.sympify(a) - sp.sympify(b)).evalf(60) > 0 else -1


def S(x):
    """Fraction -> sympy Rational (untuk akar/pangkat pecahan)."""
    x = F(x)
    return sp.Rational(x.numerator, x.denominator)


def rng(*vals):
    return [F(v) for v in vals]


R = F


def solve_lin2():
    a, b = sp.symbols("a b")
    s = sp.solve([2 * a + b - 11, a - b - 1], [a, b])
    return F(int(s[a])), F(int(s[b]))


def isosceles_perimeters(s1, s2):
    out = set()
    for kaki, alas in [(s1, s2), (s2, s1)]:
        if 2 * kaki > alas:
            out.add(2 * kaki + alas)
    return sorted(out)


def clock_angle(h, m):
    a = abs(F(30 * h) + F(m, 2) - 6 * m)
    return min(a, 360 - a)


def triangles(perimeter):
    return [(a, b, perimeter - a - b) for a in range(1, perimeter) for b in range(a, perimeter)
            if b <= perimeter - a - b and a + b > perimeter - a - b]


PK = {
    41: ("P = 2Q", lambda P, Q: eq(P, 2 * Q), lambda: [("tetap", R(35, 100) * 240, R(240, 100) * 35)]),
    42: ("P − Q = 0,01", lambda P, Q: eq(P - Q, R(1, 100)), lambda: [("tetap", R(5, 6) - R(1, 4), R(58, 100))]),
    43: ("Q − P = 0,1", lambda P, Q: eq(Q - P, R(1, 10)), lambda: [("tetap", R(3, 4) * R(2, 3), R(55, 100))]),
    44: ("P − Q = 0,3", lambda P, Q: eq(P - Q, R(3, 10)), lambda: [("tetap", sp.sqrt(S(R(49, 100))), R(7, 10) ** 2)]),
    45: ("Q − P = 7", lambda P, Q: eq(Q - P, 7), lambda: [("tetap", 4**3, 3**4)]),
    46: ("P = 2Q", lambda P, Q: eq(P, 2 * Q),
         lambda: [(f"y={y}, x={3 * y}", 3 * y - y, y) for y in rng(-3, R(-1, 2), 0, 1, R(5, 2))]),
    47: ("P = Q + 2", lambda P, Q: eq(P, Q + 2),
         lambda: [(f"a={a}, b={24 // a}", F(a), F(24 // a)) for a in range(1, 25) if 24 % a == 0 and a != 24 // a]),
    48: ("P = Q + 2", lambda P, Q: eq(P, Q + 2), lambda: [("tetap", sp.sqrt(2) ** 6, sp.root(512, 3))]),
    49: ("P − Q = 40", lambda P, Q: eq(P - Q, 40), lambda: [("tetap", 2000 * R(11, 10) ** 2, 2000 * R(12, 10))]),
    50: ("P = 2Q", lambda P, Q: eq(P, 2 * Q),
         lambda: [(f"x={x}", x**2 + 1, 2 * x) for x in rng(-2, -1, 0, R(1, 2), 1, 3, 10)]),
    51: ("Q = 6P", lambda P, Q: eq(Q, 6 * P), lambda: [("tetap", R(25, 100) * R(4, 10), R(25, 100) / R(4, 10))]),
    52: ("P = Q + 7", lambda P, Q: eq(P, Q + 7),
         lambda: [(f"a={a}, b={b}", a**2, b**2 + 7) for a, b in [solve_lin2()]]),
    53: ("P = Q³", lambda P, Q: eq(P, Q**3),
         lambda: [(f"t={t}", t**3, t) for t in rng(-2, -1, R(-1, 2), 0, R(1, 2), 1, 2)]),
    54: ("P = Q + 1", lambda P, Q: eq(P, Q + 1),
         lambda: [(f"x={x}", x / 3, sp.sqrt(S(x))) for x in [F(next(x for x in range(-50, 50) if 3 * x - 7 == 2 * x + 5))]]),
    55: ("P = 2Q", lambda P, Q: eq(P, 2 * Q),
         lambda: [(f"y={y}", y**3, y**2) for y in rng(-5, -2, -1, R(-1, 2), R(-1, 10))]),
    56: ("4P = 3Q", lambda P, Q: eq(4 * P, 3 * Q),
         lambda: [(f"tA={a}, tB={b}", 60 * a, 80 * b) for a, b in [(1, 1), (2, 1), (R(4, 3), 1), (R(1, 2), 2)]]),
    57: ("2P = 5Q", lambda P, Q: eq(2 * P, 5 * Q),
         lambda: [(f"b={b}, a={R(2, 5) * b}", 5 * (R(2, 5) * b), 2 * b) for b in rng(-10, R(-1, 2), R(1, 2), 5, 20)]),
    58: ("P = 3Q", lambda P, Q: eq(P, 3 * Q),
         lambda: [(f"p={p}", p / 4, p / 12) for p in rng(-24, -1, 0, R(3, 2), 12)]),
    59: ("P = Q + 6 cm³", lambda P, Q: eq(P, Q + 6), lambda: [("tetap", 6**3, 4 * 5 * 10)]),
    60: ("P = Q + 3", lambda P, Q: eq(P, Q + 3),
         lambda: [(f"x={x}", F(x), F(1)) for x in range(-20, 21) if abs(x - 1) == 3]),
    61: ("Q = 2P", lambda P, Q: eq(Q, 2 * P), lambda: [("tetap", R(1, 3**2), R(1, 2**3))]),
    62: ("P + Q = 180°", lambda P, Q: eq(P + Q, 180), lambda: [("tetap", F(180 - 100), F(80))]),
    63: ("P² = Q²", lambda P, Q: eq(P**2, Q**2),
         lambda: [(f"m={m}", abs(m), m) for m in rng(-3, R(-1, 2), 0, 2, R(7, 3))]),
    64: ("P = Q + 2", lambda P, Q: eq(P, Q + 2),
         lambda: [(f"keliling={k}", F(k), F(21)) for k in isosceles_perimeters(4, 9)]),
    65: ("P + Q = Rp8.000", lambda P, Q: eq(P + Q, 8000),
         lambda: [(f"pensil={p}, buku={(19000 - 3 * p) // 2}", F(p), F((19000 - 3 * p) // 2))
                  for p in range(500, 6500, 100) if (19000 - 3 * p) % 2 == 0 and (19000 - 3 * p) > 0]),
    66: ("Q = P + 30°", lambda P, Q: eq(Q, P + 30), lambda: [("tetap", clock_angle(3, 0), clock_angle(2, 30))]),
    67: ("P = 4Q", lambda P, Q: eq(P, 4 * Q),
         lambda: [(f"k={k}", 4 * k + 8, k + 2) for k in rng(-5, -2, R(-7, 3), 0, 3)]),
    68: ("P = Q + 30 menit", lambda P, Q: eq(P, Q + R(1, 2)), lambda: [("tetap (jam)", R(150, 60), R(100, 40))]),
    69: ("P = Q − 1", lambda P, Q: eq(P, Q - 1),
         lambda: [(f"x={x}", (x + 1) * (x - 1), x**2 - 2) for x in rng(-3, -1, 0, R(1, 2), 2, 10)]),
    70: ("P = 1,2Q", lambda P, Q: eq(P, R(6, 5) * Q),
         lambda: [(f"nA={a}, nB={b}", R(60, 100) * a, R(50, 100) * b) for a, b in [(30, 30), (20, 40), (25, 30), (40, 20)]]),
    71: ("Q − P = 1", lambda P, Q: eq(Q - P, 1), lambda: [("tetap", R(5 * 12 + 18, 6), R(27, 2))]),
    72: ("P = Q²", lambda P, Q: eq(P, Q**2),
         lambda: [(f"b={b}", sp.Integer(4) ** S(b), sp.Integer(2) ** S(b)) for b in rng(-2, -1, 0, R(1, 2), 1, 3)]),
    73: ("P = Q + 180°", lambda P, Q: eq(P, Q + 180), lambda: [("tetap", F((8 - 2) * 180), F(6 * 180))]),
    74: ("Q − P = Rp20.000", lambda P, Q: eq(Q - P, 20000),
         lambda: [("tetap", 1000000 * R(5, 100) * 4, 1000000 * R(8, 100) * 3)]),
    75: ("P = Q + 1 cm", lambda P, Q: eq(P, Q + 1),
         lambda: [(f"sisi={t}", F(max(t)), F(12)) for t in triangles(30)]),
    76: ("P = Q + 2%", lambda P, Q: eq(P, Q + 2), lambda: [("tetap (%)", R((18000 - 16000) * 100, 16000), R(25, 2))]),
    77: ("P = −Q", lambda P, Q: eq(P, -Q),
         lambda: [(f"x={x}", x, -x) for x in rng(-3, R(-1, 4), 0, 2, 7)]),
    78: ("P = Q + 1", lambda P, Q: eq(P, Q + 1),
         lambda: [(f"a={a}, b={b}", R(a, b), F(a - b)) for a in range(2, 13) for b in range(1, a)]),
    79: ("P = (a + 3)Q", None, None),  # relasi E bergantung pada a, lihat pk79()
    80: ("P = Q + 0,1", lambda P, Q: eq(P, Q + R(1, 10)), lambda: [("tetap", 1 / (sp.sqrt(2) - 1), R(24, 10))]),
}


def pk79():
    out = []
    for a in rng(-5, -3, -1, 0, R(1, 2), 3, 4, 10):
        P, Q = a**2 - 9, a - 3
        out.append((f"a={a}", P, Q, eq(P, (a + 3) * Q)))
    return out


ORDER_KEY = {1: "A", -1: "B", 0: "C"}
ORDER_TXT = {1: "P > Q", -1: "P < Q", 0: "P = Q"}
STD = ["P > Q", "P < Q", "P = Q", "hubungan P dan Q tidak dapat ditentukan"]


def check_pk():
    print("=== PERBANDINGAN KUANTITATIF ===")
    for n, (e_text, e_rel, sampler) in PK.items():
        qid = f"tiu-numerik-perbandingan_kuantitatif-{n:04d}"
        q = BY_ID[qid]
        if n == 79:
            res = [(lab, P, Q, sgn(P, Q), ok) for lab, P, Q, ok in pk79()]
        else:
            samples = sampler()
            assert samples, qid
            res = [(lab, P, Q, sgn(P, Q), bool(e_rel(P, Q))) for lab, P, Q in samples]
        orders = {r[3] for r in res}
        e_all = all(r[4] for r in res)
        if len(orders) == 1:
            o = next(iter(orders))
            expect = ORDER_KEY[o]
            if e_all:
                FAILS.append(f"{qid}: relasi E '{e_text}' juga selalu benar, soal ambigu")
            lab, P, Q = res[0][:3]
            detail = f"{ORDER_TXT[o]} untuk semua {len(res)} contoh (mis. {lab}: P={P}, Q={Q}); E {'BENAR' if e_all else 'salah'}"
        else:
            expect = "E" if e_all else "D"
            by_o = {}
            for r in res:
                by_o.setdefault(r[3], r)
            pick = [1, -1] if {1, -1} <= orders else sorted(orders)[:2]
            ex = [by_o[o] for o in pick]
            detail = " | ".join(f"{r[0]}: P={r[1]}, Q={r[2]} -> {ORDER_TXT[r[3]]}" for r in ex)
            detail += f" | relasi E {'selalu benar' if e_all else 'tidak selalu benar'}"
        texts = [o["text"] for o in q["options"]]
        if texts[:4] != STD:
            FAILS.append(f"{qid}: opsi A-D bukan format baku")
        if texts[4] != e_text:
            FAILS.append(f"{qid}: teks opsi E '{texts[4]}' != '{e_text}' di skrip")
        got = key_of(q)
        status = "OK " if got == expect else "SALAH"
        if got != expect:
            FAILS.append(f"{qid}: kunci file {got}, hitungan {expect}")
        print(f"{status} PK-{n:02d} kunci {got} (hitung {expect}): {detail}")


# ---------- soal cerita: (jawaban, {pengecoh: penyebab}) ----------
def kmj(x):
    return f"{num(x)} km/jam"


def sc51():
    d, t = 54, F(3, 2)
    return kmj(d / t), {kmj(d): "menit diabaikan", kmj(d * t): "dikali 1,5", kmj(F(d, 90)): "km per menit",
                        kmj(F(d, 2)): "dibagi 2"}


def sc52():
    L, v1, v2 = 300, 5, 3
    t = F(L, v1 - v2)
    return f"{num(t)} detik", {f"{num(F(L, v1 + v2))} detik": "jumlah kecepatan (arah berlawanan)",
                               f"{num(F(L, v1))} detik": "pelari cepat sendirian",
                               f"{num(F(L, F(v1 + v2, 2)))} detik": "rata-rata kecepatan",
                               f"{num(F(L, v2))} detik": "pelari lambat sendirian"}


def sc53():
    v1, v2, s1, s2 = 20, 30, 6 * 60 + 15, 6 * 60 + 45
    head = v1 * F(s2 - s1, 60)
    t = head / (v2 - v1)
    return hhmm(s2 + t * 60), {hhmm(s2 + head / (v1 + v2) * 60): "jumlah kecepatan",
                               hhmm(s2 + head / v2 * 60): "perahu dianggap diam",
                               hhmm(s1 + t * 60): "dihitung dari 06.15",
                               hhmm(s2 + v1 / (v2 - v1) * 60): "jarak awal 20 km (lupa x 0,5)"}


def sc54():
    d, va, vb = 90, 45, 90
    v = F(2 * d, F(d, va) + F(d, vb))
    return kmj(v), {kmj(va): "kecepatan pergi", kmj(F(va + vb, 2)): "rata-rata biasa", kmj(vb): "kecepatan kedua",
                    kmj(va + vb): "dijumlahkan"}


def sc55():
    v = F(150, 6)  # m/detik
    return kmj(v * F(3600, 1000)), {kmj(v * F(60, 1000)): "konversi per menit", kmj(v * F(3600, 10000)): "kurang satu nol",
                                    kmj(v * F(6, 10)): "dikali 0,6", kmj(v): "tanpa konversi"}


def sc56():
    start, t = 6 * 60 + 40, F(18, 12)
    return hhmm(start + t * 60), {hhmm(start + 60): "hanya 1 jam", hhmm(start + 75): "1,5 jam dibaca 1 jam 15 menit",
                                  hhmm(start + 110): "1,5 jam dibaca 1 jam 50 menit", hhmm(start + 120): "dibulatkan 2 jam"}


def sc57():
    a, b = 30, 60
    return f"{num(1 / (F(1, a) + F(1, b)))} menit", {f"{b - a} menit": "selisih / waktu mesin A",
                                                     f"{num(F(a + b, 2))} menit": "rata-rata",
                                                     f"{b} menit": "waktu mesin B", f"{a + b} menit": "dijumlahkan"}


def sc58():
    a, ab = 8, 6
    return f"{num(1 / (F(1, ab) - F(1, a)))} hari", {f"{a - ab} hari": "8 − 6", f"{num(F(a + ab, 2))} hari": "rata-rata",
                                                     f"{a + ab} hari": "dijumlahkan", f"{a * ab} hari": "dikali"}


def sc59():
    a, b, d = 12, 18, 3
    done = d * (F(1, a) + F(1, b))
    sisa = (1 - done) * b
    bersama = 1 / (F(1, a) + F(1, b))
    return f"{num(d + sisa)} hari", {f"{num(bersama)} hari": "bersama sampai selesai", f"{num(bersama + d)} hari": "7,2 + 3",
                                     f"{num(sisa)} hari": "hanya sisa", f"{d + b} hari": "3 + 18"}


def sc60():
    V, isi, pakai = 1800, 45, 15
    return f"{num(F(V, isi - pakai))} menit", {f"{num(F(V, isi + pakai))} menit": "dijumlahkan",
                                               f"{num(F(V, isi))} menit": "pemakaian diabaikan",
                                               f"{num(F(V, pakai))} menit": "dibagi pemakaian",
                                               f"{num(F(V, isi) + F(V, pakai))} menit": "waktu dijumlahkan"}


def sc61():
    a, b, c = 10, 15, 30
    return jam(1 / (F(1, a) + F(1, b) + F(1, c))), {jam(1 / (F(1, a) + F(1, b))): "C diabaikan",
                                                    jam(1 / (F(1, a) + F(1, c))): "B diabaikan",
                                                    jam(a): "pekerja tercepat", jam(a + b + c): "dijumlahkan"}


def sc62():
    V, k1, k2 = 20, F(10, 100), F(25, 100)
    garam = V * k1
    akhir = garam / k2
    return f"{num(akhir)} liter", {f"{num(V - akhir)} liter": "air yang diuapkan", f"{num(V * (1 - k2))} liter": "dikurangi 25%",
                                   f"{num(V - garam)} liter": "20 − garam", f"{num(V * k2 / k1)} liter": "dibalik"}


def sc63():
    m1, h1, h2, ht = 6, 25000, 40000, 30000
    x = next(F(i, 2) for i in range(1, 200) if m1 * h1 + F(i, 2) * h2 == (m1 + F(i, 2)) * ht)
    return f"{num(x)} kg", {f"{num(m1 * F(ht, h2))} kg": "6 x 30/40", f"{m1} kg": "disamakan",
                            f"{num(m1 + x)} kg": "berat campuran", f"{num(m1 * F(h2 - ht, ht - h1))} kg": "dibalik"}


def sc64():
    a, b, t = F(3, 4), F(1, 2), F(2, 3)
    r = (t - b) / (a - t)
    return f"{r.numerator} : {r.denominator}", {"1 : 2": "dibalik", "1 : 1": "angka perbandingan dipakai langsung",
                                                 f"{(a / b).numerator} : {(a / b).denominator}": "rasio kadar susu A dan B",
                                                 "3 : 1": "perbandingan campuran A"}


def sc65():
    V = 2500
    return f"{num(F(V, 5))} mL", {f"{num(F(V, 4))} mL": "dibagi 4", f"{num(F(V, 2))} mL": "dibagi 2",
                                  f"{num(F(V * 4, 5))} mL": "banyak air", f"{num(V)} mL": "volume total"}


def sc66():
    m, k, tambah = 20, F(75, 100), 5
    return pct((m * k + tambah) / (m + tambah)), {pct(m * k / (m + tambah)): "emas tambahan tidak dihitung", pct(k): "dianggap tetap",
                                                  pct((k + 1) / 2, 1): "rata-rata kadar", pct((m * k + tambah) / m): "dibagi 20"}


def sc67():
    beli, jual = 90000, 12 * 9000
    u = jual - beli
    return pct(F(u, beli)), {f"{num(F(9000 - beli // 12, 1000))}%": "untung per buah ditulis persen",
                             pct(F(9000, beli)): "9.000 / 90.000", pct(F(u, jual), 1): "dibagi harga jual",
                             f"{num(F(u, 1000))}%": "18.000 ditulis persen"}


def sc68():
    J = 276000
    return rp(J / F(115, 100)), {rp(J - J / F(115, 100)): "besar untung", rp(J * F(85, 100)): "dikurangi 15% harga jual",
                                 rp(J - 15000): "15% dibaca Rp15.000", rp(J * F(115, 100)): "dikali 1,15"}


def sc69():
    L = 500000
    return rp(L * F(70, 100) * F(110, 100)), {rp(L * F(60, 100)): "pajak dianggap diskon", rp(L * F(70, 100) * F(90, 100)): "pajak dikurangkan",
                                              rp(L * F(70, 100)): "tanpa pajak", rp(L * F(80, 100)): "diskon bersih 20%"}


def sc70():
    f = F(140, 100) * F(75, 100) - 1
    lab = lambda x: f"untung {num(x * 100)}%" if x > 0 else f"rugi {num(-x * 100)}%"
    return lab(f), {lab(-f): "tanda tertukar", lab(F(40 - 25, 100)): "40% − 25%", lab(F(40, 100) * F(75, 100)): "40% x 0,75",
                    lab(F(40 + 25, 100)): "dijumlahkan"}


def sc71():
    h, n = 12000, 20
    bayar = next(p for p in range(n + 1) if p + p // 5 >= n)
    return rp(bayar * h), {rp((n - n % 6) * F(5, 6) * h): "sisa 2 botol tidak dibayar", rp((n - n // 5) * h): "gratis 20/5 = 4",
                           rp(n * h * F(5, 6)): "diskon 1/6", rp(n * h): "tanpa promo"}


def sc72():
    J, d = 150000, F(25, 100)
    return rp(J / (1 - d)), {rp(J * d): "besar diskon dari 150.000", rp(J * (1 - d)): "dikurangi lagi 25%",
                             rp(J + 25000): "25% dibaca Rp25.000", rp(J * (1 + d)): "dikali 1,25"}


def sc73():
    J = 68000
    beli = J / F(85, 100)
    return rp(beli * F(110, 100)), {rp(J * F(110, 100)): "10% dari harga jual lama", rp(J * F(115, 100)): "68.000 x 1,15",
                                    rp(beli): "harga beli", rp(J * F(125, 100)): "15% + 10%"}


def sc74():
    a = next(a for a in range(1, 100) if 4 * a + 14 == 2 * (a + 14))
    ibu = 4 * a
    return f"{ibu} tahun", {f"{ibu + a} tahun": "jumlah sekarang", f"{ibu + 14} tahun": "ibu 14 tahun lagi",
                            f"{4 * 14} tahun": "anak dianggap 14", f"{ibu + a + 28} tahun": "jumlah 14 tahun lagi"}


def sc75():
    t = F(42, 3)
    return f"{num(t - 3)} tahun", {f"{num(F(42 - 3, 3))} tahun": "(42 − 3) / 3", f"{num(t)} tahun": "anak tengah",
                                   f"{num(t + 3)} tahun": "sulung", f"{num(F(42, 2))} tahun": "42 / 2"}


def sc76():
    k = next(k for k in range(1, 50) if F(4 * k - 6, 5 * k - 6) == F(3, 4))
    A, B = 4 * k, 5 * k
    return f"{B} tahun", {f"{A - 6} tahun": "A 6 tahun lalu", f"{A} tahun": "usia A", f"{B + 6} tahun": "B 6 tahun lagi",
                          f"{A + B} tahun": "jumlah"}


def sc77():
    sol = [(ay, s) for ay in range(1, 120) for s in range(0, 120) if ay + s == 70 + 3 * 5 and ay == s + 25]
    assert len(sol) == 1
    ay, s = sol[0]
    return f"{ay} tahun", {f"{s} tahun": "jumlah usia anak", f"{num(F(70, 2))} tahun": "70 / 2",
                           f"{num(F(70 + 25, 2))} tahun": "lupa + 15", f"{ay - 5} tahun": "ayah 5 tahun lalu"}


def sc78():
    adik = 7  # 2x − x = 7
    kakak = 2 * adik
    return f"{adik + kakak + 10} tahun", {f"{kakak + 5} tahun": "kakak 5 tahun lagi", f"{adik + kakak} tahun": "sekarang",
                                          f"{adik + kakak + 5} tahun": "+5 sekali", f"{(adik + 5) + 2 * (adik + 5)} tahun": "perbandingan tetap"}


def sc79():
    return f"{num(F(240, 3) * 8)} gram", {f"{num(F(240 * 3, 8))} gram": "dibalik", f"{240 * 3} gram": "dikali 3",
                                          f"{num(240 + F(240, 3) * 8)} gram": "dijumlah", f"{num(240 * 8)} gram": "dikali 8"}


def sc80():
    rate = F(360, 4 * 6)
    return f"{num(F(600, 5 * rate))} hari", {f"{num(6 * F(4, 5))} hari": "hanya mesin", f"{num(6 * F(5, 4))} hari": "mesin dibalik saja",
                                             f"{num(6 * F(600, 360))} hari": "hanya seragam",
                                             f"{num(6 * F(600, 360) * F(5, 4))} hari": "mesin dibalik"}


def sc81():
    t = F(60 * 5, 75)
    return jam(t), {jam(5 * F(75, 100)): "dikurangi 25%", jam(5 - F(15, 60)): "15 km/jam dianggap 15 menit",
                    jam(5): "dianggap tetap", jam(F(5 * 75, 60)): "senilai"}


def sc82():
    return f"{num(F(40 * 30, 16))} kali", {f"{num(F(16 * 30, 40))} kali": "dibalik", f"{30 + 40 - 16} kali": "30 + selisih gigi",
                                           f"{40 + 16} kali": "jumlah gigi", f"{30 + 40} kali": "30 + 40"}


def sc83():
    per = F(455000, F(7, 2))
    return rp(per * 2), {rp(F(455000, 2)): "separuh", rp(per * 3): "3 kg", rp(455000 * F(7, 2) / 2): "dikali 3,5/2",
                         rp(455000 * 2): "dikali 2"}


def sc84():
    return f"{num(F(8 * 15, 6))} hari", {f"{num(F(6 * 15, 8))} hari": "senilai", "15 hari": "tetap", f"{15 + 2} hari": "+2",
                                         f"{15 * 8} hari": "total jam dibaca hari"}


def sc85():
    A, B, C = 2 * 4, 3 * 4, 3 * 5  # 8 : 12 : 15
    u = F(1750000, A + B + C)
    return rp(C * u), {rp(A * u): "bagian A", rp(B * u): "bagian B", rp(F(1750000 * 5, 2 + 3 + 5)): "2 : 3 : 5 langsung",
                       rp((A + B) * u): "A + B"}


def sc86():
    n, a, b, none = 40, 25, 22, 5
    return f"{a + b - (n - none)} orang", {f"{a - b} orang": "25 − 22", f"{none} orang": "tidak keduanya",
                                           f"{a + b - n} orang": "lupa yang tidak suka", f"{b - (a + b - (n - none))} orang": "hanya kopi"}


def sc87():
    n, a, b, ab = 200, 120, 60, 30
    return pct(F(n - (a + b - ab), n)), {pct(F(n - (a + b), n)): "irisan lupa", pct(F(n - (a + b - 2 * ab), n)): "irisan dua kali",
                                         f"{n - (a + b - ab)}%": "banyak orang ditulis persen", pct(F(a + b - ab, n)): "minimal satu"}


def sc88():
    n = {"B": 30, "V": 25, "F": 20}
    two = {"BV": 10, "BF": 8, "VF": 6}
    tri = 3
    # hitung per daerah Venn
    only2 = {k: v - tri for k, v in two.items()}
    only1 = {s: n[s] - sum(v for k, v in only2.items() if s in k) - tri for s in n}
    tepat1, tepat2 = sum(only1.values()), sum(only2.values())
    S1, S2 = sum(n.values()), sum(two.values())
    return f"{tepat1} siswa", {f"{tepat2} siswa": "tepat dua", f"{S1 - 2 * S2} siswa": "S1 − 2S2",
                               f"{S1 - S2} siswa": "S1 − S2", f"{tepat1 + tepat2 + tri} siswa": "minimal satu"}


def sc89():
    n, both, none = 36, 6, 3
    x = next(x for x in range(1, 40) if 2 * x + x - both == n - none)
    x2 = F(n - none, 3)
    return f"{2 * x - both} siswa", {f"{x - both} siswa": "hanya bahasa", f"{x} siswa": "suka bahasa",
                                     f"{num(2 * x2 - both)} siswa": "lupa irisan", f"{2 * x} siswa": "suka matematika"}


def sc90():
    m, b, h = 4, 5, 3
    t = m + b + h
    return fr(F(t - b, t)), {fr(F(h, t)): "hijau", fr(F(m, t)): "merah", fr(F(b, t)): "biru", fr(F(m + b, t)): "merah + biru"}


def sc91():
    S = list(itertools.product("AG", "AG", range(1, 7)))
    p = lambda primes: F(sum(c1 == c2 == "A" and d in primes for c1, c2, d in S), len(S))
    return fr(p({2, 3, 5})), {fr(p({2, 3})): "5 terlewat", fr(p({1, 2, 3, 5})): "1 dianggap prima", fr(F(1, 4)): "koin saja",
                              fr(F(1, 4) + F(1, 2)): "dijumlahkan"}


def sc92():
    p = F(8, 10)
    return num(1 - (1 - p) ** 2), {num((1 - p) * p): "satu urutan", num(2 * p * (1 - p)): "tepat satu", num(p * p): "keduanya",
                                   num(p): "satu tembakan"}


def sc93():
    pria, wanita = 3, 2
    n = pria + wanita
    S = list(itertools.permutations(range(n), 2))
    ans = F(sum(a < pria and b >= pria for a, b in S), len(S))
    return fr(ans), {fr(F(1, comb(n, 2))): "1 / C(5,2)", fr(F(pria, n) * F(wanita, n)): "dengan pengembalian",
                     fr(F(wanita, n)): "hanya syarat sekretaris", fr(F(pria * wanita, comb(n, 2))): "urutan diabaikan"}


def sc94():
    N = 180
    return f"{num(N * F(2, 6))} kali", {f"{num(N * F(1, 6))} kali": "satu mata", f"{num(N * F(1, 2))} kali": "peluang 1/2",
                                   f"{num(N * F(4, 6))} kali": "bukan kelipatan 3", f"{N * 2} kali": "180 x 2"}


def sc95():
    M, r = 4000000, F(9, 100)
    return rp(M * r * F(8, 12)), {rp(M * r / 12): "per bulan", rp(M * r): "setahun", rp(M * r * 8): "8 tahun",
                                  rp(M + M * r * F(8, 12)): "tabungan akhir"}


def sc96():
    M, r, n = 5000000, F(15, 1000), 8
    return rp(M * (1 + r * n)), {rp(M * r * n): "hanya bunga", rp(M * (1 + r * n) / n): "angsuran per bulan",
                                 rp(M * (1 + r)): "bunga sebulan", rp(M * F(108, 100)): "bunga dianggap 8%"}


def sc97():
    A, r, t = 4480000, F(8, 100), F(3, 2)
    return rp(A / (1 + r * t)), {rp(A * (1 - r * t)): "dikurangi 12% dari jumlah akhir", rp(A * (1 - r)): "dikurangi 8%",
                                 rp(A): "jumlah akhir", rp(A * (1 + r * t)): "dikali 1,12"}


def sc98():
    M, A2, target = 3000000, 3360000, 3900000
    per = F(A2 - M, 2)
    t = (target - M) / per
    return f"{num(t)} tahun", {f"{num(F(target - A2, A2 - M))} tahun": "selisih / bunga 2 tahun",
                               f"{num(F(target - M, A2 - M))} tahun": "bunga 2 tahun dianggap setahun",
                               f"{num(t - 2)} tahun": "sisa waktu", f"{num(t + 2)} tahun": "5 + 2"}


def sc99():
    nA, a, b, g = 30, 72, 80, 75
    nB = F(nA * (g - a), b - g)
    return f"{num(nB)} siswa", {f"{num(F(nA, g - a))} siswa": "30 / 3", f"{nA} siswa": "disamakan",
                                f"{num(nA + nB)} siswa": "total", f"{num(F(nA * (b - g), g - a))} siswa": "dibalik"}


def sc100():
    n, a, m, b = 8, 4500000, 2, 4400000
    baru = F((n + m) * b - n * a, m)
    return rp(baru), {rp(b - 100000): "4,4 − 0,1", rp(b): "disamakan", rp(F(a + b, 2)): "rata-rata dua angka",
                      rp(baru * m): "jumlah gaji dua orang"}


def check_cerita():
    print("\n=== SOAL CERITA ===")
    for n in range(51, 101):
        qid = f"tiu-numerik-soal_cerita-{n:04d}"
        q = BY_ID[qid]
        ans, dis = globals()[f"sc{n:02d}"]()
        k = key_of(q)
        texts = [o["text"] for o in q["options"]]
        ok = True
        if text(q, k) != ans:
            FAILS.append(f"{qid}: kunci {k} = '{text(q, k)}', hitungan '{ans}'")
            ok = False
        if ans in dis or len(dis) != 4:
            FAILS.append(f"{qid}: pengecoh bentrok dengan jawaban atau kurang dari 4 ({ans})")
            ok = False
        if texts.count(ans) != 1:
            FAILS.append(f"{qid}: jawaban muncul {texts.count(ans)} kali di opsi")
            ok = False
        if set(texts) != {ans} | set(dis):
            FAILS.append(f"{qid}: opsi {sorted(texts)} != hitungan {sorted({ans} | set(dis))}")
            ok = False
        print(f"{'OK ' if ok else 'SALAH'} SC-{n} kunci {k} = {ans} | pengecoh: " + "; ".join(f"{t} ({w})" for t, w in dis.items()))


def summary():
    from collections import Counter
    print("\n=== RINGKASAN ===")
    print("per tag:", dict(Counter(q["tag"] for q in DATA)))
    print("kunci:", dict(sorted(Counter(key_of(q) for q in DATA).items())))
    for tag in ("perbandingan_kuantitatif", "soal_cerita"):
        print(f"kunci {tag}:", dict(sorted(Counter(key_of(q) for q in DATA if q["tag"] == tag).items())))
    print("difficulty:", dict(sorted(Counter(q["difficulty"] for q in DATA).items())))


if __name__ == "__main__":
    check_pk()
    check_cerita()
    summary()
    if FAILS:
        print("\nGAGAL:")
        print("\n".join(FAILS))
        sys.exit(1)
    print("\nSEMUA CEK LULUS")
