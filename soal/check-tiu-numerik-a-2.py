"""Cek ulang kunci jawaban tiu-numerik-a-2.json (batch 2) dengan perhitungan independen.

Berhitung: tiap soal dihitung ulang dari ekspresinya di skrip ini, lalu
dicocokkan dengan opsi. Deret: tiap deret dibangkitkan ulang dengan kode,
suku yang tampil dicocokkan dengan stem, dan suku yang ditanya (titik-titik)
dibandingkan dengan opsi. Lolos jika tiap soal punya tepat satu opsi yang
benar dan opsi itulah yang berskor 5.

Pemakaian: python check-tiu-numerik-a-2.py [file.json]
"""
import json
import math
import re
import sys
from collections import Counter
from fractions import Fraction as F
from itertools import islice
from pathlib import Path

PATH = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("tiu-numerik-a-2.json")


# ---------- alat bantu berhitung ----------

def isqrt_exact(n):
    r = math.isqrt(n)
    assert r * r == n, f"{n} bukan kuadrat sempurna"
    return r


def iroot_exact(n, k):
    r = round(abs(n) ** (1 / k))
    assert r ** k == abs(n), f"{n} bukan pangkat {k} sempurna"
    return -r if n < 0 else r


def sqrt_frac(x):
    x = F(x)
    return F(isqrt_exact(x.numerator), isqrt_exact(x.denominator))


def ratio(*parts):
    g = 0
    for p in parts:
        g = math.gcd(g, p)
    return tuple(p // g for p in parts)


def ratio_from_fracs(*fr):
    """Ubah nilai pecahan relatif menjadi perbandingan bilangan bulat terkecil."""
    m = math.lcm(*[F(x).denominator for x in fr])
    return ratio(*[int(F(x) * m) for x in fr])


def pct(s):
    return F(s) / 100


# id -> (potongan teks yang wajib ada di stem, nilai benar, mode)
# mode: eq = sama persis, float = bilangan irasional (toleransi),
#       closest = opsi yang paling dekat, ratio = perbandingan
def nested_root(c, depth=200):
    x = 0.0
    for _ in range(depth):
        x = math.sqrt(c + x)
    return x


BERHITUNG = {
    41: ("−15 + 8 × (−3) − (−20) ÷ 4", F(-15) + 8 * F(-3) - F(-20) / 4, "eq"),
    42: ("2 1/4 + 3 2/3 − 1 5/6", (2 + F(1, 4)) + (3 + F(2, 3)) - (1 + F(5, 6)), "eq"),
    43: ("20% dari 35% dari 800", pct(20) * pct(35) * 800, "eq"),
    44: ("∛343 + ∛(−216) − ∛8", iroot_exact(343, 3) + iroot_exact(-216, 3) - iroot_exact(8, 3), "eq"),
    45: ("KPK dari 14, 21, dan 35", math.lcm(14, 21, 35), "eq"),
    46: ("0,36 ÷ 0,04 − 1,5 × 0,6", F("0.36") / F("0.04") - F("1.5") * F("0.6"), "eq"),
    47: ("(−4)^3 + (−3)^2 − 2^3", (-4) ** 3 + (-3) ** 2 - 2 ** 3, "eq"),
    48: ("1 3/5 × 2 1/2 ÷ 2/3", (1 + F(3, 5)) * (2 + F(1, 2)) / F(2, 3), "eq"),
    49: ("25% dari 360 dikurangi 3/8 dari 64", pct(25) * 360 - F(3, 8) * 64, "eq"),
    50: ("5.003 − 2.998", 5003 - 2998, "eq"),
    51: ("FPB dari 108 dan 162", math.gcd(108, 162), "eq"),
    52: ("64^(1/2) + 64^(1/3)", isqrt_exact(64) + iroot_exact(64, 3), "eq"),
    53: ("−2 1/2 × (−1 1/5) − 3 3/4 ÷ (−1 1/4)", -(2 + F(1, 2)) * -(1 + F(1, 5)) - (3 + F(3, 4)) / -(1 + F(1, 4)), "eq"),
    54: ("120% dari 75% dari 2.400", pct(120) * pct(75) * 2400, "eq"),
    55: ("30% dari x sama dengan 45% dari 120", pct(45) * 120 / pct(30), "eq"),
    56: ("√(9^2 + 12^2) − √(17^2 − 15^2)", isqrt_exact(9 ** 2 + 12 ** 2) - isqrt_exact(17 ** 2 - 15 ** 2), "eq"),
    57: ("32^(3/5) − 81^(3/4) + 8^(2/3)", iroot_exact(32, 5) ** 3 - iroot_exact(81, 4) ** 3 + iroot_exact(8, 3) ** 2, "eq"),
    58: ("2^10 × 5^8", 2 ** 10 * 5 ** 8, "eq"),
    59: ("(5^12 − 5^10) ÷ (5^11 + 5^10)", F(5 ** 12 - 5 ** 10, 5 ** 11 + 5 ** 10), "eq"),
    60: ("setiap 12 detik, lampu B setiap 20 detik, dan lampu C setiap 45 detik", math.lcm(12, 20, 45), "eq"),
    61: ("90 apel, 150 jeruk, dan 210 salak", math.gcd(90, 150, 210), "eq"),
    62: ("49,8 × 20,3 ÷ 9,95", 49.8 * 20.3 / 9.95, "closest"),
    63: ("(−1)^2027 + (−1)^2026 − 1^2025 + 0^2024", (-1) ** 2027 + (-1) ** 2026 - 1 ** 2025 + 0 ** 2024, "eq"),
    64: ("1,25 × 3,6 + 2,75 × 3,6", F("1.25") * F("3.6") + F("2.75") * F("3.6"), "eq"),
    65: ("103 × 97", 103 * 97, "eq"),
    66: ("0,125 × 72 + 0,375 × 72 − 37,5% × 48", F("0.125") * 72 + F("0.375") * 72 - pct("37.5") * 48, "eq"),
    67: ("2^x = 32, nilai 4^(x − 2) + 2^(x + 1)", [4 ** (x - 2) + 2 ** (x + 1) for x in range(20) if 2 ** x == 32][0], "eq"),
    68: ("√(2 7/9) + √(1 9/16)", sqrt_frac(2 + F(7, 9)) + sqrt_frac(1 + F(9, 16)), "eq"),
    69: ("48 ÷ (−6) × (−2) − (−3)^2 × 2", F(48) / -6 * -2 - (-3) ** 2 * 2, "eq"),
    70: ("15% × 0,4 ÷ 0,02", pct(15) * F("0.4") / F("0.02"), "eq"),
    71: ("a = 2/3 dan b = −3/4, nilai a^2 − 2ab + b^2", F(2, 3) ** 2 - 2 * F(2, 3) * F(-3, 4) + F(-3, 4) ** 2, "eq"),
    72: ("1/(1 × 3) + 1/(3 × 5) + 1/(5 × 7) + ... + 1/(19 × 21)", sum(F(1, n * (n + 2)) for n in range(1, 20, 2)), "eq"),
    73: ("(3^20 + 3^19 + 3^18) ÷ (13 × 3^17)", F(3 ** 20 + 3 ** 19 + 3 ** 18, 13 * 3 ** 17), "eq"),
    74: ("Angka satuan dari 2^2026 + 3^2026", (2 ** 2026 + 3 ** 2026) % 10, "eq"),
    75: ("√(12 + √(12 + √(12 + ...)))", nested_root(12), "float"),
    76: ("1^2 − 2^2 + 3^2 − 4^2 + ... + 19^2 − 20^2", sum(k * k if k % 2 else -k * k for k in range(1, 21)), "eq"),
    77: ("3,02^3 − 1,99^4", 3.02 ** 3 - 1.99 ** 4, "closest"),
    78: ("(1 − 1/4)(1 − 1/9)(1 − 1/16) × ... × (1 − 1/100)", math.prod(1 - F(1, n * n) for n in range(2, 11)), "eq"),
    79: ("x + 1/x = 5, nilai x^2 + 1/x^2", ((5 + math.sqrt(21)) / 2) ** 2 + ((5 + math.sqrt(21)) / 2) ** -2, "float"),
    80: ("(√7 + √3)^2 + (√7 − √3)^2", (math.sqrt(7) + math.sqrt(3)) ** 2 + (math.sqrt(7) - math.sqrt(3)) ** 2, "float"),
}


def parse_option(text):
    t = text.strip().replace("−", "-")
    if ":" in t:
        return "ratio", ratio(*[int(p) for p in t.split(":")])
    if "√" in t:
        a, b = t.split("√")
        return "num", (float(a) if a else 1.0) * math.sqrt(float(b))
    t = t.replace(".", "").replace(",", ".")
    m = re.fullmatch(r"(-?)(\d+) (\d+)/(\d+)", t)
    if m:
        v = int(m[2]) + F(int(m[3]), int(m[4]))
        return "num", -v if m[1] else v
    if "/" in t:
        n, d = t.split("/")
        return "num", F(int(n), int(d))
    return "num", F(t)


def correct_berhitung(q, n):
    frag, truth, mode = BERHITUNG[n]
    errs = []
    if frag not in q["stem"]:
        errs.append(f"stem tidak memuat '{frag}'")
    vals = [parse_option(o["text"]) for o in q["options"]]
    if mode == "ratio":
        hits = [i for i, (kind, v) in enumerate(vals) if kind == "ratio" and v == truth]
        shown = ":".join(map(str, truth))
    elif mode == "closest":
        dist = [abs(float(v) - truth) for _, v in vals]
        hits = [i for i, d in enumerate(dist) if d == min(dist)]
        shown = f"~{truth:.4f}"
    elif mode == "float":
        hits = [i for i, (_, v) in enumerate(vals) if abs(float(v) - truth) < 1e-9]
        shown = f"{truth:.6f}"
    else:
        hits = [i for i, (_, v) in enumerate(vals) if v == truth]
        shown = str(truth)
    return hits, shown, errs


# ---------- alat bantu deret ----------

def num(n):
    s = f"{abs(n):,}".replace(",", ".")
    return ("−" if n < 0 else "") + s


def huruf(p):
    """Posisi 1..26, memutar ke A lagi setelah Z."""
    return chr(ord("A") + (p - 1) % 26)


def primes():
    n = 2
    while True:
        if all(n % d for d in range(2, math.isqrt(n) + 1)):
            yield n
        n += 1


def take(gen, k):
    return list(islice(gen, k))


def rec(seed, f, k):
    s = list(seed)
    while len(s) < k:
        s.append(f(s))
    return s


def interleave(a, b):
    out = []
    for x, y in zip(a, b):
        out += [x, y]
    return out


def nums(xs):
    return [num(x) for x in xs]


def fr(x):
    x = F(x)
    if x.denominator == 1:
        return num(x.numerator)
    return ("−" if x < 0 else "") + f"{abs(x.numerator)}/{x.denominator}"


def mixed(x):
    x = F(x)
    w, r = divmod(x.numerator, x.denominator)
    return num(w) if r == 0 else f"{w} {r}/{x.denominator}"


def dec(x):
    x = F(x)
    if x.denominator == 1:
        return num(x.numerator)
    return str(float(x)).replace(".", ",")


def from_diffs(start, d1, d2, d3, k):
    """Deret aritmetika bertingkat tiga: selisih tingkat tiga tetap d3."""
    s = [start]
    while len(s) < k:
        s.append(s[-1] + d1)
        d1 += d2
        d2 += d3
    return s


def cum(start, steps):
    s = [start]
    for st in steps:
        s.append(s[-1] + st)
    return s


DERET = {
    46: nums(11 + 7 * i for i in range(6)),
    47: nums(200 - 15 * i for i in range(5)),
    48: nums(5 * 3 ** i for i in range(5)),
    49: [dec(F(2000, 5 ** i)) for i in range(5)],
    50: nums(interleave([4 + 4 * i for i in range(4)], [50 - 5 * i for i in range(4)])),
    51: [huruf(1 + 5 * i) for i in range(6)],
    52: nums(n * n - 1 for n in range(1, 8)),
    53: [huruf(25 - 3 * i) for i in range(6)],
    54: nums(13 + 8 * i for i in range(5)),
    55: nums(10 + i * i for i in range(7)),
    56: [huruf(1 + 2 * i) + str(1 + 2 * i) for i in range(5)],
    57: nums(n ** 3 for n in range(1, 7)),
    58: nums(rec([2], lambda s: 2 * s[-1] + 1, 6)),
    59: nums(4 + 3 * i * (i + 1) // 2 for i in range(6)),
    60: [fr(81 * F(2, 3) ** i) for i in range(5)],
    61: [fr(F(1, 2) * F(1, 3) ** i) for i in range(5)],
    62: [fr(F(3, 2) * F(2, 3) ** i) for i in range(6)],
    63: nums(interleave([3 * 2 ** i for i in range(4)], [100 - 5 * i for i in range(4)])),
    64: nums(interleave([n * n for n in range(1, 6)], [2 * 3 ** i for i in range(5)])),
    65: interleave([huruf(2 + 3 * i) for i in range(4)], [huruf(25 - 3 * i) for i in range(4)]),
    66: [huruf(p) for p in cum(13, [k if k % 2 else -k for k in range(1, 7)])],
    67: [huruf(2 + 3 * i) + str(2 + 3 * i) for i in range(5)],
    68: [huruf(26 - 2 * i) + str((i + 1) ** 2) for i in range(5)],
    69: nums(5 + i * (i + 2) for i in range(7)),
    70: nums(2 * 3 ** i for i in range(6)),
    71: nums((2 * n - 1) ** 2 - 1 for n in range(1, 7)),
    72: nums(n ** 3 if n % 2 else n ** 2 for n in range(1, 8)),
    73: nums(rec([720], lambda s: s[-1] // (len(s) + 1), 6)),
    74: nums(rec([1024], lambda s: s[-1] // (4 if len(s) % 2 else 2), 6)),
    75: nums(interleave([20 - 3 * i for i in range(5)], [3 * 2 ** i for i in range(5)])),
    76: [mixed(2 * F(3, 2) ** i) for i in range(5)],
    77: nums(100 - i * (i + 1) for i in range(6)),
    78: nums(2 + (3 ** i - 1) // 2 for i in range(6)),
    79: [huruf(1 + 3 * i) + str(2 ** (i + 1)) for i in range(5)],
    80: nums(interleave([7 + 3 * i for i in range(4)], [2 * 3 ** i for i in range(4)])),
    81: [huruf(p) for p in rec([3], lambda s: s[-1] + 2 if len(s) % 2 else s[-1] - 1, 7)],
    82: nums(from_diffs(1, 2, 3, 2, 7)),
    83: nums(from_diffs(2, 2, 3, 3, 7)),
    84: [num(2 ** (i + 1)) + huruf(2 ** (i + 1)) for i in range(5)],
    85: nums((n * (n + 1) // 2) ** 2 for n in range(1, 7)),
    86: nums(rec([1, 1], lambda s: s[-1] + 2 * s[-2], 7)),
    87: [fr(48 * F(-1, 4) ** i) for i in range(5)],
    88: nums(rec([3], lambda s: s[-1] * len(s) + len(s), 6)),
    89: interleave([huruf(p) for p in cum(1, [3, 4, 5])], [huruf(p) for p in cum(26, [-3, -4, -5])]),
    90: [num(n * n) + huruf(n * (n + 1) // 2) for n in range(1, 7)],
}


def norm(s):
    return re.sub(r"\s+", " ", s.strip())


def correct_deret(q, n):
    seq = DERET[n]
    errs = []
    tokens = [t.strip() for t in q["stem"].split("\n")[-1].split(",")]
    if len(tokens) > len(seq):
        return [], "", [f"stem lebih panjang ({len(tokens)}) dari deret yang dibangkitkan ({len(seq)})"]
    asked = []
    for i, t in enumerate(tokens):
        if t == "...":
            asked.append(seq[i])
        elif t != seq[i]:
            errs.append(f"suku ke-{i + 1} di stem '{t}' seharusnya '{seq[i]}'")
    if not asked:
        errs.append("stem tidak punya titik-titik")
    expected = ", ".join(asked)
    hits = [i for i, o in enumerate(q["options"]) if norm(o["text"]) == expected]
    return hits, expected, errs


def main():
    data = json.loads(PATH.read_text(encoding="utf-8"))
    problems = []
    tags = Counter()
    keypos = Counter()
    for q in data:
        qid = q["id"]
        tag = q["tag"]
        n = int(qid.rsplit("-", 1)[1])
        tags[tag] += 1
        if tag == "berhitung":
            hits, shown, errs = correct_berhitung(q, n)
        elif tag == "deret_angka":
            hits, shown, errs = correct_deret(q, n)
        else:
            problems.append(f"{qid}: tag tidak dikenal oleh skrip ini")
            continue
        five = [i for i, o in enumerate(q["options"]) if o["score"] == 5]
        if len(hits) != 1:
            errs.append(f"jumlah opsi benar = {len(hits)} (nilai benar {shown})")
        elif five != hits:
            errs.append(f"kunci skor 5 di {[q['options'][i]['key'] for i in five]}, padahal yang benar {q['options'][hits[0]]['key']} (nilai {shown})")
        for i in five:
            keypos[q["options"][i]["key"]] += 1
        for e in errs:
            problems.append(f"{qid}: {e}")
    missing_b = set(BERHITUNG) - {int(q["id"].rsplit("-", 1)[1]) for q in data if q["tag"] == "berhitung"}
    missing_d = set(DERET) - {int(q["id"].rsplit("-", 1)[1]) for q in data if q["tag"] == "deret_angka"}
    if missing_b or missing_d:
        problems.append(f"soal tidak ada di JSON: berhitung {sorted(missing_b)}, deret {sorted(missing_d)}")
    print(f"{PATH.name}: {len(data)} soal, per tag {dict(tags)}, kunci A-E {dict(sorted(keypos.items()))}")
    if problems:
        print("\n".join(problems))
        print(f"\nGAGAL: {len(problems)} masalah")
        sys.exit(1)
    print("OK: semua kunci dihitung ulang dan cocok, tepat satu opsi benar per soal")


if __name__ == "__main__":
    main()
