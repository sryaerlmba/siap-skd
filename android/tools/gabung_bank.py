"""Gabungkan semua file sumber soal jadi soal/bank-soal.json dan salin ke assets aplikasi.

Pemakaian: python tools/gabung_bank.py <versi>   (contoh: 2026.12.1)
File di soal/arsip-2024/ tidak ikut karena hanya file di folder soal/ langsung yang dibaca.
"""
import json
import shutil
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOAL = ROOT / "soal"
ASSET = ROOT / "android" / "app" / "src" / "main" / "assets" / "bank-soal.json"

version = sys.argv[1]
questions = []
for f in sorted(p for p in SOAL.glob("*.json") if p.name != "bank-soal.json"):
    questions += json.loads(f.read_text(encoding="utf-8"))
ids = [q["id"] for q in questions]
assert len(ids) == len(set(ids)), "id duplikat"
bank = {
    "version": version,
    "generatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "schema": "SCHEMA.md",
    "count": len(questions),
    "questions": questions,
}
out = SOAL / "bank-soal.json"
with open(out, "w", encoding="utf-8") as fh:  # mode teks: akhir baris mengikuti sistem (CRLF di Windows)
    json.dump(bank, fh, ensure_ascii=False, indent=1)
shutil.copyfile(out, ASSET)
print(version, len(questions), dict(Counter(q["subtest"] for q in questions)))
print(dict(sorted(Counter(q["tag"] for q in questions).items())))
