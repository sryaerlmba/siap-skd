"""Siapkan data versi web (artifact) dari aset aplikasi Android.

Pemakaian: python android/tools/build_web.py   (dari F:/belajar/cpns)
Menulis web/bank.json (bentuk ringkas) dan web/materi.json.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "android" / "app" / "src" / "main" / "assets"
WEB = ROOT / "web"
WEB.mkdir(exist_ok=True)

bank = json.loads((ASSETS / "bank-soal.json").read_text(encoding="utf-8"))
rows = []
for q in bank["questions"]:
    rows.append({
        "id": q["id"], "s": q["subtest"], "g": q["group"], "t": q["tag"], "q": q["stem"],
        "o": [[o["key"], o["text"], o["score"], o.get("rationale", "")] for o in q["options"]],
        "e": q.get("explanation", ""), "d": q.get("difficulty", 2),
        "src": "" if q.get("source", "") == "ditulis sendiri" else q.get("source", ""),
    })
out = {"version": bank["version"], "count": len(rows), "questions": rows}
(WEB / "bank.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

materi = json.loads((ASSETS / "materi.json").read_text(encoding="utf-8"))
(WEB / "materi.json").write_text(json.dumps(materi, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

for f in ("bank.json", "materi.json"):
    print(f, round((WEB / f).stat().st_size / 1024), "KB")
print(bank["version"], len(rows), "soal,", len(materi["pages"]), "halaman materi")
