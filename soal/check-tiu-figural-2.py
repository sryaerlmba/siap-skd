"""Cek ulang kunci tiu-figural-2.json (batch 2 figural).

Tiga lapis pemeriksaan untuk setiap soal:
(a) Parser setara aplikasi. Stem dan opsi dibaca dengan aturan yang meniru
    `Figure.parse` dan `parseFiguralStem` di Figure.kt. Bedanya, di sini ketat:
    aplikasi diam-diam memakai nilai bawaan untuk kunci/nilai yang tidak ia
    kenali (misalnya bentuk yang tidak digambar jatuh ke persegi), jadi skrip
    ini gagal untuk setiap notasi yang tidak benar-benar digambar aplikasi.
(b) Aturan tiap soal ditulis eksplisit di tabel RULES (di bawah). Aturan itu
    diterapkan secara terprogram: analogi -> aturan(Gambar 1) harus = Gambar 2
    dan aturan(Gambar 3) harus = opsi berskor 5; serial -> aturan membangkitkan
    Gambar 1-5, empat pertama harus sama dengan stem dan yang kelima = kunci;
    ketidaksamaan -> ciri aturan sama pada empat opsi dan berbeda pada kunci.
(c) Lima opsi harus berbeda secara visual setelah normalisasi: nilai bawaan
    diisi (isi=putih, rotasi=0, titik=0, ukuran=sedang, garis=0) dan rotasi
    dibandingkan modulo sudut simetri putar bangun (persegi 90, segitiga 120,
    segienam 60, belah ketupat 180, lingkaran tidak berputar, dan seterusnya).
Ditambah solver mandiri dari batch 1 (diperluas dengan pergeseran sel):
semua tafsiran aturan di pustaka yang cocok dengan stem hanya boleh mengenai
opsi kunci, jadi tidak ada pengecoh yang bisa dibenarkan oleh tafsiran lain.

Pemakaian: python check-tiu-figural-2.py [file.json]
"""
import json
import re
import sys
from collections import Counter
from fractions import Fraction
from itertools import permutations, product
from pathlib import Path

# =====================================================================
# (a) Parser setara Figure.kt
# =====================================================================
KT_GRID_ROW = re.compile(r"^[.#ox/\\^]{3}$")          # Figure.gridRow
KT_HEADER = re.compile(r"^Gambar (\d+):\s*(.*)$")      # figureHeader
KT_STEM = re.compile(r"^\[(grid|bentuk)]\s*")          # parseFiguralStem
KEYS = ["bentuk", "isi", "rotasi", "titik", "panah", "ukuran", "garis"]
# Bentuk yang punya cabang gambar sendiri di drawShape; nama lain jatuh ke persegi.
DRAWN = {"lingkaran", "persegi", "segitiga", "segilima", "segienam", "segitujuh", "segidelapan",
         "belah ketupat", "trapesium", "layang-layang"}
ISI = ["putih", "abu", "hitam"]                        # cabang warna di drawShape
UKURAN = ["kecil", "sedang", "besar"]                  # cabang skala di drawShape
DIRS = {"atas": 0, "kanan-atas": 45, "kanan": 90, "kanan-bawah": 135, "bawah": 180,
        "kiri-bawah": 225, "kiri": 270, "kiri-atas": 315}   # cabang arah panah
DIR_NAME = {v: k for k, v in DIRS.items()}
DEFAULTS = {"isi": "putih", "rotasi": 0, "titik": 0, "panah": None, "ukuran": "sedang", "garis": 0}


def kt_figure(text):
    """Meniru Figure.parse. Mengembalikan ('grid', rows) atau ('bentuk', dict); gagal jika tidak dikenali."""
    t = text.strip()
    lines = [ln.strip() for ln in t.splitlines()]
    if len(lines) == 3 and all(KT_GRID_ROW.match(ln) for ln in lines):
        if text != "\n".join(lines):
            raise ValueError(f"grid berisi spasi/baris tambahan: {text!r}")
        return "grid", tuple(lines)
    if t.startswith("bentuk="):
        kv = {}
        for part in t.split(";"):
            p = part.strip().split("=", 1)
            if len(p) != 2:
                raise ValueError(f"bagian tanpa '=' diabaikan aplikasi: {part!r} di {text!r}")
            k, v = p[0].strip(), p[1].strip()
            if k not in KEYS:
                raise ValueError(f"kunci tidak dikenal aplikasi: {k!r} di {text!r}")
            if k in kv:
                raise ValueError(f"kunci ganda {k!r} di {text!r}")
            ok = {"bentuk": v in DRAWN, "isi": v in ISI, "ukuran": v in UKURAN, "panah": v in DIRS,
                  "rotasi": v.isdigit() and int(v) % 45 == 0 and int(v) < 360,
                  "titik": v.isdigit(), "garis": v.isdigit()}[k]
            if not ok:
                raise ValueError(f"nilai tidak digambar aplikasi: {k}={v!r} di {text!r}")
            kv[k] = v
        return "bentuk", kv
    raise ValueError(f"bukan notasi gambar: {text!r}")


def kt_stem(stem):
    """Meniru parseFiguralStem: (notasi, [(nomor, gambar)], intro, pertanyaan). Gagal jika ada gambar yang tak terbaca."""
    m = KT_STEM.match(stem)
    if not m:
        raise ValueError("stem tidak diawali [grid] atau [bentuk]")
    body = stem[m.end():].splitlines()
    figs, intro, tail = [], [], []
    i = 0
    while i < len(body):
        line = body[i].strip()
        h = KT_HEADER.search(line)
        if h:
            inline = h.group(2).strip()
            if inline:
                figs.append((int(h.group(1)), kt_figure(inline)))
                i += 1
            else:
                figs.append((int(h.group(1)), kt_figure("\n".join(r.strip() for r in body[i + 1:i + 4]))))
                i += 4
        else:
            (tail if figs else intro).append(line)
            i += 1
    return m.group(1), figs, " ".join(intro).strip(), " ".join(tail).strip()


# =====================================================================
# Grid 3x3: transformasi
# =====================================================================
SYMS = "#ox^/\\"
FLIP = str.maketrans("/\\", "\\/")
GEOM = {
    "id": (lambda r, c: (r, c), False),
    "r90": (lambda r, c: (2 - c, r), True),        # putar 90 derajat searah jarum jam
    "r180": (lambda r, c: (2 - r, 2 - c), False),
    "r270": (lambda r, c: (c, 2 - r), True),       # putar 90 derajat berlawanan arah
    "mv": (lambda r, c: (r, 2 - c), True),         # cermin sumbu vertikal (kiri-kanan)
    "mh": (lambda r, c: (2 - r, c), True),         # cermin sumbu horizontal (atas-bawah)
    "tr": (lambda r, c: (c, r), False),            # cermin diagonal kiri atas-kanan bawah
    "atr": (lambda r, c: (2 - c, 2 - r), False),   # cermin diagonal kanan atas-kiri bawah
}
GEOM_NAMES = list(GEOM)
UPRIGHT_SAFE = {"id", "mv"}   # '^' selalu tegak; hanya ini yang tetap bisa ditulis

PER = [(0, 0), (0, 1), (0, 2), (1, 2), (2, 2), (2, 1), (2, 0), (1, 0)]  # tepi 1..8 searah jarum jam
PIDX = {p: i for i, p in enumerate(PER)}
CENTER = (1, 1)
CORNERS = [(0, 0), (0, 2), (2, 0), (2, 2)]
EDGES = [(0, 1), (1, 0), (1, 2), (2, 1)]
LINES = [frozenset((r, c) for c in range(3)) for r in range(3)] + \
        [frozenset((r, c) for r in range(3)) for c in range(3)] + \
        [frozenset((i, i) for i in range(3)), frozenset((i, 2 - i) for i in range(3))]


def _move_map(name):
    """Pergeseran sel (simbol tidak berputar): p<k> geser k sel searah jarum jam di tepi (pusat diam),
    k<k> geser k kolom ke kanan, b<k> geser k baris ke bawah, keduanya melingkar."""
    kind, k = name[0], int(name[1:])
    m = {}
    for r in range(3):
        for c in range(3):
            if kind == "p":
                m[(r, c)] = (r, c) if (r, c) == CENTER else PER[(PIDX[(r, c)] + k) % 8]
            elif kind == "k":
                m[(r, c)] = (r, (c + k) % 3)
            else:
                m[(r, c)] = ((r + k) % 3, c)
    return m


MOVES = {n: _move_map(n) for n in [f"p{k}" for k in range(1, 8)] + ["k1", "k2", "b1", "b2"]}
TRANSFORMS = GEOM_NAMES + list(MOVES)


def geom(g, name):
    if name in MOVES:
        out = [["."] * 3 for _ in range(3)]
        for (r, c), (r2, c2) in MOVES[name].items():
            out[r2][c2] = g[r][c]
        return tuple("".join(r) for r in out)
    if name not in UPRIGHT_SAFE and any("^" in r for r in g):
        return None
    f, flip = GEOM[name]
    out = []
    for r in range(3):
        row = "".join(g[f(r, c)[0]][f(r, c)[1]] for c in range(3))
        out.append(row.translate(FLIP) if flip else row)
    return tuple(out)


FWD = {n: {f(r, c): (r, c) for r in range(3) for c in range(3)} for n, (f, _) in GEOM.items()}


def op_replace(a, b):
    return lambda g: tuple(r.replace(a, b) for r in g)


def op_swap(a, b):
    t = str.maketrans(a + b, b + a)
    return lambda g: tuple(r.translate(t) for r in g)


def op_center(s):
    return lambda g: (g[0], g[1][0] + s + g[1][2], g[2])


def op_corners(s):
    def f(g):
        rows = [list(r) for r in g]
        for r, c in CORNERS:
            if rows[r][c] == ".":
                rows[r][c] = s
        return tuple("".join(r) for r in rows)
    return f


OPS = [("tetap", lambda g: g)]
for _a in SYMS:
    for _b in SYMS + ".":
        if _a != _b:
            OPS.append((f"ganti {_a} jadi {_b}", op_replace(_a, _b)))
_all = SYMS + "."
for _i, _a in enumerate(_all):
    for _b in _all[_i + 1:]:
        OPS.append((f"tukar {_a} dan {_b}", op_swap(_a, _b)))
for _s in "#ox^.":
    OPS.append((f"pusat jadi {_s}", op_center(_s)))
for _s in "#ox^":
    OPS.append((f"pojok kosong jadi {_s}", op_corners(_s)))

GRID_RULES = [(f"{gn} + {on}", gn, op) for gn in TRANSFORMS for on, op in OPS]


def apply_rule(rule, g):
    t = geom(g, rule[1])
    return None if t is None else rule[2](t)


def cells(g, s):
    return frozenset((r, c) for r in range(3) for c in range(3) if g[r][c] == s)


def apply_dsl(g, rule):
    """Aturan grid tertulis, token dipisah spasi: r90 r180 r270 mv mh tr atr, p1..p7 / p-1 (geser tepi),
    k1 k-1 (geser kolom), b1 b-1 (geser baris), 'a>b' ganti, 'a<>b' tukar, 'pusat=s', 'pojok=s'."""
    for tok in rule.split():
        if g is None:
            return None
        m = re.fullmatch(r"([pkb])(-?\d)", tok)
        if m:
            mod = 8 if m.group(1) == "p" else 3
            g = geom(g, f"{m.group(1)}{int(m.group(2)) % mod}")
        elif tok in GEOM:
            g = geom(g, tok)
        elif "<>" in tok:
            a, b = tok.split("<>")
            g = op_swap(a, b)(g)
        elif ">" in tok:
            a, b = tok.split(">")
            g = op_replace(a, b)(g)
        elif tok.startswith("pusat="):
            g = op_center(tok[-1])(g)
        elif tok.startswith("pojok="):
            g = op_corners(tok[-1])(g)
        else:
            raise ValueError(f"token aturan tidak dikenal {tok!r}")
    return g


# =====================================================================
# Bentuk: struktur dan transformasi
# =====================================================================
SIDES = {"lingkaran": 0, "segitiga": 3, "persegi": 4, "belah ketupat": 4, "trapesium": 4,
         "layang-layang": 4, "segilima": 5, "segienam": 6, "segitujuh": 7, "segidelapan": 8}
NAME_BY_SIDES = {3: "segitiga", 4: "persegi", 5: "segilima", 6: "segienam", 7: "segitujuh", 8: "segidelapan"}
# sudut simetri putar sesuai gambar di drawShape (0 = tidak bisa diputar, 360 = tidak simetris)
SYM = {"lingkaran": 0, "segitiga": 120, "persegi": 90, "belah ketupat": 180, "trapesium": 360,
       "layang-layang": 360, "segilima": 72, "segienam": 60, "segitujuh": 360, "segidelapan": 45}


def parse_bentuk(text):
    """Format ketat batch 1: 'k=v; k=v' dengan urutan KEYS. Panah jadi derajat."""
    kind, kv = kt_figure(text)
    if kind != "bentuk":
        raise ValueError(f"bukan notasi bentuk: {text!r}")
    if text != "; ".join(f"{k}={v}" for k, v in kv.items()):
        raise ValueError(f"pemisah harus '; ' tanpa spasi lain: {text!r}")
    if list(kv) != sorted(kv, key=KEYS.index) or "bentuk" not in kv:
        raise ValueError(f"urutan kunci harus {KEYS}: {text!r}")
    d = {}
    for k, v in kv.items():
        d[k] = DIRS[v] if k == "panah" else int(v) if k in ("rotasi", "titik", "garis") else v
    if "rotasi" in d and SYM[d["bentuk"]] == 0:
        raise ValueError(f"rotasi tidak bermakna untuk {d['bentuk']}")
    return d


def parse_grid(text):
    kind, rows = kt_figure(text)
    if kind != "grid":
        raise ValueError(f"bukan notasi grid: {text!r}")
    return rows


def fmt_bentuk(d):
    return "; ".join(f"{k}={DIR_NAME[v] if k == 'panah' else v}" for k, v in d.items())


def canon_rot(bentuk, r):
    s = SYM[bentuk]
    return r % s if s else 0


def canon_b(d):
    out = dict(d)
    if "rotasi" in out:
        out["rotasi"] = canon_rot(out["bentuk"], out["rotasi"])
    return tuple((k, out[k]) for k in KEYS if k in out)


def visual(fig, notation):
    """(c) Bentuk tampilan: nilai bawaan diisi dan rotasi dinormalisasi menurut simetri bangun."""
    if notation == "grid":
        return fig
    full = dict(DEFAULTS)
    full.update(fig)
    full["rotasi"] = canon_rot(full["bentuk"], full["rotasi"])
    return tuple((k, full.get(k)) for k in KEYS)


GEOM_B = [(f"putar {a}", a, None) for a in range(0, 360, 45)] + [("cermin kiri-kanan", 0, "v"), ("cermin atas-bawah", 0, "h")]


def geom_b(d, a, m):
    if m == "v":
        f = lambda x: (-x) % 360  # noqa: E731
    elif m == "h":
        f = lambda x: (180 - x) % 360  # noqa: E731
    else:
        f = lambda x: (x + a) % 360  # noqa: E731
    out = dict(d)
    for k in ("rotasi", "panah"):
        if k in out:
            out[k] = f(out[k])
    return out


def apply_bentuk_rule(d, spec):
    """Aturan analogi bentuk: geo=('putar', a)|('cermin', 'v'|'h'); sisi=+k; isi='balik'|'tetap'|{a: b};
    ukuran=+k; titik/garis=+k."""
    out = dict(d)
    if "geo" in spec:
        kind, v = spec["geo"]
        out = geom_b(out, v, None) if kind == "putar" else geom_b(out, 0, v)
    if "sisi" in spec:
        out["bentuk"] = NAME_BY_SIDES[SIDES[out["bentuk"]] + spec["sisi"]]
    if "isi" in spec:
        s = spec["isi"]
        mp = {"putih": "hitam", "hitam": "putih"} if s == "balik" else {} if s == "tetap" else s
        out["isi"] = mp.get(out["isi"], out["isi"])
    if "ukuran" in spec:
        out["ukuran"] = UKURAN[UKURAN.index(out["ukuran"]) + spec["ukuran"]]
    for k in ("titik", "garis"):
        if k in spec:
            out[k] = out[k] + spec[k]
            if out[k] < 0:
                raise ValueError("jumlah negatif")
    return out


# =====================================================================
# Pembangkit barisan (serial) dari aturan tertulis
# =====================================================================
def track_cells(tr, n):
    """Sel yang ditempati satu simbol pada langkah n (0..4)."""
    kind = tr[0]
    if kind == "tepi":       # ("tepi", posisi awal 1-8, langkah, tambahan langkah tiap kali)
        _, start, step, acc = tr
        pos = start - 1 + sum(step + acc * i for i in range(n))
        return {PER[pos % 8]}
    if kind == "busur":      # ("busur", awal 1-8, panjang, geser awal, tambah panjang)
        _, start, ln, ds, dl = tr
        s, L = start - 1 + ds * n, ln + dl * n
        return {PER[(s + i) % 8] for i in range(L)}
    if kind == "geser":      # ("geser", [(r, c)], dr, dc) translasi melingkar
        _, cs, dr, dc = tr
        return {((r + dr * n) % 3, (c + dc * n) % 3) for r, c in cs}
    if kind == "tetap":
        return set(tr[1])
    if kind == "kedip":      # ("kedip", [(r, c)], muncul di langkah genap?)
        return set(tr[1]) if (n % 2 == 0) == tr[2] else set()
    if kind == "siklus":     # ("siklus", [[sel...], [sel...], ...])
        return set(tr[1][n % len(tr[1])])
    raise ValueError(f"jejak tidak dikenal {tr!r}")


def frames_grid(spec, g1):
    kind = spec[0]
    if kind == "ulang":
        fr = [g1]
        for _ in range(4):
            fr.append(apply_dsl(fr[-1], spec[1]))
        return fr
    if kind == "seling":
        fr = [g1]
        for i in range(4):
            fr.append(apply_dsl(fr[-1], spec[1 + i % 2]))
        return fr
    if kind == "jejak":
        fr = []
        for n in range(5):
            grid = [["."] * 3 for _ in range(3)]
            for sym, tr in spec[1].items():
                for r, c in track_cells(tr, n):
                    if grid[r][c] != ".":
                        raise ValueError(f"dua simbol bertumpuk di langkah {n + 1}")
                    grid[r][c] = sym
            fr.append(tuple("".join(r) for r in grid))
        return fr
    raise ValueError(kind)


def seq_value(s, n, prev):
    kind = s[0]
    if kind == "tetap":
        return s[1]
    if kind == "aritmetika":     # (awal, beda, tambahan beda)
        _, a, d, acc = s
        return a + sum(d + acc * i for i in range(n))
    if kind == "putar":          # sudut mod 360: (awal, langkah, tambahan langkah)
        _, a, d, acc = s
        return (a + sum(d + acc * i for i in range(n))) % 360
    if kind == "kali":
        return s[1] * s[2] ** n
    if kind == "fib":
        a, b = s[1], s[2]
        for _ in range(n):
            a, b = b, a + b
        return a
    if kind == "siklus":
        return s[1][n % len(s[1])]
    if kind == "sisi":           # jumlah sisi aritmetika
        return NAME_BY_SIDES[s[1] + s[2] * n]
    if kind == "ikut-sisi":      # nilai = jumlah sisi bentuk + selisih
        return SIDES[prev["bentuk"]] + s[1]
    raise ValueError(kind)


def frames_bentuk(spec):
    fr = []
    for n in range(5):
        d = {}
        for k in KEYS:
            if k in spec:
                v = seq_value(spec[k], n, d)
                d[k] = DIRS[v] if k == "panah" and isinstance(v, str) else v
        fr.append(d)
    return fr


# =====================================================================
# Solver mandiri (dari batch 1, diperluas)
# =====================================================================
def solve_analogi_grid(g1, g2, g3):
    preds = {}
    for rule in GRID_RULES:
        if apply_rule(rule, g1) == g2:
            p = apply_rule(rule, g3)
            if p is not None:
                preds.setdefault(p, []).append(rule[0])
    return preds


def cat_cands(order, a, b, c):
    out = {p[c] for p in (dict(zip(order, q)) for q in permutations(order)) if p[a] == b}
    x = order.index(c) + order.index(b) - order.index(a)
    if 0 <= x < len(order):
        out.add(order[x])
    return out


def num_cands(a, b, c):
    out = {c + (b - a)}
    if a != 0:
        x = Fraction(c) * Fraction(b, a)
        if x.denominator == 1:
            out.add(int(x))
    return {v for v in out if v >= 0}


def shape_cands(a, b, c):
    if a == b:
        return {c}
    sa, sb, sc = SIDES[a], SIDES[b], SIDES[c]
    if not (sa and sb and sc):
        return set()
    return {NAME_BY_SIDES[v] for v in num_cands(sa, sb, sc) if v in NAME_BY_SIDES}


def solve_analogi_bentuk(d1, d2, d3):
    keys = list(d1)
    geo_keys = [k for k in ("rotasi", "panah") if k in keys]
    geos = []
    for _, a, m in GEOM_B:
        t = geom_b(d1, a, m)
        ok = True
        for k in geo_keys:
            if k == "rotasi":
                ok &= canon_rot(d2["bentuk"], t[k]) == canon_rot(d2["bentuk"], d2[k])
            else:
                ok &= t[k] == d2[k]
        if ok:
            geos.append((a, m))
    preds = {}
    for a, m in geos:
        g3 = geom_b(d3, a, m)
        for b in shape_cands(d1["bentuk"], d2["bentuk"], d3["bentuk"]):
            per = {"bentuk": {b}}
            for k in keys:
                if k == "bentuk":
                    continue
                if k in geo_keys:
                    per[k] = {g3[k]}
                elif k == "isi":
                    per[k] = cat_cands(ISI, d1[k], d2[k], d3[k])
                elif k == "ukuran":
                    per[k] = cat_cands(UKURAN, d1[k], d2[k], d3[k])
                else:
                    per[k] = num_cands(d1[k], d2[k], d3[k])
                    if d2[k] == SIDES[d2["bentuk"]]:
                        per[k] = per[k] | {SIDES[b]}
            label = f"geometri {a}{m or ''}"
            for combo in product(*(sorted(per[k], key=str) for k in keys)):
                preds.setdefault(canon_b(dict(zip(keys, combo))), []).append(label)
    return preds


def grid_features(g):
    s = "".join(g)
    f = {f"jumlah {ch}": s.count(ch) for ch in SYMS}
    f["jumlah elemen"] = 9 - s.count(".")
    f["macam simbol"] = len(set(s) - {"."})
    f["selisih # dan o"] = s.count("#") - s.count("o")
    for gn in GEOM_NAMES[1:]:
        t = geom(g, gn)
        f[f"simetri {gn}"] = None if t is None else t == g
    rots = [geom(g, n) for n in ("id", "r90", "r180", "r270")]
    f["kelas rotasi"] = None if None in rots else min(rots)
    allg = [geom(g, n) for n in GEOM_NAMES]
    f["kelas rotasi+cermin"] = None if None in allg else min(allg)
    f["isi pusat"] = g[1][1]
    f["pojok terisi"] = sum(g[r][c] != "." for r, c in CORNERS)
    f["tepi tengah terisi"] = sum(g[r][c] != "." for r, c in EDGES)
    occ = {(r, c) for r in range(3) for c in range(3) if g[r][c] != "."}
    f["segaris"] = any(occ <= ln for ln in LINES) if len(occ) >= 2 else None
    f["garis miring campur"] = "/" in s and "\\" in s
    return f


def bentuk_features(d):
    f = {k: v for k, v in canon_b(d)}
    s = SIDES[d["bentuk"]]
    f["sisi"] = s
    f["sisi genap"] = (s % 2 == 0) if s else None
    if "titik" in d:
        f["titik genap"] = d["titik"] % 2 == 0
        f["titik - sisi"] = d["titik"] - s
    if "garis" in d:
        f["garis - sisi"] = d["garis"] - s
    if "titik" in d and "garis" in d:
        f["titik + garis"] = d["titik"] + d["garis"]
        f["titik - garis"] = d["titik"] - d["garis"]
        f["titik + garis - sisi"] = d["titik"] + d["garis"] - s
        f["titik : garis"] = Fraction(d["titik"], d["garis"]) if d["garis"] else None
    if "panah" in d:
        f["panah miring"] = d["panah"] % 90 != 0
    if "panah" in d and "rotasi" in d:
        f["panah relatif rotasi"] = canon_rot(d["bentuk"], d["panah"] - d["rotasi"])
    return f


DEP_KEYS = ["bentuk", "sisi genap", "isi", "ukuran", "panah", "rotasi", "titik genap"]


def odd_one_flags(feats, deps=False):
    flags = {}
    for name in feats[0]:
        vals = [repr(f.get(name)) for f in feats]
        cnt = Counter(vals)
        if sorted(cnt.values()) == [1, 4]:
            i = next(j for j, v in enumerate(vals) if cnt[v] == 1)
            flags.setdefault(i, []).append(name)
    if deps:
        keys = [k for k in DEP_KEYS if k in feats[0]]
        for P in keys:
            for Q in keys:
                if P == Q:
                    continue
                for i in range(5):
                    m, seen, ok = {}, Counter(), True
                    for j, f in enumerate(feats):
                        if j != i:
                            seen[repr(f[P])] += 1
                            if m.setdefault(repr(f[P]), repr(f[Q])) != repr(f[Q]):
                                ok = False
                    pi = repr(feats[i][P])
                    if ok and len(m) >= 2 and seen[pi] >= 2 and m[pi] != repr(feats[i][Q]):
                        flags.setdefault(i, []).append(f"{P} menentukan {Q}")
    return flags


def shift(P, k):
    return frozenset(PER[(PIDX[p] + k) % 8] for p in P)


def arc_of(P):
    if not P or len(P) >= 8 or CENTER in P:
        return None
    for s in range(8):
        if P == frozenset(PER[(s + i) % 8] for i in range(len(P))):
            return s, len(P)
    return None


def translate(P, dr, dc):
    return frozenset(((r + dr) % 3, (c + dc) % 3) for r, c in P)


def symbol_seq_preds(Ps):
    C = {}
    if Ps[0] == Ps[2] and Ps[1] == Ps[3]:
        C[Ps[0]] = "periode 2/tetap"
    if Ps[0] == Ps[3]:
        C.setdefault(Ps[1], "periode 3")
    for gn in GEOM_NAMES[1:]:
        T = lambda P, m=FWD[gn]: frozenset(m[p] for p in P)  # noqa: E731
        if all(T(Ps[i]) == Ps[i + 1] for i in range(3)):
            C.setdefault(T(Ps[3]), f"posisi {gn} tiap langkah")
    if all(Ps):
        for dr in range(3):
            for dc in range(3):
                if (dr or dc) and all(translate(Ps[i], dr, dc) == Ps[i + 1] for i in range(3)):
                    C.setdefault(translate(Ps[3], dr, dc), f"translasi {dr},{dc}")
    if all(Ps) and all(CENTER not in P for P in Ps):
        ks = [[k for k in range(8) if shift(Ps[i], k) == Ps[i + 1]] for i in range(3)]
        for k1, k2, k3 in product(*ks):
            if (k2 - k1) % 8 == (k3 - k2) % 8:
                C.setdefault(shift(Ps[3], (2 * k3 - k2) % 8), f"geser {k1},{k2},{k3}")
    arcs = [arc_of(P) for P in Ps]
    if all(arcs):
        s = [a[0] for a in arcs]
        ln = [a[1] for a in arcs]
        ds, dl = (s[1] - s[0]) % 8, ln[1] - ln[0]
        if all((s[i + 1] - s[i]) % 8 == ds and ln[i + 1] - ln[i] == dl for i in range(3)):
            L, S = ln[3] + dl, (s[3] + ds) % 8
            if 0 <= L <= 8:
                C.setdefault(frozenset(PER[(S + i) % 8] for i in range(L)), "busur")
    return C


def solve_serial_grid(fr):
    preds = {}

    def add(p, why):
        if p is not None:
            preds.setdefault(p, []).append(why)

    for rule in GRID_RULES:
        if all(apply_rule(rule, fr[i]) == fr[i + 1] for i in range(3)):
            add(apply_rule(rule, fr[3]), f"ulang {rule[0]}")
    A = [r for r in GRID_RULES if apply_rule(r, fr[0]) == fr[1] and apply_rule(r, fr[2]) == fr[3]]
    if A:
        for r in GRID_RULES:
            if apply_rule(r, fr[1]) == fr[2]:
                add(apply_rule(r, fr[3]), f"selang-seling {A[0][0]} / {r[0]}")
    if fr[0] == fr[2] and fr[1] == fr[3]:
        add(fr[0], "periode 2")
    if fr[0] == fr[3]:
        add(fr[1], "periode 3")
    rots = ["id", "r90", "r180", "r270"]
    ks = [[k for k in range(4) if geom(fr[i], rots[k]) == fr[i + 1]] for i in range(3)]
    for k1, k2, k3 in product(*ks):
        if (k2 - k1) % 4 == (k3 - k2) % 4:
            add(geom(fr[3], rots[(2 * k3 - k2) % 4]), "putaran bertambah")
    syms = sorted(set("".join("".join(f) for f in fr)) - {"."})
    per = [[(s, P, why) for P, why in symbol_seq_preds([cells(f, s) for f in fr]).items()] for s in syms]
    for combo in product(*per):
        grid = [["."] * 3 for _ in range(3)]
        ok = True
        for s, P, _ in combo:
            for r, c in P:
                ok &= grid[r][c] == "."
                grid[r][c] = s
        if ok:
            add(tuple("".join(r) for r in grid), "per simbol: " + ", ".join(f"{s} {w}" for s, _, w in combo))
    return preds


def seq_num_preds(v, mod=None):
    norm = (lambda x: x % mod) if mod else (lambda x: x)  # noqa: E731
    P = set()
    d = [norm(v[i + 1] - v[i]) for i in range(3)]
    if d[0] == d[1] == d[2]:
        P.add(norm(v[3] + d[2]))
    if norm(d[1] - d[0]) == norm(d[2] - d[1]):
        P.add(norm(v[3] + d[2] + d[2] - d[1]))
    if v[0] == v[2] and v[1] == v[3]:
        P.add(v[0])
    if v[0] == v[3]:
        P.add(v[1])
    if not mod:
        if 0 not in v[:3]:
            r = Fraction(v[1], v[0])
            if Fraction(v[2], v[1]) == r and Fraction(v[3], v[2]) == r and (v[3] * r).denominator == 1:
                P.add(int(v[3] * r))
        if v[2] == v[0] + v[1] and v[3] == v[1] + v[2]:
            P.add(v[2] + v[3])
    return P


def seq_cat_preds(v):
    P = set()
    if v[0] == v[2] and v[1] == v[3]:
        P.add(v[0])
    if v[0] == v[3]:
        P.add(v[1])
    return P


def solve_serial_bentuk(fr):
    keys = list(fr[0])
    cand = {}
    for k in keys:
        vals = [f[k] for f in fr]
        if k == "bentuk":
            C = seq_cat_preds(vals)
            sides = [SIDES[v] for v in vals]
            if all(sides):
                C |= {NAME_BY_SIDES[x] for x in seq_num_preds(sides) if x in NAME_BY_SIDES}
        elif k in ("isi", "ukuran"):
            order = ISI if k == "isi" else UKURAN
            C = seq_cat_preds(vals) | {order[x] for x in seq_num_preds([order.index(x) for x in vals]) if 0 <= x < 3}
        elif k in ("rotasi", "panah"):
            C = seq_num_preds(vals, 360)
        else:
            C = {x for x in seq_num_preds(vals) if x >= 0}
        cand[k] = C

    def num(f, k):
        return SIDES[f["bentuk"]] if k == "sisi" else f[k]

    for X, Y in (("titik", "sisi"), ("garis", "sisi"), ("titik", "garis"), ("garis", "titik")):
        if X in keys and (Y == "sisi" or Y in keys):
            diffs = {num(f, X) - num(f, Y) for f in fr}
            if len(diffs) == 1:
                c = diffs.pop()
                ys = [SIDES[b] for b in cand["bentuk"]] if Y == "sisi" else list(cand[Y])
                cand[X] = cand[X] | {y + c for y in ys if y + c >= 0}
    if "panah" in keys and "rotasi" in keys:
        diffs = {(f["panah"] - f["rotasi"]) % 360 for f in fr}
        if len(diffs) == 1:
            c = diffs.pop()
            cand["panah"] = cand["panah"] | {(r + c) % 360 for r in cand["rotasi"]}
            cand["rotasi"] = cand["rotasi"] | {(p - c) % 360 for p in cand["panah"]}
    preds = {}
    for combo in product(*(sorted(cand[k], key=str) for k in keys)):
        d = dict(zip(keys, combo))
        if "rotasi" in d and SYM[d["bentuk"]] == 0:
            continue
        preds.setdefault(canon_b(d), []).append("deret per atribut")
    return preds


# =====================================================================
# (b) Aturan tertulis tiap soal
# =====================================================================
def n_sym(g, s):
    return "".join(g).count(s)


RULES = {
    # ---------------- analogi gambar ----------------
    "tiu-figural-analogi_gambar-0026": ("grid", "tr"),
    "tiu-figural-analogi_gambar-0027": ("grid", "o<>x"),
    "tiu-figural-analogi_gambar-0028": ("grid", "k1"),
    "tiu-figural-analogi_gambar-0029": ("grid", "b-1"),
    "tiu-figural-analogi_gambar-0030": ("grid", "#>o"),
    "tiu-figural-analogi_gambar-0031": ("bentuk", {"geo": ("putar", 45)}),
    "tiu-figural-analogi_gambar-0032": ("bentuk", {"ukuran": 2, "garis": 2}),
    "tiu-figural-analogi_gambar-0033": ("bentuk", {"isi": {"abu": "hitam"}, "garis": -1}),
    "tiu-figural-analogi_gambar-0034": ("grid", "p1"),
    "tiu-figural-analogi_gambar-0035": ("grid", "atr"),
    "tiu-figural-analogi_gambar-0036": ("grid", "r180"),
    "tiu-figural-analogi_gambar-0037": ("grid", "mv"),
    "tiu-figural-analogi_gambar-0038": ("grid", "b1 o<>x"),
    "tiu-figural-analogi_gambar-0039": ("grid", "mh o>."),
    "tiu-figural-analogi_gambar-0040": ("bentuk", {"geo": ("cermin", "h")}),
    "tiu-figural-analogi_gambar-0041": ("bentuk", {"sisi": 2, "isi": "balik"}),
    "tiu-figural-analogi_gambar-0042": ("bentuk", {"geo": ("putar", 135)}),
    "tiu-figural-analogi_gambar-0043": ("bentuk", {"geo": ("putar", 180)}),
    "tiu-figural-analogi_gambar-0044": ("bentuk", {"titik": -2, "garis": 2}),
    "tiu-figural-analogi_gambar-0045": ("bentuk", {"geo": ("putar", 315), "ukuran": 1}),
    "tiu-figural-analogi_gambar-0046": ("grid", "k1 #<>o"),
    "tiu-figural-analogi_gambar-0047": ("grid", "tr #<>."),
    "tiu-figural-analogi_gambar-0048": ("grid", "p1 x>#"),
    "tiu-figural-analogi_gambar-0049": ("grid", "r90 #>."),
    "tiu-figural-analogi_gambar-0050": ("bentuk", {"geo": ("putar", 270), "sisi": -1, "isi": "balik"}),
    # ---------------- ketidaksamaan: (ciri, fungsi) ----------------
    "tiu-figural-ketidaksamaan-0021": ("ciri", "isi sel pusat", lambda g: g[1][1]),
    "tiu-figural-ketidaksamaan-0022": ("ciri", "panah miring (diagonal)", lambda d: d["panah"] % 90 != 0),
    "tiu-figural-ketidaksamaan-0023": ("ciri", "banyak pojok terisi", lambda g: sum(g[r][c] != "." for r, c in CORNERS)),
    "tiu-figural-ketidaksamaan-0024": ("ciri", "warna isi", lambda d: d["isi"]),
    "tiu-figural-ketidaksamaan-0025": ("ciri", "banyak macam simbol", lambda g: len(set("".join(g)) - {"."})),
    "tiu-figural-ketidaksamaan-0026": ("ciri", "banyak silang", lambda g: n_sym(g, "x")),
    "tiu-figural-ketidaksamaan-0027": ("ciri", "simetris diagonal kiri atas-kanan bawah", lambda g: geom(g, "tr") == g),
    "tiu-figural-ketidaksamaan-0028": ("ciri", "banyak # sama dengan banyak o", lambda g: n_sym(g, "#") == n_sym(g, "o")),
    "tiu-figural-ketidaksamaan-0029": ("ciri", "titik genap", lambda d: d["titik"] % 2 == 0),
    "tiu-figural-ketidaksamaan-0030": ("ciri", "garis = sisi - 2", lambda d: d["garis"] - SIDES[d["bentuk"]]),
    "tiu-figural-ketidaksamaan-0031": ("ciri", "pola sama setelah diputar/dicermin",
                                       lambda g: min(geom(g, n) for n in GEOM_NAMES)),
    "tiu-figural-ketidaksamaan-0032": ("ciri", "titik - garis", lambda d: d["titik"] - d["garis"]),
    "tiu-figural-ketidaksamaan-0033": ("ciri", "tepi tengah kosong", lambda g: all(g[r][c] == "." for r, c in EDGES)),
    "tiu-figural-ketidaksamaan-0034": ("ciri", "simetris diagonal kanan atas-kiri bawah", lambda g: geom(g, "atr") == g),
    "tiu-figural-ketidaksamaan-0035": ("ciri", "titik = 2 x garis", lambda d: d["titik"] == 2 * d["garis"]),
    "tiu-figural-ketidaksamaan-0036": ("ciri", "simetris atas-bawah (garis ikut dicermin)", lambda g: geom(g, "mh") == g),
    "tiu-figural-ketidaksamaan-0037": ("ciri", "simetri putar 90 derajat", lambda g: geom(g, "r90") == g),
    "tiu-figural-ketidaksamaan-0038": ("ciri", "titik genap <-> isi hitam",
                                       lambda d: (d["titik"] % 2 == 0) == (d["isi"] == "hitam")),
    "tiu-figural-ketidaksamaan-0039": ("ciri", "pola sama setelah diputar/dicermin (garis ikut berubah)",
                                       lambda g: min(geom(g, n) for n in GEOM_NAMES)),
    "tiu-figural-ketidaksamaan-0040": ("ciri", "sisi genap <-> panah kanan",
                                       lambda d: (SIDES[d["bentuk"]] % 2 == 0) == (d["panah"] == DIRS["kanan"])),
    # ---------------- serial ----------------
    "tiu-figural-serial-0026": ("jejak", {"#": ("geser", [(0, 0)], 0, 1), "o": ("geser", [(1, 0)], 0, 1),
                                          "x": ("geser", [(2, 0)], 0, 1)}),
    "tiu-figural-serial-0027": ("jejak", {"^": ("tepi", 5, -1, 0), "#": ("tetap", [CENTER])}),
    "tiu-figural-serial-0028": ("jejak", {"x": ("busur", 7, 1, -1, 1)}),
    "tiu-figural-serial-0029": ("jejak", {"o": ("tepi", 1, 1, 0), "x": ("tepi", 2, 1, 0), "#": ("tetap", [CENTER])}),
    "tiu-figural-serial-0030": ("deret", {"bentuk": ("tetap", "layang-layang"), "isi": ("tetap", "hitam"),
                                          "rotasi": ("putar", 0, 45, 0)}),
    "tiu-figural-serial-0031": ("deret", {"bentuk": ("tetap", "segienam"), "isi": ("tetap", "hitam"),
                                          "ukuran": ("tetap", "besar"), "garis": ("aritmetika", 5, -1, 0)}),
    "tiu-figural-serial-0032": ("deret", {"bentuk": ("tetap", "segitujuh"), "isi": ("siklus", ["putih", "abu", "hitam"]),
                                          "titik": ("tetap", 3)}),
    "tiu-figural-serial-0033": ("ulang", "r90 #<>o"),
    "tiu-figural-serial-0034": ("jejak", {"x": ("tepi", 1, 2, 0), "^": ("tepi", 6, -1, 0), "o": ("tetap", [CENTER])}),
    "tiu-figural-serial-0035": ("jejak", {"#": ("busur", 1, 1, 1, 1)}),
    "tiu-figural-serial-0036": ("jejak", {"#": ("geser", [(0, 0)], 1, 1), "o": ("tepi", 4, 1, 0)}),
    "tiu-figural-serial-0037": ("seling", "r90", "mv"),
    "tiu-figural-serial-0038": ("jejak", {"o": ("busur", 1, 6, 1, -1), "x": ("kedip", [CENTER], True)}),
    "tiu-figural-serial-0039": ("deret", {"bentuk": ("sisi", 3, 1), "titik": ("aritmetika", 8, -2, 0)}),
    "tiu-figural-serial-0040": ("deret", {"bentuk": ("tetap", "segitiga"), "isi": ("siklus", ["hitam", "abu"]),
                                          "rotasi": ("putar", 0, -45, 0)}),
    "tiu-figural-serial-0041": ("deret", {"bentuk": ("tetap", "segidelapan"), "isi": ("tetap", "abu"),
                                          "titik": ("aritmetika", 2, 2, 0), "panah": ("putar", 270, -90, 0)}),
    "tiu-figural-serial-0042": ("deret", {"bentuk": ("tetap", "segitiga"), "panah": ("siklus", [270, 90]),
                                          "ukuran": ("siklus", ["besar", "sedang", "kecil"])}),
    "tiu-figural-serial-0043": ("deret", {"bentuk": ("tetap", "trapesium"), "rotasi": ("putar", 0, 90, 0),
                                          "titik": ("kali", 1, 2)}),
    "tiu-figural-serial-0044": ("deret", {"bentuk": ("sisi", 8, -1), "isi": ("tetap", "putih"),
                                          "garis": ("ikut-sisi", -1)}),
    "tiu-figural-serial-0045": ("deret", {"bentuk": ("tetap", "belah ketupat"), "rotasi": ("putar", 0, 45, 0),
                                          "panah": ("putar", 90, -45, 0)}),
    "tiu-figural-serial-0046": ("jejak", {"o": ("tepi", 1, -1, -1), "#": ("geser", [(1, 1)], 0, 1)}),
    "tiu-figural-serial-0047": ("ulang", "p1 o<>x"),
    "tiu-figural-serial-0048": ("jejak", {"#": ("siklus", [[(0, 0)], [(2, 2)], [(0, 2)]]), "o": ("tepi", 6, 3, 0)}),
    "tiu-figural-serial-0049": ("deret", {"bentuk": ("siklus", ["segitiga", "persegi"]), "isi": ("tetap", "abu"),
                                          "titik": ("fib", 1, 2)}),
    "tiu-figural-serial-0050": ("deret", {"bentuk": ("tetap", "trapesium"), "isi": ("siklus", ["hitam", "putih"]),
                                          "rotasi": ("putar", 0, 45, 45)}),
}


def check_rule(q, notation, figs, opts, key):
    """(b) Terapkan aturan tertulis; kembalikan uraian singkat atau AssertionError."""
    spec = RULES.get(q["id"])
    assert spec, "aturan soal tidak ada di tabel RULES"
    vis = lambda f: visual(f, notation)  # noqa: E731
    tag = q["tag"]
    if tag == "analogi_gambar":
        if spec[0] == "grid":
            assert notation == "grid", "aturan grid untuk soal bentuk"
            g2 = apply_dsl(figs[1], spec[1])
            ans = apply_dsl(figs[3], spec[1])
        else:
            assert notation == "bentuk", "aturan bentuk untuk soal grid"
            g2 = apply_bentuk_rule(figs[1], spec[1])
            ans = apply_bentuk_rule(figs[3], spec[1])
        assert g2 is not None and vis(g2) == vis(figs[2]), f"aturan({spec[1]}) pada Gambar 1 tidak menghasilkan Gambar 2"
        assert ans is not None and vis(ans) == vis(opts[key]), f"aturan({spec[1]}) pada Gambar 3 tidak sama dengan kunci"
        return f"aturan {spec[1]}"
    if tag == "serial":
        if spec[0] == "deret":
            assert notation == "bentuk"
            fr = frames_bentuk(spec[1])
        else:
            assert notation == "grid"
            fr = frames_grid(spec, figs[1])
        for i in range(4):
            assert vis(fr[i]) == vis(figs[i + 1]), f"aturan tidak menghasilkan Gambar {i + 1}"
        assert vis(fr[4]) == vis(opts[key]), "Gambar 5 hasil aturan tidak sama dengan kunci"
        return f"aturan {spec[0]}"
    if tag == "ketidaksamaan":
        vals = [repr(spec[2](o)) for o in opts]
        others = {v for i, v in enumerate(vals) if i != key}
        assert len(others) == 1 and vals[key] not in others, f"ciri '{spec[1]}' tidak memisahkan kunci: {vals}"
        return f"ciri {spec[1]}"
    raise AssertionError(f"tag tidak dikenal {tag}")


# =====================================================================
# Uji mandiri transformasi
# =====================================================================
def self_test():
    L = ("#..", "#..", "##.")
    assert geom(L, "r90") == ("###", "#..", "..."), "r90 salah"
    assert geom(L, "r270") == ("...", "..#", "###"), "r270 salah"
    assert geom(("###", "#..", "..."), "mh") == ("...", "#..", "###"), "cermin atas-bawah salah"
    assert geom(("#o.", "...", "..."), "mv") == (".o#", "...", "..."), "cermin kiri-kanan salah"
    assert geom(("/..", "...", "..."), "r90") == ("..\\", "...", "..."), "garis tidak ikut berputar"
    assert geom(("/..", "...", "..."), "mv") == ("..\\", "...", "..."), "garis tidak ikut dicermin"
    assert geom(("/..", "...", "..."), "r180") == ("...", "...", "../"), "r180 garis salah"
    g = ("#o.", "x..", "..#")
    assert geom(g, "p2") == geom(g, "r90"), "geser tepi 2 sel harus sama dengan putar 90 untuk simbol tanpa arah"
    assert geom(("#..", "...", "..."), "p1") == (".#.", "...", "..."), "geser tepi salah arah"
    assert geom(("#o.", "...", "..x"), "k1") == (".#o", "...", "x.."), "geser kolom salah"
    assert geom(("#o.", "...", "..x"), "b1") == ("..x", "#o.", "..."), "geser baris salah"
    assert apply_dsl(("#o.", "...", "..x"), "k-1") == ("o.#", "...", ".x."), "geser kolom negatif salah"
    assert geom(("^..", "...", "..."), "r90") is None and geom(("^..", "...", "..."), "mv") == ("..^", "...", "...")
    assert geom(("^..", "...", "..."), "p1") == (".^.", "...", "...")
    assert geom_b({"bentuk": "segitiga", "panah": DIRS["kanan-atas"]}, 90, None)["panah"] == DIRS["kanan-bawah"]
    assert geom_b({"bentuk": "segitiga", "panah": DIRS["kanan-atas"]}, 0, "h")["panah"] == DIRS["kanan-bawah"]
    assert visual({"bentuk": "persegi", "rotasi": 90}, "bentuk") == visual({"bentuk": "persegi"}, "bentuk")
    assert visual({"bentuk": "segienam", "rotasi": 180}, "bentuk") == visual({"bentuk": "segienam", "rotasi": 0}, "bentuk")
    assert visual({"bentuk": "segitiga", "rotasi": 45}, "bentuk") != visual({"bentuk": "segitiga"}, "bentuk")
    for bad in ("bentuk=persegi panjang", "bentuk=persegi; warna=hitam", "bentuk=persegi; isi=merah",
                "bentuk=persegi; panah=utara", "ab.\n...\n...", "bentuk=segitiga; rotasi=30"):
        try:
            kt_figure(bad)
        except ValueError:
            continue
        raise AssertionError(f"notasi tak dikenal lolos: {bad!r}")


# =====================================================================
# Pemeriksaan per soal
# =====================================================================
QUESTION = {"analogi_gambar": "Gambar pengganti tanda ? adalah ...", "serial": "Gambar 5 adalah ..."}
INTRO = {"analogi_gambar": "Gambar 1 : Gambar 2 = Gambar 3 : ?", "serial": "Lanjutkan barisan gambar berikut."}


def check_question(q):
    tag = q["tag"]
    notation, kfigs, intro, question = kt_stem(q["stem"])
    parse = parse_grid if notation == "grid" else parse_bentuk
    # gambar di stem: dibaca lagi dengan format ketat (urutan kunci, pemisah)
    if notation == "grid":
        found = re.findall(r"Gambar (\d+):\n([^\n]{3}\n[^\n]{3}\n[^\n]{3})", q["stem"])
    else:
        found = re.findall(r"Gambar (\d+): ([^\n]+)", q["stem"])
    figs = {int(n): parse(t) for n, t in found}
    assert len(figs) == len(kfigs) == len(found), "jumlah gambar di stem berbeda antara parser aplikasi dan parser ketat"
    assert all(k[0] == notation for _, k in kfigs), "jenis gambar tidak sama dengan penanda notasi"
    want = {"analogi_gambar": [1, 2, 3], "serial": [1, 2, 3, 4], "ketidaksamaan": []}[tag]
    assert [n for n, _ in kfigs] == want, f"gambar bernomor harus {want}, dapat {[n for n, _ in kfigs]}"
    if tag in INTRO:
        assert intro == INTRO[tag] and question == QUESTION[tag], f"tata letak stem berbeda dari batch 1: {intro!r} / {question!r}"
    else:
        assert intro.endswith("Gambar yang berbeda adalah ...") and not question, "stem ketidaksamaan tidak baku"
    for o in q["options"]:
        assert kt_figure(o["text"])[0] == notation, "opsi tidak sejenis dengan notasi stem"
    opts = [parse(o["text"]) for o in q["options"]]
    key = [o["score"] for o in q["options"]].index(5)
    vis = [visual(o, notation) for o in opts]
    assert len(set(vis)) == 5, "ada dua opsi yang secara visual sama"
    if notation == "bentuk":
        shapes = [list(o) for o in opts] + [list(f) for f in figs.values()]
        assert all(s == shapes[0] for s in shapes), "kunci atribut tidak seragam dalam satu soal"
    if tag == "analogi_gambar":
        assert visual(figs[1], notation) != visual(figs[2], notation), "Gambar 1 sama dengan Gambar 2"
    # (b) aturan tertulis
    rule_why = check_rule(q, notation, figs, opts, key)
    # solver mandiri: tidak ada tafsiran lain yang membenarkan pengecoh
    copts = [o if notation == "grid" else canon_b(o) for o in opts]
    if tag == "analogi_gambar":
        solve = solve_analogi_grid if notation == "grid" else solve_analogi_bentuk
        preds = solve(figs[1], figs[2], figs[3])
        hits = [i for i, c in enumerate(copts) if c in preds]
        flags = None
    elif tag == "serial":
        fr = [figs[i] for i in (1, 2, 3, 4)]
        preds = solve_serial_grid(fr) if notation == "grid" else solve_serial_bentuk(fr)
        hits = [i for i, c in enumerate(copts) if c in preds]
        flags = None
    else:
        feats = [grid_features(o) if notation == "grid" else bentuk_features(o) for o in opts]
        flags = odd_one_flags(feats, deps=notation == "bentuk")
        hits = sorted(flags)
    letters = "ABCDE"
    assert hits == [key], (f"solver: opsi yang lolos tafsiran = {[letters[i] for i in hits]}, kunci = {letters[key]}"
                           + (f"; ciri: { {letters[i]: v for i, v in flags.items()} }" if flags is not None else ""))
    mk = re.search(r"Jawabannya ([A-E])\.", q["explanation"])
    assert mk and mk.group(1) == letters[key], "pembahasan tidak menyebut 'Jawabannya <kunci>.' yang sama"
    return notation, rule_why


def main():
    self_test()
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("tiu-figural-2.json")
    data = json.loads(path.read_text(encoding="utf-8"))
    # Soal ketidaksamaan dipindah ke arsip-2024 (tidak diujikan sejak KepmenPANRB 674/2026); tetap ikut dicek dari sana.
    data += [q for q in json.loads((path.parent / "arsip-2024" / "tiu-ketidaksamaan.json").read_text(encoding="utf-8")) if int(q["id"][-4:]) >= 21]
    errors, per_tag, per_note = [], Counter(), Counter()
    ids = [q.get("id") for q in data]
    extra = set(RULES) - set(ids)
    if extra:
        errors.append(f"RULES memuat id yang tidak ada di file: {sorted(extra)}")
    for q in data:
        try:
            notation, why = check_question(q)
        except (AssertionError, ValueError) as e:
            errors.append(f"{q.get('id')}: {e}")
            continue
        per_tag[q["tag"]] += 1
        per_note[notation] += 1
        print(f"{q['id']}: lolos [{notation}] {why[:80]}")
    print(f"\nlolos per tag: {dict(per_tag)}; per notasi: {dict(per_note)}")
    if errors:
        print("\n".join(errors))
        print(f"\nGAGAL: {len(errors)} soal")
        sys.exit(1)
    print(f"\nOK: {len(data)} soal; notasi terbaca seperti di aplikasi, aturan tertulis menghasilkan kunci, "
          "lima opsi berbeda secara visual, dan tidak ada tafsiran lain yang mengenai pengecoh")


if __name__ == "__main__":
    main()
