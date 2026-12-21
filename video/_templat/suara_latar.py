"""Suara latar TEMPLAT (numpy, tanpa sampel dari luar). GANTI isinya sesuai kejadian video baru.

Aturan Xb: sinkron dengan kejadian di layar, tidak pernah hening total, tanpa bunyi derak api,
tanpa bunyi langkah kaki atau duduk/berdiri kecuali diminta. Volume diatur oleh alat/campur.py
(VO sekitar -14 LUFS, suara latar sekitar 18 dB di bawahnya).

Kontrak: buat(path_wav, data) -> path_wav (suara latar saja, tanpa VO).
"""
import random
import wave

import numpy as np

SR = 48000


def _cuit(rr, kuat=0.05):
    bagian = []
    for _ in range(rr.randint(2, 4)):
        n = int(rr.uniform(0.05, 0.09) * SR)
        t = np.arange(n) / SR
        f = rr.uniform(3000, 4200) + 900 * np.sin(np.pi * t / t[-1]) * rr.choice((1, -1))
        bagian.append(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / t[-1]) ** 2)
        bagian.append(np.zeros(int(rr.uniform(0.03, 0.07) * SR)))
    return kuat * np.concatenate(bagian)


def _desir(rnd, lama=0.5, kuat=0.06):
    """Desir kain halus saat tokoh menoleh."""
    n = int(lama * SR)
    t = np.arange(n) / SR
    x = np.cumsum(rnd.standard_normal(n))
    x -= np.convolve(x, np.ones(400) / 400, mode="same")
    return kuat * x / (np.abs(x).max() + 1e-9) * np.sin(np.pi * t / t[-1])


def _taruh(buf, x, detik, kiri=1.0, kanan=1.0):
    i = int(detik * SR)
    if i >= len(buf):
        return
    m = min(len(x), len(buf) - i)
    buf[i:i + m, 0] += x[:m] * kiri
    buf[i:i + m, 1] += x[:m] * kanan


def buat(path, data):
    rnd = np.random.default_rng(7)
    rr = random.Random(7)
    durasi = data.FRAME_AKHIR / data.FPS + 0.3
    n = int(durasi * SR)
    buf = np.zeros((n, 2))
    # dengung ruangan sore: derau cokelat pelan, tidak pernah hening
    for k in (0, 1):
        d = np.cumsum(rnd.standard_normal(n))
        d -= np.convolve(d, np.ones(2400) / 2400, mode="same")
        buf[:, k] += 0.05 * d / (np.abs(d).max() + 1e-9)
    # burung di luar jendela (kiri, jauh)
    t = 0.3
    while t < durasi - 0.4:
        _taruh(buf, _cuit(rr), t, 0.9, 0.45)
        t += rr.uniform(1.0, 2.4)
    # kejadian: tokoh menoleh
    _taruh(buf, _desir(rnd), data.KEJADIAN["toleh"], 0.7, 0.7)
    buf *= 0.9 / (np.abs(buf).max() + 1e-9)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(buf, -1, 1) * 32767).astype("<i2").tobytes())
    return path
