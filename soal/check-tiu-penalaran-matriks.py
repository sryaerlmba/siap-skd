"""Cek kunci tiu-penalaran-matriks.json (TIU figural, penalaran matriks, kisi-kisi 2026).

Tiga lapis pemeriksaan untuk setiap soal:
(a) Parser setara aplikasi. Stem dibaca seperti `parseFiguralStem` di Figure.kt (penanda `[matriks]`),
    setiap gambar dan opsi seperti `Figure.parse`. Bedanya, di sini ketat: aplikasi diam-diam memakai
    nilai bawaan untuk kunci/nilai yang tidak ia kenali dan MELEWATI gambar yang gagal dibaca, padahal
    MatrixView menaruh gambar ke-k di sel ke-k. Jadi skrip gagal untuk notasi apa pun yang tidak benar-benar
    digambar, dan stem wajib berisi tepat Gambar 1 sampai 8 berurutan, semuanya grid atau semuanya bentuk,
    dengan kalimat pembuka dan pertanyaan persis seperti SCHEMA.md.
(b) Aturan tiap soal ditulis di tabel RULES sebagai daftar kendala (arah, jenis, argumen). Mesin aturan
    menurunkan sel ke-9 dari Gambar 1-8, menyusun gambarnya, lalu memeriksa bahwa matriks lengkap
    memenuhi SEMUA kendala (jadi kedelapan sel konsisten dengan aturan) dan sel ke-9 sama dengan opsi
    berskor 5. Setiap langkah aturan harus tampak: tidak boleh ada langkah yang hilang karena simetri.
(c) Setiap pengecoh, bila diletakkan di sel ke-9, harus melanggar minimal satu kendala, dan kelima opsi
    harus berbeda secara visual (nilai bawaan diisi, rotasi dinormalkan menurut simetri putar bangun).
    Ditambah pemecah mandiri: pustaka tafsiran umum (langkah baris/kolom, dua langkah, fungsi per sel,
    sebaran, deret, jumlah, selisih, total, diagonal, pengulangan, per simbol, per atribut) yang cocok
    dengan Gambar 1-8 tidak boleh mengenai pengecoh mana pun.

Jenis kendala (kolom pertama 'baris', 'kolom', atau 'semua'):
  langkah T        grid: sel berikutnya = T(sel sebelumnya); T memakai bahasa aturan apply_dsl
  gabung op        grid per sel: atau (gabungan), xor (selisih simetris), kurang, dan (irisan),
                   jumlah (o + o = #)
  sama a           atribut a tetap di sepanjang baris/kolom
  latin a          tiap baris/kolom memuat tiga nilai a yang sama, masing-masing tepat sekali
  deret a d        a bertambah d tiap langkah; d boleh pasangan (d1, d2) untuk langkah pertama/kedua
  hitung a op      sel ketiga = op(sel pertama, sel kedua); op jumlah/selisih (angka) atau
                   atau/xor/kurang/dan (himpunan posisi)
  total a k        jumlah a di tiap baris/kolom = k
  geser a T        himpunan posisi a dipindah dengan T tiap langkah
  tetap a          a sama di kesembilan sel
  urut s nama      sel berisi simbol s di n posisi pertama urutan isi `nama` (s None = simbol sel itu)
  relasi a b k     a = b + k di setiap sel (b = 'sisi', jumlah sisi bangun)
  rumus a f teks   a = f(baris, kolom), baris dan kolom dihitung dari 0

Pemakaian: python check-tiu-penalaran-matriks.py [file.json]
"""
import json
import re
import sys
from collections import Counter
from itertools import product
from pathlib import Path

# =====================================================================
# (a) Parser setara Figure.kt
# =====================================================================
KT_GRID_ROW = re.compile(r"^[.#ox/\\^]{3}$")          # Figure.gridRow
KT_HEADER = re.compile(r"^Gambar (\d+):\s*(.*)$")      # figureHeader
KT_STEM = re.compile(r"^\[(grid|bentuk|matriks)]\s*")  # parseFiguralStem
INTRO = "Pilih gambar yang tepat untuk mengisi tanda ? pada matriks berikut."
QUESTION = "Gambar yang tepat untuk mengisi tanda ? adalah ..."
KEYS = ["bentuk", "isi", "rotasi", "titik", "panah", "ukuran", "garis"]
# Bentuk yang punya cabang gambar sendiri di drawShape; nama lain jatuh ke persegi.
DRAWN = {"lingkaran", "persegi", "segitiga", "segilima", "segienam", "segitujuh", "segidelapan",
         "belah ketupat", "trapesium", "layang-layang"}
ISI = ["putih", "abu", "hitam"]                        # cabang warna di drawShape
UKURAN = ["kecil", "sedang", "besar"]                  # cabang skala di drawShape
DIRS = {"atas": 0, "kanan-atas": 45, "kanan": 90, "kanan-bawah": 135, "bawah": 180,
        "kiri-bawah": 225, "kiri": 270, "kiri-atas": 315}   # cabang arah panah (derajat searah jarum jam dari atas)
DIR_NAME = {v: k for k, v in DIRS.items()}
DEFAULTS = {"isi": "putih", "rotasi": 0, "titik": 0, "panah": None, "ukuran": "sedang", "garis": 0}
SIDES = {"lingkaran": 0, "segitiga": 3, "persegi": 4, "belah ketupat": 4, "trapesium": 4,
         "layang-layang": 4, "segilima": 5, "segienam": 6, "segitujuh": 7, "segidelapan": 8}
NAME_BY_SIDES = {3: "segitiga", 4: "persegi", 5: "segilima", 6: "segienam", 7: "segitujuh", 8: "segidelapan"}
# sudut simetri putar sesuai gambar di drawShape (0 = tidak bisa diputar, 360 = tidak simetris)
SYM = {"lingkaran": 0, "segitiga": 120, "persegi": 90, "belah ketupat": 180, "trapesium": 360,
       "layang-layang": 360, "segilima": 72, "segienam": 60, "segitujuh": 360, "segidelapan": 45}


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
    """Meniru parseFiguralStem: (penanda, [(nomor, (jenis, gambar), teks)], intro, pertanyaan).
    Gagal jika ada gambar yang tak terbaca (aplikasi akan melewatinya dan sel matriks bergeser)."""
    m = KT_STEM.match(stem)
    if not m:
        raise ValueError("stem tidak diawali [grid], [bentuk], atau [matriks]")
    body = stem[m.end():].splitlines()
    figs, intro, tail = [], [], []
    i = 0
    while i < len(body):
        line = body[i].strip()
        h = KT_HEADER.search(line)
        if h:
            inline = h.group(2).strip()
            if inline:
                figs.append((int(h.group(1)), kt_figure(inline), inline))
                i += 1
            else:
                text = "\n".join(r.strip() for r in body[i + 1:i + 4])
                figs.append((int(h.group(1)), kt_figure(text), text))
                i += 4
        else:
            (tail if figs else intro).append(line)
            i += 1
    return m.group(1), figs, " ".join(intro).strip(), " ".join(tail).strip()


def render_stem(kind, texts):
    """Bentuk baku stem [matriks] (SCHEMA.md); stem di file harus sama persis."""
    parts = ["[matriks] " + INTRO]
    for n, t in enumerate(texts, 1):
        parts.append(f"Gambar {n}:\n{t}" if kind == "grid" else f"Gambar {n}: {t}")
    parts.append(QUESTION)
    return "\n".join(parts)


def parse_bentuk(text):
    """Format ketat: 'k=v; k=v' dengan urutan KEYS dan pemisah '; '. Panah jadi derajat."""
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
    if d.get("titik", 0) > 12 or d.get("garis", 0) > 6:
        raise ValueError(f"titik/garis terlalu banyak untuk dihitung di layar: {text!r}")
    return d


def parse_grid(text):
    kind, rows = kt_figure(text)
    if kind != "grid":
        raise ValueError(f"bukan notasi grid: {text!r}")
    return rows


def canon_rot(bentuk, r):
    s = SYM[bentuk]
    return r % s if s else 0


def visual(fig, notation):
    """(c) Bentuk tampilan: nilai bawaan diisi dan rotasi dinormalkan menurut simetri bangun."""
    if notation == "grid":
        return fig
    full = dict(DEFAULTS)
    full.update(fig)
    full["rotasi"] = canon_rot(full["bentuk"], full["rotasi"])
    return tuple((k, full.get(k)) for k in KEYS)


# =====================================================================
# Grid 3x3: transformasi (sama dengan check-tiu-figural-2.py)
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
ALL = [(r, c) for r in range(3) for c in range(3)]


def _move_map(name):
    """p<k>: geser k sel searah jarum jam di tepi (pusat diam); k<k>: geser k kolom ke kanan;
    b<k>: geser k baris ke bawah; keduanya melingkar. Simbol tidak berputar."""
    kind, k = name[0], int(name[1:])
    m = {}
    for r, c in ALL:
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


def op_replace(a, b):
    return lambda g: tuple(r.replace(a, b) for r in g)


def op_swap(a, b):
    t = str.maketrans(a + b, b + a)
    return lambda g: tuple(r.translate(t) for r in g)


def op_center(s):
    return lambda g: (g[0], g[1][0] + s + g[1][2], g[2])


def apply_dsl(g, rule):
    """Aturan grid tertulis, token dipisah spasi: r90 r180 r270 mv mh tr atr, p1..p7 / p-1 (geser tepi),
    k1 k-1 (geser kolom), b1 b-1 (geser baris), 'a>b' ganti, 'a<>b' tukar, 'pusat=s'."""
    for tok in rule.split():
        if g is None:
            return None
        m = re.fullmatch(r"([pkb])(-?\d)", tok)
        if m:
            mod = 8 if m.group(1) == "p" else 3
            g = geom(g, f"{m.group(1)}{int(m.group(2)) % mod}") if int(m.group(2)) % mod else g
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
        else:
            raise ValueError(f"token aturan tidak dikenal {tok!r}")
    return g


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
GRID_RULES = [(f"{gn} + {on}", gn, op) for gn in TRANSFORMS for on, op in OPS]


def apply_rule(rule, g):
    t = geom(g, rule[1])
    return None if t is None else rule[2](t)


def cells(g, s):
    return frozenset((r, c) for r, c in ALL if g[r][c] == s)


def make_grid(parts):
    """{simbol: himpunan posisi} -> grid; None jika dua simbol bertumpuk."""
    out = [["."] * 3 for _ in range(3)]
    for s, P in parts.items():
        for r, c in P:
            if out[r][c] != ".":
                return None
            out[r][c] = s
    return tuple("".join(r) for r in out)


def move_pos(P, T):
    return cells(apply_dsl(make_grid({"#": P}), T), "#")


def overlay(op, g, h):
    """Tumpuk dua grid sel demi sel. atau: sel terisi di salah satu/keduanya tetap terisi;
    xor: terisi di tepat satu gambar tetap, terisi di keduanya jadi kosong; kurang: isi gambar pertama
    hilang di sel yang terisi pada gambar kedua; dan: hanya sel yang terisi di keduanya;
    jumlah: o + kosong = o, o + o = #."""
    out = []
    for r in range(3):
        row = ""
        for c in range(3):
            a, b = g[r][c], h[r][c]
            if op == "atau":
                if a != "." and b != "." and a != b:
                    return None
                ch = a if a != "." else b
            elif op == "xor":
                ch = "." if (a != ".") == (b != ".") else (a if a != "." else b)
            elif op == "kurang":
                ch = a if b == "." else "."
            elif op == "dan":
                if a != "." and b != "." and a != b:
                    return None
                ch = a if (a != "." and b != ".") else "."
            elif op == "jumlah":
                if a not in "o." or b not in "o.":
                    return None
                ch = ".o#"[(a == "o") + (b == "o")]
            else:
                raise ValueError(op)
            row += ch
        out.append(row)
    return tuple(out)


SETOPS = {"atau": lambda a, b: a | b, "xor": lambda a, b: a ^ b, "kurang": lambda a, b: a - b,
          "dan": lambda a, b: a & b}
ORDERS = {
    "baca": [(r, c) for r in range(3) for c in range(3)],          # kiri ke kanan, atas ke bawah
    "tepi-searah": PER,                                            # tepi searah jarum jam dari kiri atas
    "tepi-berlawanan": [PER[0]] + PER[:0:-1],                      # tepi berlawanan arah dari kiri atas
    "kolom": [(r, c) for c in range(3) for r in range(3)],         # atas ke bawah, kiri ke kanan
}


# =====================================================================
# (b) Mesin aturan
# =====================================================================
ROWS = [(0, 1, 2), (3, 4, 5), (6, 7, 8)]
COLS = [(0, 3, 6), (1, 4, 7), (2, 5, 8)]
POS = {i: (i // 3, i % 3) for i in range(9)}


def attr(m, a, kind, raw=False):
    """Nilai atribut a pada satu sel. Untuk bentuk, rotasi dinormalkan menurut simetri (kecuali raw)."""
    if kind == "grid":
        s = "".join(m)
        if a == "pola":
            return m
        if a == "simbol":
            return "".join(sorted(set(s) - {"."}))
        if a == "posisi":
            return frozenset((r, c) for r, c in ALL if m[r][c] != ".")
        if a.startswith("posisi:"):
            return cells(m, a[7:])
        if a == "jumlah":
            return 9 - s.count(".")
        if a == "pusat":
            return m[1][1]
        if a == "tepi":
            return (m[0], m[1][0] + "." + m[1][2], m[2])
        raise ValueError(f"atribut grid tidak dikenal {a!r}")
    if a == "sisi":
        return SIDES[m["bentuk"]]
    if a in ("titik-sisi", "garis-sisi"):
        return m[a.split("-")[0]] - SIDES[m["bentuk"]]
    v = m[a]
    if a == "rotasi" and not raw:
        return canon_rot(m["bentuk"], v)
    return v


def step(a, v, d):
    if v is None:
        return None
    if a in ("rotasi", "panah"):
        return (v + d) % 360
    if a in ("isi", "ukuran"):
        order = ISI if a == "isi" else UKURAN
        i = order.index(v) + d
        return order[i] if 0 <= i < 3 else None
    if a == "bentuk":
        return NAME_BY_SIDES.get(SIDES[v] + d) if SIDES[v] else None
    out = v + d
    return out if out >= 0 or a.endswith("-sisi") else None


def same_as(a, value, target, kind):
    """Apakah nilai mentah `value` tampak sama dengan atribut a pada sel target."""
    if kind == "bentuk" and a == "rotasi":
        return value is not None and canon_rot(target["bentuk"], value) == attr(target, a, kind)
    return value == attr(target, a, kind)


def calc(op, x, y):
    if op in SETOPS:
        return SETOPS[op](x, y)
    if op == "jumlah":
        return x + y
    if op == "selisih":
        return abs(x - y)
    raise ValueError(op)


def steps_of(d):
    return d if isinstance(d, tuple) else (d, d)


def rule_name(rule):
    arah, jenis, *args = rule
    if jenis == "rumus":
        return f"{arah} {jenis} {args[0]} = {args[2]}"
    return " ".join(str(x) for x in (arah, jenis, *args) if x is not None)


def holds(rule, M, kind):
    """Kendala berlaku pada matriks lengkap M (9 sel)?"""
    arah, jenis, *args = rule
    A = lambda m, a: attr(m, a, kind)  # noqa: E731
    if arah == "semua":
        if jenis == "tetap":
            return len({A(m, args[0]) for m in M}) == 1
        if jenis == "urut":
            sym, order = args[0], ORDERS[args[1]]
            for m in M:
                s = attr(m, "simbol", kind)
                if len(s) != 1 or (sym and s != sym):
                    return False
                n = attr(m, "jumlah", kind)
                if n > len(order) or attr(m, "posisi", kind) != frozenset(order[:n]):
                    return False
            return True
        if jenis == "relasi":
            a, base, off = args
            return all(A(m, a) == A(m, base) + off for m in M)
        if jenis == "rumus":
            a, f, _ = args
            return all(A(M[i], a) == f(*POS[i]) for i in range(9))
        raise ValueError(f"kendala tidak dikenal {rule}")
    lines = ROWS if arah == "baris" else COLS
    sets = []
    for x, y, z in lines:
        p, q, r = M[x], M[y], M[z]
        if jenis == "langkah":
            ok = apply_dsl(p, args[0]) == q and apply_dsl(q, args[0]) == r
        elif jenis == "gabung":
            ok = overlay(args[0], p, q) == r
        elif jenis == "sama":
            ok = A(p, args[0]) == A(q, args[0]) == A(r, args[0])
        elif jenis == "latin":
            vals = {A(p, args[0]), A(q, args[0]), A(r, args[0])}
            ok = len(vals) == 3
            sets.append(frozenset(vals))
        elif jenis == "deret":
            a, (d1, d2) = args[0], steps_of(args[1])
            ok = (same_as(a, step(a, attr(p, a, kind, True), d1), q, kind)
                  and same_as(a, step(a, attr(q, a, kind, True), d2), r, kind))
        elif jenis == "hitung":
            a, op = args
            ok = calc(op, A(p, a), A(q, a)) == A(r, a)
        elif jenis == "total":
            a, k = args
            ok = A(p, a) + A(q, a) + A(r, a) == k
        elif jenis == "geser":
            a, T = args
            ok = move_pos(A(p, a), T) == A(q, a) and move_pos(A(q, a), T) == A(r, a)
        else:
            raise ValueError(f"kendala tidak dikenal {rule}")
        if not ok:
            return False
    return not sets or len(set(sets)) == 1


def solve(rule, M, kind):
    """Nilai sel ke-9 yang ditentukan kendala ini (dari Gambar 1-8 saja): {atribut: nilai mentah}."""
    arah, jenis, *args = rule
    if arah == "semua":
        if jenis == "tetap":
            return {args[0]: attr(M[0], args[0], kind, True)}
        if jenis == "rumus":
            return {args[0]: args[1](2, 2)}
        return {}
    x, y = (6, 7) if arah == "baris" else (2, 5)
    p, q = M[x], M[y]
    line1 = ROWS[0] if arah == "baris" else COLS[0]
    if jenis == "langkah":
        return {"pola": apply_dsl(q, args[0])}
    if jenis == "gabung":
        return {"pola": overlay(args[0], p, q)}
    a = args[0]
    if jenis == "sama":
        return {a: attr(q, a, kind, True)}
    if jenis == "latin":
        missing = [i for i in line1 if attr(M[i], a, kind) not in (attr(p, a, kind), attr(q, a, kind))]
        assert len(missing) == 1, f"kendala {rule_name(rule)} tidak menyisakan tepat satu nilai"
        return {a: attr(M[missing[0]], a, kind, True)}
    if jenis == "deret":
        return {a: step(a, attr(q, a, kind, True), steps_of(args[1])[1])}
    if jenis == "hitung":
        return {a: calc(args[1], attr(p, a, kind), attr(q, a, kind))}
    if jenis == "total":
        return {a: args[1] - attr(p, a, kind) - attr(q, a, kind)}
    if jenis == "geser":
        return {a: move_pos(attr(q, a, kind), args[1])}
    raise ValueError(f"kendala tidak dikenal {rule}")


def build_cell9(rules, M8, kind, keys):
    """Gabungkan semua penentuan menjadi satu gambar sel ke-9; gagal jika bertentangan atau kurang."""
    det = {}
    for rule in rules:
        for k, v in solve(rule, M8, kind).items():
            assert v is not None, f"kendala {rule_name(rule)} tidak bisa diterapkan pada baris/kolom ketiga"
            if k in det:
                assert det[k] == v, f"kendala bertentangan untuk {k}: {det[k]!r} vs {v!r}"
            det[k] = v
    if kind == "grid":
        cands = []
        if "pola" in det:
            cands.append(det["pola"])
        if "simbol" in det and "posisi" in det:
            assert len(det["simbol"]) == 1, "simbol sel ke-9 tidak tunggal"
            cands.append(make_grid({det["simbol"]: det["posisi"]}))
        if "tepi" in det and "pusat" in det:
            t = det["tepi"]
            cands.append((t[0], t[1][0] + det["pusat"] + t[1][2], t[2]))
        for rule in rules:
            if rule[1] == "urut" and "jumlah" in det:
                sym = rule[2] or det.get("simbol")
                assert sym, "urut tanpa simbol"
                cands.append(make_grid({sym: frozenset(ORDERS[rule[3]][:det["jumlah"]])}))
        syms = sorted(set("".join("".join(m) for m in M8)) - {"."})
        if all(f"posisi:{s}" in det for s in syms):
            cands.append(make_grid({s: det[f"posisi:{s}"] for s in syms}))
        assert cands, f"aturan tidak cukup untuk menyusun sel ke-9 (yang ditentukan: {sorted(det)})"
        assert all(c == cands[0] for c in cands) and cands[0] is not None, f"susunan sel ke-9 bertentangan: {cands}"
        return cands[0]
    d = {k: det[k] for k in keys if k in det}
    for rule in rules:
        if rule[1] == "relasi" and "bentuk" in d:
            d[rule[2]] = SIDES[d["bentuk"]] + rule[4]
    for a in ("titik", "garis"):
        if f"{a}-sisi" in det and "bentuk" in d:
            v = SIDES[d["bentuk"]] + det[f"{a}-sisi"]
            assert d.setdefault(a, v) == v, f"{a} bertentangan"
    missing = [k for k in keys if k not in d]
    assert not missing, f"aturan tidak menentukan atribut {missing} sel ke-9"
    return {k: d[k] for k in KEYS if k in d}


def invisible_steps(rules, M, kind):
    """Langkah aturan yang tidak tampak (misalnya putaran yang hilang karena simetri bangun)."""
    bad = []
    for rule in rules:
        arah, jenis, *args = rule
        if arah == "semua":
            continue
        lines = ROWS if arah == "baris" else COLS
        for x, y, z in lines:
            if jenis == "langkah" and (M[x] == M[y] or M[y] == M[z]):
                bad.append(f"{rule_name(rule)}: ada langkah yang tidak mengubah gambar")
            if jenis == "geser" and (attr(M[x], args[0], kind) == attr(M[y], args[0], kind)):
                bad.append(f"{rule_name(rule)}: posisi tidak berubah")
            if jenis == "deret":
                d1, d2 = steps_of(args[1])
                for (u, v), d in (((x, y), d1), ((y, z), d2)):
                    if d and attr(M[u], args[0], kind) == attr(M[v], args[0], kind):
                        bad.append(f"{rule_name(rule)}: langkah dari sel {u + 1} ke {v + 1} tidak tampak")
    return sorted(set(bad))


# =====================================================================
# (c) Pemecah mandiri: tafsiran umum yang cocok dengan Gambar 1-8
# =====================================================================
R2, C2 = [(0, 1, 2), (3, 4, 5)], [(0, 3, 6), (1, 4, 7)]
DIRECTIONS = ((R2, (6, 7), "baris"), (C2, (2, 5), "kolom"))


def cat_interp(v, skip=()):
    """Tafsiran kategorikal satu atribut (v = nilai Gambar 1-8): tetap, sama per baris/kolom, sebaran,
    pengulangan sel di dalam garis, garis ketiga mengulang garis lain, diagonal. Arah di `skip` dilewati
    (tidak ada bukti di dua garis lengkapnya)."""
    out = {}

    def add(val, why):
        out.setdefault(val, why)

    if len(set(v)) == 1:
        add(v[0], "tetap")
    for L, (x, y), nm in DIRECTIONS:
        if nm in skip:
            continue
        if all(v[a] == v[b] == v[c] for a, b, c in L) and v[x] == v[y]:
            add(v[y], f"sama per {nm}")
        s1, s2 = {v[i] for i in L[0]}, {v[i] for i in L[1]}
        if len(s1) == 3 and s1 == s2 and v[x] != v[y] and {v[x], v[y]} <= s1:
            add((s1 - {v[x], v[y]}).pop(), f"sebaran per {nm}")
        for j in (0, 1):
            # butuh bukti: minimal satu garis lengkap yang sel ketiganya berbeda dari sel lainnya
            if all(v[ln[2]] == v[ln[j]] for ln in L) and any(v[ln[2]] != v[ln[1 - j]] for ln in L):
                add(v[(x, y)[j]], f"sel ketiga = sel ke-{j + 1} per {nm}")
    # garis ketiga mengulang garis pertama atau kedua; jika dua sel yang diketahui cocok dengan KEDUA
    # garis lengkap (misalnya semuanya kosong), tafsiran ini tidak punya bukti, kecuali hasilnya sama
    for nm, (k1, k2), (a1, a2, a3), (b1, b2, b3) in (("baris", (6, 7), (0, 1, 2), (3, 4, 5)),
                                                    ("kolom", (2, 5), (0, 3, 6), (1, 4, 7))):
        if nm in skip:
            continue
        rep1 = v[k1] == v[a1] and v[k2] == v[a2]
        rep2 = v[k1] == v[b1] and v[k2] == v[b2]
        if rep1 and (not rep2 or v[a3] == v[b3]):
            add(v[a3], f"{nm} ketiga mengulang {nm} pertama")
        if rep2 and not rep1:
            add(v[b3], f"{nm} ketiga mengulang {nm} kedua")
    for nm, f in (("diagonal turun", lambda r, c: (r - c) % 3), ("diagonal naik", lambda r, c: (r + c) % 3)):
        groups, ok = {}, True
        for i in range(8):
            if groups.setdefault(f(*POS[i]), v[i]) != v[i]:
                ok = False
        if ok:
            add(groups[f(2, 2)], nm)
    return out


def num_interp(v, mod=None):
    """Tafsiran bilangan satu atribut: deret (beda sama / beda sendiri / dua langkah), jumlah, selisih,
    pengurangan, kali, total sama, rasio, deret urutan baca; ditambah tafsiran kategorikal."""
    out = dict(cat_interp(v))
    norm = (lambda t: t % mod) if mod else (lambda t: t)  # noqa: E731

    def add(val, why):
        if mod or val >= 0:
            out.setdefault(norm(val), why)

    for L, (x, y), nm in DIRECTIONS:
        full = [[v[i] for i in ln] for ln in L]
        d = [(norm(a[1] - a[0]), norm(a[2] - a[1])) for a in full]
        dp = norm(v[y] - v[x])
        if all(e == (dp, dp) for e in d):
            add(v[y] + dp, f"deret per {nm}")
        if all(e[0] == e[1] for e in d):
            add(v[y] + dp, f"deret beda sendiri per {nm}")
        if d[0][0] == d[1][0] == dp and d[0][1] == d[1][1]:
            add(v[y] + d[0][1], f"dua langkah per {nm}")
        # operasi dua sel butuh bukti: minimal satu garis yang hasilnya berbeda dari kedua sel asal
        # (0 + 5 = 5 atau 1 x 1 = 1 saja tidak membuktikan apa-apa)
        nontriv = any(a[2] != a[0] and a[2] != a[1] for a in full)
        if nontriv and all(norm(a[0] + a[1]) == a[2] for a in full):
            add(v[x] + v[y], f"jumlah per {nm}")
        if nontriv and not mod:
            if all(abs(a[0] - a[1]) == a[2] for a in full):
                add(abs(v[x] - v[y]), f"selisih per {nm}")
            if all(a[0] - a[1] == a[2] for a in full):
                add(v[x] - v[y], f"pertama dikurangi kedua per {nm}")
            if all(a[0] * a[1] == a[2] for a in full):
                add(v[x] * v[y], f"kali per {nm}")
        if not mod:
            if sum(full[0]) == sum(full[1]):
                add(sum(full[0]) - v[x] - v[y], f"total sama per {nm}")
            if all(a[0] and a[1] * a[1] == a[0] * a[2] for a in full) and v[x] and (v[y] * v[y]) % v[x] == 0:
                add(v[y] * v[y] // v[x], f"rasio per {nm}")
    if not mod and len({v[i + 1] - v[i] for i in range(7)}) == 1:
        add(v[7] + v[1] - v[0], "deret urutan baca")
    return out


def prefix_ok(g, order):
    s = "".join(g)
    syms = set(s) - {"."}
    n = 9 - s.count(".")
    return len(syms) == 1 and n <= len(order) and frozenset(order[:n]) == attr(g, "posisi", "grid")


def pos_interp(P):
    """Tafsiran himpunan posisi: kategorikal, dipindah dengan transformasi (satu atau dua langkah), operasi himpunan.
    Arah yang dua garis lengkapnya kosong semua (simbol tidak muncul) tidak memberi bukti dan dilewati."""
    skip = {nm for L, _, nm in DIRECTIONS if not any(P[i] for ln in L for i in ln)}
    out = dict(cat_interp(P, skip))
    for L, (x, y), nm in DIRECTIONS:
        if nm in skip:
            continue
        first = []
        for T in TRANSFORMS:
            f = lambda S, T=T: cells(geom(make_grid({"#": S}), T), "#")  # noqa: E731
            if all(f(P[a]) == P[b] for a, b, _ in L) and f(P[x]) == P[y]:
                first.append(T)
                if all(f(P[b]) == P[c] for _, b, c in L):
                    out.setdefault(f(P[y]), f"posisi {T} per {nm}")
        if first:
            for T in TRANSFORMS:
                f = lambda S, T=T: cells(geom(make_grid({"#": S}), T), "#")  # noqa: E731
                if all(f(P[b]) == P[c] for _, b, c in L):
                    out.setdefault(f(P[y]), f"posisi {first[0]} lalu {T} per {nm}")
        for on, op in list(SETOPS.items()) + [("kurang terbalik", lambda a, b: b - a)]:
            if all(op(P[a], P[b]) == P[c] for a, b, c in L) and any(P[c] not in (P[a], P[b]) for a, b, c in L):
                out.setdefault(op(P[x], P[y]), f"posisi {on} per {nm}")
    return out


def free_grid(M):
    preds = {}

    def add(g, why):
        if g is not None:
            preds.setdefault(g, []).append(why)

    for L, (x, y), nm in DIRECTIONS:
        first = []
        for rule in GRID_RULES:
            f = lambda g, rule=rule: apply_rule(rule, g)  # noqa: E731
            if all(f(M[a]) == M[b] for a, b, _ in L) and f(M[x]) == M[y]:
                first.append(rule)
                if all(f(M[b]) == M[c] for _, b, c in L):
                    add(f(M[y]), f"langkah {nm}: {rule[0]}")
        if first:
            for rule in GRID_RULES:
                f = lambda g, rule=rule: apply_rule(rule, g)  # noqa: E731
                if all(f(M[b]) == M[c] for _, b, c in L):
                    add(f(M[y]), f"dua langkah {nm}: {first[0][0]} lalu {rule[0]}")
        fmap, ok = {}, True
        for a, b, c in L:
            for r, cc in ALL:
                k = (M[a][r][cc], M[b][r][cc])
                if fmap.setdefault(k, M[c][r][cc]) != M[c][r][cc]:
                    ok = False
        pairs = [(M[x][r][cc], M[y][r][cc]) for r, cc in ALL]
        if ok and all(k in fmap for k in pairs):
            add(tuple("".join(fmap[pairs[3 * r + cc]] for cc in range(3)) for r in range(3)), f"fungsi per sel per {nm}")
    for g, why in cat_interp(M).items():
        add(g, f"pola utuh: {why}")
    simb = [attr(g, "simbol", "grid") for g in M]
    if all(len(s) == 1 for s in simb):
        S = cat_interp(simb)
        for s in S:
            for p in pos_interp([attr(g, "posisi", "grid") for g in M]):
                add(make_grid({s: p}), "simbol dan posisi")
        for oname, order in ORDERS.items():
            if all(prefix_ok(g, order) for g in M):
                for s in S:
                    for n in num_interp([attr(g, "jumlah", "grid") for g in M]):
                        if 0 <= n <= len(order):
                            add(make_grid({s: frozenset(order[:n])}), f"urut {oname}")
    T = cat_interp([attr(g, "tepi", "grid") for g in M])
    Z = cat_interp([g[1][1] for g in M])
    for t in T:
        for z in Z:
            add((t[0], t[1][0] + z + t[1][2], t[2]), "tepi dan pusat")
    syms = sorted(set("".join("".join(g) for g in M)) - {"."})
    per = [[(s, p) for p in pos_interp([cells(g, s) for g in M])] for s in syms]
    for combo in product(*per):
        add(make_grid(dict(combo)), "per simbol")
    return preds


def free_bentuk(M, keys):
    cand = {}
    for k in keys:
        vals = [m[k] for m in M]
        if k == "bentuk":
            C = set(cat_interp(vals))
            sides = [SIDES[b] for b in vals]
            if all(sides):
                C |= {NAME_BY_SIDES[s] for s in num_interp(sides) if s in NAME_BY_SIDES}
        elif k in ("isi", "ukuran"):
            order = ISI if k == "isi" else UKURAN
            C = set(cat_interp(vals)) | {order[i] for i in num_interp([order.index(t) for t in vals]) if 0 <= i < 3}
        elif k in ("rotasi", "panah"):
            C = set(num_interp(vals, 360))
        else:
            C = set(num_interp(vals))
        cand[k] = C
    for k in ("titik", "garis"):
        if k in keys:
            rel = [m[k] - SIDES[m["bentuk"]] for m in M]
            for off in num_interp(rel):
                cand[k] |= {SIDES[b] + off for b in cand["bentuk"] if SIDES[b] + off >= 0}
    preds = set()
    for combo in product(*(sorted(cand[k], key=str) for k in keys)):
        d = dict(zip(keys, combo))
        if "rotasi" in d and SYM[d["bentuk"]] == 0:
            continue
        preds.add(visual(d, "bentuk"))
    return preds


# =====================================================================
# Tabel aturan per soal: jenis (a-f sesuai tugas) dan daftar kendala
# a perubahan per baris, b per kolom, c aturan baris dan kolom sekaligus, d sebaran tiap jenis,
# e gabungan/selisih sel grid, f pola hitung titik/garis/elemen
# =====================================================================
LATIN = lambda a: [("baris", "latin", a), ("kolom", "latin", a)]  # noqa: E731
RULES = {
    "tiu-figural-matriks-0001": ("a", [("baris", "langkah", "r90")]),
    "tiu-figural-matriks-0002": ("c", [("baris", "sama", "bentuk"), ("kolom", "sama", "isi")]),
    "tiu-figural-matriks-0003": ("b", [("kolom", "langkah", "b1")]),
    "tiu-figural-matriks-0004": ("a", [("semua", "tetap", "bentuk"), ("semua", "tetap", "isi"),
                                       ("baris", "deret", "panah", 90), ("kolom", "deret", "panah", 45)]),
    "tiu-figural-matriks-0005": ("e", [("baris", "gabung", "atau")]),
    "tiu-figural-matriks-0006": ("b", [("kolom", "sama", "bentuk"), ("kolom", "deret", "titik", 2)]),
    "tiu-figural-matriks-0007": ("d", LATIN("pola")),
    "tiu-figural-matriks-0008": ("d", LATIN("bentuk") + [("semua", "tetap", "isi")]),
    "tiu-figural-matriks-0009": ("c", [("baris", "sama", "simbol"), ("kolom", "sama", "posisi")]),
    "tiu-figural-matriks-0010": ("f", LATIN("bentuk") + [("semua", "relasi", "titik", "sisi", 0)]),
    "tiu-figural-matriks-0011": ("a", [("baris", "langkah", "p1")]),
    "tiu-figural-matriks-0012": ("a", [("baris", "sama", "bentuk"), ("baris", "sama", "isi"),
                                       ("baris", "deret", "rotasi", 45)]),
    "tiu-figural-matriks-0013": ("b", [("kolom", "langkah", "r270")]),
    "tiu-figural-matriks-0014": ("b", [("kolom", "sama", "bentuk"), ("kolom", "sama", "isi"),
                                       ("kolom", "deret", "rotasi", 315)]),
    "tiu-figural-matriks-0015": ("e", [("baris", "gabung", "xor")]),
    "tiu-figural-matriks-0016": ("c", [("baris", "sama", "bentuk"), ("kolom", "sama", "panah")]),
    "tiu-figural-matriks-0017": ("e", [("kolom", "gabung", "kurang")]),
    "tiu-figural-matriks-0018": ("d", LATIN("bentuk") + LATIN("isi")),
    "tiu-figural-matriks-0019": ("d", LATIN("simbol") + LATIN("posisi")),
    "tiu-figural-matriks-0020": ("f", [("baris", "sama", "bentuk"), ("baris", "hitung", "titik", "jumlah")]),
    "tiu-figural-matriks-0021": ("c", [("baris", "sama", "posisi"), ("kolom", "sama", "simbol")]),
    "tiu-figural-matriks-0022": ("a", [("baris", "deret", "bentuk", 1), ("baris", "sama", "isi")]),
    "tiu-figural-matriks-0023": ("f", [("semua", "urut", "o", "tepi-searah"), ("baris", "deret", "jumlah", 2),
                                       ("kolom", "deret", "jumlah", 1)]),
    "tiu-figural-matriks-0024": ("d+f", LATIN("bentuk") + [("kolom", "sama", "titik-sisi"),
                                                           ("baris", "deret", "titik-sisi", 1)]),
    "tiu-figural-matriks-0025": ("a", [("baris", "langkah", "k1")]),
    "tiu-figural-matriks-0026": ("f", [("kolom", "sama", "bentuk"), ("semua", "tetap", "ukuran"),
                                       ("baris", "total", "garis", 7)]),
    "tiu-figural-matriks-0027": ("b", [("kolom", "langkah", "p-1")]),
    "tiu-figural-matriks-0028": ("f", [("semua", "tetap", "bentuk"), ("semua", "tetap", "isi"),
                                       ("semua", "rumus", "titik", lambda r, c: (r + 1) * (c + 1),
                                        "nomor baris x nomor kolom")]),
    "tiu-figural-matriks-0029": ("e", [("baris", "gabung", "dan")]),
    "tiu-figural-matriks-0030": ("c+a", LATIN("bentuk") + [("kolom", "sama", "isi"), ("baris", "deret", "panah", 90)]),
    "tiu-figural-matriks-0031": ("d", LATIN("pola")),
    "tiu-figural-matriks-0032": ("a", [("baris", "sama", "bentuk"), ("baris", "sama", "isi"),
                                       ("baris", "deret", "ukuran", 1)]),
    "tiu-figural-matriks-0033": ("a", [("baris", "geser", "posisi:#", "p2"), ("baris", "geser", "posisi:o", "p-1")]),
    "tiu-figural-matriks-0034": ("b", [("kolom", "sama", "bentuk"), ("kolom", "deret", "garis", 1)]),
    "tiu-figural-matriks-0035": ("c+e", [("kolom", "sama", "simbol"), ("baris", "hitung", "posisi", "xor")]),
    "tiu-figural-matriks-0036": ("c", [("semua", "tetap", "bentuk"), ("baris", "sama", "isi"), ("kolom", "sama", "ukuran")]),
    "tiu-figural-matriks-0037": ("d", LATIN("simbol") + LATIN("posisi")),
    "tiu-figural-matriks-0038": ("d", [("semua", "tetap", "bentuk")] + LATIN("panah") + LATIN("ukuran")),
    "tiu-figural-matriks-0039": ("f", [("semua", "urut", "/", "baca"), ("baris", "total", "jumlah", 9)]),
    "tiu-figural-matriks-0040": ("f", [("baris", "sama", "bentuk"), ("semua", "tetap", "ukuran"),
                                       ("baris", "hitung", "garis", "selisih")]),
    "tiu-figural-matriks-0041": ("a", [("baris", "langkah", "p2")]),
    "tiu-figural-matriks-0042": ("b", [("kolom", "sama", "bentuk"), ("kolom", "sama", "isi"),
                                       ("kolom", "deret", "panah", 315)]),
    "tiu-figural-matriks-0043": ("e", [("kolom", "gabung", "jumlah")]),
    "tiu-figural-matriks-0044": ("f", [("kolom", "sama", "bentuk"), ("baris", "deret", "titik", (1, 2)),
                                       ("kolom", "deret", "titik", (2, 1))]),
    "tiu-figural-matriks-0045": ("a", [("baris", "langkah", "r90 #<>o")]),
    "tiu-figural-matriks-0046": ("a+d", [("baris", "sama", "bentuk"), ("baris", "deret", "rotasi", 90)] + LATIN("isi")),
    "tiu-figural-matriks-0047": ("d", LATIN("tepi") + LATIN("pusat")),
    "tiu-figural-matriks-0048": ("d+f", LATIN("bentuk") + [("kolom", "sama", "isi"), ("baris", "total", "titik", 9),
                                                           ("kolom", "total", "titik", 9)]),
    "tiu-figural-matriks-0049": ("c+f", [("baris", "sama", "simbol"), ("baris", "hitung", "jumlah", "jumlah"),
                                         ("semua", "urut", None, "tepi-searah")]),
    "tiu-figural-matriks-0050": ("b+d", [("baris", "deret", "bentuk", 1), ("kolom", "deret", "titik", -2)] + LATIN("isi")),
}


# =====================================================================
# Uji mandiri
# =====================================================================
def self_test():
    L = ("#..", "#..", "##.")
    assert geom(L, "r90") == ("###", "#..", "..."), "r90 salah"
    assert geom(L, "r270") == ("...", "..#", "###"), "r270 salah"
    assert geom(("/..", "...", "..."), "r90") == ("..\\", "...", "..."), "garis tidak ikut berputar"
    assert geom(("#..", "...", "..."), "p1") == (".#.", "...", "..."), "geser tepi salah arah"
    assert apply_dsl(("#o.", "...", "..x"), "k-1") == ("o.#", "...", ".x."), "geser kolom negatif salah"
    assert apply_dsl(("#..", "...", "..."), "p-1") == ("...", "#..", "..."), "geser tepi berlawanan salah"
    a, b = ("##.", "#..", "..."), (".#.", ".#.", "...")
    assert overlay("atau", a, b) == ("##.", "##.", "...")
    assert overlay("xor", a, b) == ("#..", "##.", "...")
    assert overlay("kurang", a, b) == ("#..", "#..", "...")
    assert overlay("dan", a, b) == (".#.", "...", "...")
    assert overlay("jumlah", ("oo.", "...", "..."), ("o..", "o..", "...")) == ("#o.", "o..", "...")
    assert ORDERS["tepi-berlawanan"][:3] == [(0, 0), (1, 0), (2, 0)]
    assert visual({"bentuk": "persegi", "rotasi": 90}, "bentuk") == visual({"bentuk": "persegi"}, "bentuk")
    assert visual({"bentuk": "segitiga", "rotasi": 45}, "bentuk") != visual({"bentuk": "segitiga"}, "bentuk")
    assert step("panah", 315, 90) == 45 and step("bentuk", "persegi", 1) == "segilima" and step("isi", "hitam", 1) is None
    for bad in ("bentuk=persegi panjang", "bentuk=persegi; warna=hitam", "bentuk=persegi; isi=merah",
                "bentuk=persegi; panah=utara", "ab.\n...\n...", "bentuk=segitiga; rotasi=30", "bentuk=bintang"):
        try:
            kt_figure(bad)
        except ValueError:
            continue
        raise AssertionError(f"notasi tak dikenal lolos: {bad!r}")
    for bad in ("bentuk=persegi;isi=hitam", "bentuk=persegi; isi=hitam; bentuk=persegi", "isi=hitam; bentuk=persegi",
                "bentuk=lingkaran; rotasi=90"):
        try:
            parse_bentuk(bad)
        except ValueError:
            continue
        raise AssertionError(f"format bentuk longgar lolos: {bad!r}")


# =====================================================================
# Pemeriksaan per soal
# =====================================================================
def check_question(q):
    marker, kfigs, intro, question = kt_stem(q["stem"])
    assert marker == "matriks", f"penanda harus [matriks], dapat [{marker}]"
    assert intro == INTRO, f"kalimat pembuka berbeda dari SCHEMA.md: {intro!r}"
    assert question == QUESTION, f"baris pertanyaan berbeda dari SCHEMA.md: {question!r}"
    nums = [n for n, _, _ in kfigs]
    assert nums == list(range(1, 9)), f"harus tepat Gambar 1 sampai 8 berurutan, dapat {nums}"
    kinds = {k[0] for _, k, _ in kfigs}
    assert len(kinds) == 1, "gambar di stem campuran grid dan bentuk"
    notation = kinds.pop()
    parse = parse_grid if notation == "grid" else parse_bentuk
    M8 = [parse(t) for _, _, t in kfigs]
    assert q["stem"] == render_stem(notation, [t for _, _, t in kfigs]), "tata letak stem tidak persis format [matriks]"
    for o in q["options"]:
        assert kt_figure(o["text"])[0] == notation, f"opsi {o['key']} tidak sejenis dengan gambar stem"
    opts = [parse(o["text"]) for o in q["options"]]
    key = [o["score"] for o in q["options"]].index(5)
    vis = [visual(o, notation) for o in opts]
    assert len(set(vis)) == 5, "ada dua opsi yang secara visual sama"
    keys = None
    if notation == "bentuk":
        keys = list(M8[0])
        assert all(list(f) == keys for f in M8 + opts), "kunci atribut tidak seragam dalam satu soal"
    # (b) aturan tertulis
    assert q["id"] in RULES, "aturan soal tidak ada di tabel RULES"
    jenis, rules = RULES[q["id"]]
    cell9 = build_cell9(rules, M8, notation, keys)
    M9 = M8 + [cell9]
    broken = [rule_name(r) for r in rules if not holds(r, M9, notation)]
    assert not broken, f"matriks lengkap tidak memenuhi kendala {broken}"
    assert visual(cell9, notation) == vis[key], f"sel ke-9 hasil aturan {cell9} tidak sama dengan kunci"
    hidden = invisible_steps(rules, M9, notation)
    assert not hidden, f"langkah tidak tampak: {hidden}"
    # (c) pengecoh melanggar minimal satu kendala
    letters = "ABCDE"
    notes = []
    for i, o in enumerate(opts):
        if i == key:
            continue
        viol = [rule_name(r) for r in rules if not holds(r, M8 + [o], notation)]
        assert viol, f"pengecoh {letters[i]} memenuhi semua aturan"
        notes.append(f"{letters[i]} langgar {len(viol)}/{len(rules)}")
    # pemecah mandiri
    if notation == "grid":
        preds = free_grid(M8)
        hits = [i for i, o in enumerate(opts) if o in preds]
        why = {letters[i]: preds[opts[i]][:2] for i in hits if i != key}
    else:
        preds = free_bentuk(M8, keys)
        hits = [i for i, v in enumerate(vis) if v in preds]
        why = {}
    wrong = [i for i in hits if i != key]
    assert not wrong, f"tafsiran lain membenarkan pengecoh {[letters[i] for i in wrong]} {why}"
    if notation == "bentuk":
        assert key in hits, "pemecah mandiri tidak menemukan kunci; tambahkan tafsiran atau periksa aturan"
    mk = re.search(r"Jawabannya ([A-E])\.", q["explanation"])
    assert mk and mk.group(1) == letters[key], "pembahasan tidak menyebut 'Jawabannya <kunci>.' yang sama"
    for i in range(5):
        if i != key:
            assert re.search(rf"\b{letters[i]} ", q["explanation"].split("Pengecoh:")[-1]), \
                f"pembahasan tidak menjelaskan pengecoh {letters[i]}"
    return notation, jenis, key in hits, "; ".join(notes)


def main():
    self_test()
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("tiu-penalaran-matriks.json")
    data = json.loads(path.read_text(encoding="utf-8"))
    errors, per_note, per_jenis, per_diff, found = [], Counter(), Counter(), Counter(), 0
    ids = [q.get("id") for q in data]
    if len(ids) != len(set(ids)):
        errors.append("ada id ganda")
    extra = set(RULES) - set(ids)
    if extra:
        errors.append(f"RULES memuat id yang tidak ada di file: {sorted(extra)}")
    for q in data:
        try:
            assert q.get("tag") == "matriks" and q.get("group") == "figural" and q.get("subtest") == "TIU", "subtest/group/tag salah"
            notation, jenis, solver_key, notes = check_question(q)
        except (AssertionError, ValueError, KeyError, TypeError) as e:
            errors.append(f"{q.get('id')}: {e}")
            continue
        per_note[notation] += 1
        for j in jenis.split("+"):
            per_jenis[j] += 1
        per_diff[q["difficulty"]] += 1
        found += solver_key
        print(f"{q['id']}: lolos [{notation}, jenis {jenis}] pengecoh: {notes}; "
              f"pemecah mandiri {'menemukan' if solver_key else 'tidak menjangkau'} kunci")
    print(f"\nper notasi: {dict(per_note)}; per jenis aturan: {dict(sorted(per_jenis.items()))}; "
          f"per kesulitan: {dict(sorted(per_diff.items()))}; kunci juga ditemukan pemecah mandiri: {found}")
    if errors:
        print("\n".join(errors))
        print(f"\nGAGAL: {len(errors)} masalah")
        sys.exit(1)
    print(f"\nOK: {len(data)} soal; notasi terbaca seperti di aplikasi (tepat 8 gambar), aturan tertulis "
          "menghasilkan kunci dan cocok dengan kedelapan sel, setiap pengecoh melanggar aturan, lima opsi "
          "berbeda secara visual, dan tidak ada tafsiran lain yang mengenai pengecoh")


if __name__ == "__main__":
    main()
