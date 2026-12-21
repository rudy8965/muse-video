"""Suara latar Kucing Putri (numpy, tanpa sampel luar), sinkron data.KEJADIAN.

Suasana dapur/teras: dengung ruangan pelan, burung pagi-siang, jangkrik malam,
dengkur kucing halus, gemericik siraman, cicit anak kucing di akhir.
Tanpa derak api, tanpa bunyi langkah kaki. Volume diatur alat/campur.py.
Kontrak: buat(path_wav, data) -> path_wav.
"""
import math
import random
import wave

import numpy as np

SR = 48000


def _taruh(buf, x, detik, kiri=1.0, kanan=1.0):
    i = int(detik * SR)
    if i >= len(buf):
        return
    m = min(len(x), len(buf) - i)
    if m > 0:
        buf[i:i + m, 0] += x[:m] * kiri
        buf[i:i + m, 1] += x[:m] * kanan


def _cuit(rr, kuat=0.045):
    bagian = []
    for _ in range(rr.randint(2, 4)):
        n = int(rr.uniform(0.05, 0.09) * SR)
        t = np.arange(n) / SR
        f = rr.uniform(2900, 4100) + 800 * np.sin(np.pi * t / t[-1]) * rr.choice((1, -1))
        bagian.append(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / t[-1]) ** 2)
        bagian.append(np.zeros(int(rr.uniform(0.03, 0.07) * SR)))
    return kuat * np.concatenate(bagian)


def _dengkur(lama=2.2, kuat=0.05):
    n = int(lama * SR)
    t = np.arange(n) / SR
    dasar = np.sin(2 * np.pi * 27 * t) + 0.6 * np.sin(2 * np.pi * 54 * t)
    denyut = 0.55 + 0.45 * np.sin(2 * np.pi * 11 * t)
    sampul = np.sin(np.pi * np.clip(t / lama, 0, 1)) ** 0.7
    return kuat * dasar * denyut * sampul


def _desir(rnd, lama=0.5, kuat=0.05):
    n = int(lama * SR)
    t = np.arange(n) / SR
    x = np.cumsum(rnd.standard_normal(n))
    x -= np.convolve(x, np.ones(400) / 400, mode="same")
    return kuat * x / (np.abs(x).max() + 1e-9) * np.sin(np.pi * t / t[-1])


def _gemericik(rnd, lama=1.4, kuat=0.06):
    n = int(lama * SR)
    t = np.arange(n) / SR
    x = rnd.standard_normal(n)
    x = np.convolve(x, np.ones(24) / 24, mode="same")
    tetes = np.zeros(n)
    for _ in range(90):
        i = rnd.integers(0, n - 400)
        tt = np.arange(300) / SR
        f = rnd.uniform(1800, 3400)
        tetes[i:i + 300] += np.sin(2 * np.pi * f * tt) * np.exp(-tt * 90)
    sampul = np.sin(np.pi * np.clip(t / lama, 0, 1)) ** 0.8
    y = x / (np.abs(x).max() + 1e-9) * 0.5 + tetes / (np.abs(tetes).max() + 1e-9) * 0.7
    return kuat * y * sampul


def _cicit(rr, kuat=0.055):
    bagian = []
    for _ in range(rr.randint(3, 5)):
        n = int(rr.uniform(0.07, 0.12) * SR)
        t = np.arange(n) / SR
        f = rr.uniform(5200, 6800) + 1400 * np.sin(np.pi * t / t[-1])
        bagian.append(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / t[-1]) ** 2)
        bagian.append(np.zeros(int(rr.uniform(0.08, 0.18) * SR)))
    return kuat * np.concatenate(bagian)


def _denting(kuat=0.04):
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    return kuat * (np.sin(2 * np.pi * 2350 * t) + 0.5 * np.sin(2 * np.pi * 3520 * t)) * np.exp(-t * 22)


def buat(path, data):
    rnd = np.random.default_rng(11)
    rr = random.Random(11)
    durasi = data.FRAME_AKHIR / data.FPS + 0.3
    n = int(durasi * SR)
    buf = np.zeros((n, 2))
    K = data.KEJADIAN
    # dengung ruangan/teras pelan, tidak pernah hening total
    for k in (0, 1):
        d = np.cumsum(rnd.standard_normal(n))
        d -= np.convolve(d, np.ones(2400) / 2400, mode="same")
        buf[:, k] += 0.045 * d / (np.abs(d).max() + 1e-9)
    # burung pagi sampai sore (sebelum malam ~48 dtk), lalu jangkrik malam pelan
    t = 8.6
    while t < 47.5:
        _taruh(buf, _cuit(rr), t, 0.9, 0.45)
        t += rr.uniform(1.2, 2.8)
    t = 48.6
    while t < 68.5:
        m = int(0.05 * SR)
        tt = np.arange(m) / SR
        _taruh(buf, 0.016 * np.sin(2 * np.pi * 4300 * tt) * np.sin(np.pi * tt / tt[-1]) ** 2,
               t, 0.7, 0.7)
        t += rr.uniform(0.35, 0.7)
    # kejadian sinkron
    _taruh(buf, _desir(rnd, 0.4, 0.04), K["geleng"], 0.7, 0.7)
    _taruh(buf, _dengkur(2.4), K["ikan"] + 0.4, 0.8, 0.8)
    _taruh(buf, _dengkur(2.0), K["mochi"] + 0.3, 0.8, 0.8)
    _taruh(buf, _denting(), K["abah_keluar"] + 0.5, 0.8, 0.8)
    _taruh(buf, _dengkur(2.6, 0.06), K["jenderal"] + 0.2, 0.85, 0.85)
    _taruh(buf, _gemericik(rnd), K["siram"], 0.75, 0.75)
    _taruh(buf, _denting(0.03), K["piring"] + 0.3, 0.7, 0.7)
    _taruh(buf, _desir(rnd, 0.7, 0.045), K["lemari"], 0.8, 0.8)
    _taruh(buf, _dengkur(2.4, 0.055), K["putri"] + 0.4, 0.85, 0.85)
    _taruh(buf, _cicit(rr), K["cicit"], 0.85, 0.85)
    _taruh(buf, _cicit(rr, 0.045), K["cicit"] + 1.3, 0.8, 0.8)
    buf *= 0.9 / (np.abs(buf).max() + 1e-9)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(buf, -1, 1) * 32767).astype("<i2").tobytes())
    return path
