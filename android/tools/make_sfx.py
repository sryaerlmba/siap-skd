"""Membuat efek suara pelajaran (WAV mono 16-bit) ke app/src/main/res/raw/.

Disintesis sendiri supaya bebas lisensi. Pemakaian: python tools/make_sfx.py (dari folder android/)
"""
import math
import struct
import wave
from pathlib import Path

RATE = 44100
OUT = Path(__file__).resolve().parents[1] / "app" / "src" / "main" / "res" / "raw"


def tone(freq, dur, start, buf, amp=0.5, decay=6.0, shape="bell"):
    """Tambahkan satu nada ke buffer mulai detik `start`, dengan serangan 5 ms dan peluruhan eksponensial."""
    n0 = int(start * RATE)
    for i in range(int(dur * RATE)):
        t = i / RATE
        env = min(1.0, t / 0.005) * math.exp(-decay * t)
        if shape == "bell":
            # Sinus dengan harmonik lembut: terdengar seperti lonceng kecil.
            v = math.sin(2 * math.pi * freq * t) + 0.3 * math.sin(4 * math.pi * freq * t) + 0.1 * math.sin(6 * math.pi * freq * t)
            v /= 1.4
        else:
            # Segitiga yang sedikit turun nadanya: bunyi "dung" pendek yang tidak menusuk.
            f = freq * (1 - 0.15 * t / dur)
            ph = (f * t) % 1.0
            v = 4 * abs(ph - 0.5) - 1
        k = n0 + i
        if k < len(buf):
            buf[k] += amp * env * v


def write(name, seconds, notes):
    buf = [0.0] * int(seconds * RATE)
    for freq, dur, start, *rest in notes:
        tone(freq, dur, start, buf, *rest)
    peak = max(1e-9, max(abs(x) for x in buf))
    scale = 0.7 / peak
    # Akhiri dengan fade 20 ms supaya tidak ada bunyi klik.
    fade = int(0.02 * RATE)
    for i in range(fade):
        buf[-1 - i] *= i / fade
    OUT.mkdir(parents=True, exist_ok=True)
    with wave.open(str(OUT / name), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, x * scale)) * 32767)) for x in buf))
    print(f"{name}: {seconds:.2f} detik, {(OUT / name).stat().st_size // 1024} KB")


# Benar: dua nada naik (G5 lalu C6).
write("sfx_correct.wav", 0.55, [(784, 0.45, 0.0, 0.5, 7.0), (1047, 0.45, 0.09, 0.55, 6.0)])
# Salah: dua nada rendah turun, lembut.
write("sfx_wrong.wav", 0.45, [(233, 0.22, 0.0, 0.5, 8.0, "soft"), (185, 0.3, 0.13, 0.5, 7.0, "soft")])
# Pelajaran selesai: arpeggio C5 E5 G5 C6.
write("sfx_complete.wav", 1.2, [(523, 0.5, 0.0, 0.4, 5.0), (659, 0.5, 0.11, 0.4, 5.0), (784, 0.5, 0.22, 0.45, 5.0), (1047, 0.9, 0.33, 0.55, 3.0)])
