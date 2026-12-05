"""Gabungkan bab materi kisi-kisi 2026 dari materi/tambahan-2026/ ke file materi utama.

Bab lama yang dihapus dari kisi-kisi (analogi kata, ketidaksamaan gambar) dipindah ke materi/arsip-2024/.
"""
import re
from pathlib import Path

M = Path("F:/belajar/cpns/materi")
ADD = M / "tambahan-2026"
ARSIP = M / "arsip-2024"
ARSIP.mkdir(exist_ok=True)


def load(name):
    return (ADD / name).read_text(encoding="utf-8").strip()


def body_after_h2(text):
    """Isi bab tanpa baris judul H2 pertamanya."""
    lines = text.split("\n")
    assert lines[0].startswith("## "), lines[0]
    return "\n".join(lines[1:]).strip()


def demote(text, by=1):
    return re.sub(r"^(#{2,5}) ", lambda m: "#" * (len(m.group(1)) + by) + " ", text, flags=re.M)


def section(text, start, end):
    """Potongan dari baris judul `start` sampai sebelum baris judul `end`."""
    a = text.index(start)
    b = text.index(end, a)
    return a, b


def edit(path, fn):
    p = M / path
    raw = p.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in raw else "\n"
    t = fn(raw.replace("\r\n", "\n"))
    p.write_bytes(t.replace("\n", nl).encode("utf-8"))
    print("updated", path)


def sub(t, old, new):
    assert t.count(old) == 1, (old[:60], t.count(old))
    return t.replace(old, new)


# ---------- TIU ----------
def tiu(t):
    arsip = ["# Materi TIU yang tidak diujikan sejak KepmenPANRB 674/2026\n",
             "Disimpan untuk rujukan. Analogi kata diganti penalaran induktif; ketidaksamaan gambar diganti penalaran matriks.\n"]
    a, b = section(t, "## 1. Analogi Verbal", "## 2. Silogisme")
    arsip.append(t[a:b].strip())
    t = t[:a] + "## 1. Penalaran Induktif\n\n" + body_after_h2(load("penalaran-induktif.md")) + "\n\n---\n\n" + t[b:]
    a, b = section(t, "## 9. Ketidaksamaan Figural", "## 10. Serial Figural")
    arsip.append(t[a:b].strip())
    t = t[:a] + "## 9. Penalaran Matriks\n\n" + body_after_h2(load("penalaran-matriks.md")) + "\n\n---\n\n" + t[b:]
    # Tiga data masuk ke bab perbandingan kuantitatif, sebelum bab soal cerita.
    a, b = section(t, "## 6. Perbandingan Kuantitatif", "## 7. Soal Cerita")
    pk3 = "### Tiga data (kisi-kisi 2026)\n\n" + demote(body_after_h2(load("perbandingan-tiga-data.md")), 1)
    head = t[:b].rstrip()
    if head.endswith("---"):
        head = head[:-3].rstrip()
    t = head + "\n\n" + pk3 + "\n\n---\n\n" + t[b:]
    t = sub(t, "| Verbal | Analogi | relasi makna dua kata |\n", "")
    t = sub(t, "| Verbal | Analitis | menyusun urutan, posisi, jadwal dari beberapa syarat |\n",
            "| Verbal | Penalaran induktif | pola, tren, atau generalisasi yang paling berpeluang benar |\n"
            "| Verbal | Analitis | menyusun urutan, posisi, jadwal dari beberapa syarat |\n")
    t = sub(t, "| Numerik | Perbandingan kuantitatif | membandingkan P dan Q |",
            "| Numerik | Perbandingan kuantitatif | membandingkan dua atau tiga data (P, Q, R) |")
    t = sub(t, "| Figural | Ketidaksamaan | memilih gambar yang aturannya berbeda |\n", "")
    t = sub(t, "| Figural | Serial | gambar berikutnya dalam barisan |",
            "| Figural | Serial | gambar berikutnya dalam barisan |\n| Figural | Penalaran matriks | sel kosong matriks 3 x 3 dari pola baris dan kolom |")
    t = sub(t, "**Format:** 35 soal",
            "Kisi-kisi mengikuti KepmenPANRB 674/2026: analogi kata dan ketidaksamaan gambar tidak diujikan lagi, diganti penalaran induktif dan penalaran matriks.\n\n**Format:** 35 soal")
    t = sub(t, "1. Analogi verbal dan silogisme (20–40 detik per soal).", "1. Silogisme dan penalaran induktif (30–45 detik per soal).")
    t = sub(t, "(analogi, silogisme, deret, berhitung)", "(silogisme, penalaran induktif, deret, berhitung)")
    (ARSIP / "tiu-2024-dihapus.md").write_text("\n\n".join(arsip) + "\n", encoding="utf-8")
    return t


edit("tiu.md", tiu)


# ---------- TWK ----------
def twk2(t):
    t = sub(t, "# TWK Bagian 2: Nasionalisme, Integritas, Bela Negara, Bhinneka Tunggal Ika, Bahasa Negara",
            "# TWK Bagian 2: Nasionalisme, Integritas, Bela Negara, Bhinneka Tunggal Ika, Bahasa Indonesia")
    t = sub(t, "## 5. Bahasa Negara\n",
            "## 5. Bahasa Indonesia\n\nKisi-kisi 2026 (KepmenPANRB 674/2026) memakai nama \"Bahasa Indonesia\": pengetahuan kebahasaan dan kemampuan berbahasa yang baik dan benar untuk memahami, menggunakan, mengevaluasi, dan merefleksi informasi. Pemahaman bacaan dibahas di bab berikutnya.\n")
    a = t.index("## 6. Latihan Soal")
    return t[:a] + load("pemahaman-bacaan.md") + "\n\n---\n\n" + t[a:]


edit("twk-2-kebangsaan.md", twk2)
edit("twk-1-pilar-negara.md", lambda t: sub(
    t, "# TWK Bagian 1: Pancasila, UUD NRI 1945, NKRI, Hierarki Peraturan",
    "# TWK Bagian 1: Empat Konsensus Kebangsaan (Pancasila, UUD NRI 1945, NKRI) dan Hierarki Peraturan"))


# ---------- TKP ----------
def tkp(t):
    t = sub(t, "### B.4 Teknologi Informasi dan Komunikasi", "### B.4 Adaptasi terhadap Perkembangan TIK")
    a, b = section(t, "### B.4 Adaptasi terhadap Perkembangan TIK", "### B.5")
    head = t[:b].rstrip()
    return head + "\n\n" + demote(body_after_h2(load("adaptasi-tik.md")), 1) + "\n\n" + t[b:]


edit("tkp.md", tkp)

# ---------- build_materi.py ----------
bm = Path("F:/belajar/cpns/android/tools/build_materi.py")
s = bm.read_text(encoding="utf-8")
for old, new in [
    ('''    "Bahasa Negara": ("bahasa_negara", ["ejaan", "kata_baku", "kalimat_efektif", "paragraf"]),''',
     '''    "Bahasa Indonesia": ("bahasa_negara", ["ejaan", "kata_baku", "kalimat_efektif", "paragraf"]),
    "Pemahaman dan Evaluasi Bacaan": ("bahasa_negara", ["pemahaman_bacaan"]),'''),
    ('''    "Analogi Verbal": ("verbal", ["analogi"]),''', '''    "Penalaran Induktif": ("verbal", ["penalaran_induktif"]),'''),
    ('''    "Ketidaksamaan Figural": ("figural", ["ketidaksamaan"]),''', '''    "Penalaran Matriks": ("figural", ["matriks"]),'''),
    ('''    "Teknologi Informasi dan Komunikasi": "tik",''', '''    "Adaptasi terhadap Perkembangan TIK": "tik",'''),
]:
    assert s.count(old) == 1, old
    s = s.replace(old, new)
bm.write_text(s, encoding="utf-8")
print("updated build_materi.py")
