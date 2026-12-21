"""Subtitle gaya yang disetujui Xb untuk video Arga: potongan pendek maksimal 3 kata yang berganti mengikuti suara,
huruf tebal tegak kapital, putih dengan bayangan gelap lembut, rata tengah di area aman, dan label nama pembicara
dengan warna tokoh. Disalin (dengan nama baru) dari cara subtitle video Arga, tanpa mengubah repo Arga.

KALIMAT di data.py video: daftar dict {"mulai": detik, "selesai": detik, "teks": "...", "label": "ARGA" atau None}.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

AKAR = Path(__file__).resolve().parents[1]
FONT = AKAR / ".kerja" / "arga" / "font" / "Oswald-Bold.woff"
PUTIH = (255, 255, 255)
GELAP = (18, 12, 8)
BATAS_LEBAR = 0.76
# warna teks, warna label, warna huruf label
WARNA = {
    None: (PUTIH, None, None),
    "ARGA": (PUTIH, (255, 255, 255), (20, 20, 20)),
    "BUNDA": ((255, 150, 190), (255, 120, 170), PUTIH),
    "KAK NAYLA": ((190, 170, 255), (150, 125, 240), PUTIH),
    "ABAH": ((255, 214, 10), (255, 200, 0), (20, 20, 20)),
}
WARNA_LAIN = ((170, 235, 200), (90, 200, 150), (20, 20, 20))  # tokoh baru yang belum punya warna


def potong(teks):
    """Pecah kalimat jadi potongan pendek (maks 3 kata / 20 huruf)."""
    hasil = []
    for baris in teks.replace('"', "").split("\n"):
        kini = []
        for k in baris.split():
            calon = " ".join(kini + [k])
            if kini and (len(kini) >= 3 or len(calon) > 20):
                hasil.append(" ".join(kini))
                kini = [k]
            else:
                kini.append(k)
        if kini:
            hasil.append(" ".join(kini))
    rapi = []
    for h in hasil:
        if rapi and len(h.split()) == 1 and len(rapi[-1]) + len(h) < 22 and len(rapi[-1].split()) < 3:
            rapi[-1] = rapi[-1] + " " + h
        else:
            rapi.append(h)
    return rapi


def jadwal(data):
    """(frame_awal, frame_akhir, teks, label) untuk setiap potongan, dibagi menurut panjang huruf."""
    fps = data.FPS
    out = []
    for k in data.KALIMAT:
        f0 = int(round(k["mulai"] * fps)) + 1
        f1 = int(round(k["selesai"] * fps))
        pot = potong(k["teks"])
        if not pot or f1 < f0:
            continue
        bobot = [len(p) + 4 for p in pot]
        a = f0
        for j, (p, w) in enumerate(zip(pot, bobot)):
            b = f1 if j == len(pot) - 1 else a + max(8, round((f1 - f0 + 1) * w / sum(bobot))) - 1
            out.append((a, min(b, f1), p.upper(), k.get("label")))
            a = b + 1
    return out


_CACHE = {}


def tulis(im, teks, siapa=None):
    w, h = im.size
    warna, warna_label, huruf_label = WARNA.get(siapa, WARNA_LAIN)
    cx, cy = w / 2, h * 0.66
    f = ImageFont.truetype(str(FONT), int(w * 0.068))
    d = ImageDraw.Draw(im)
    tepi = max(1, int(f.size * 0.04))
    while True:
        kotak = d.textbbox((cx, cy), teks, font=f, anchor="mm", stroke_width=tepi)
        if kotak[2] - kotak[0] <= w * BATAS_LEBAR or f.size <= 10:
            break
        f = ImageFont.truetype(str(FONT), f.size - 2)
    bayang = Image.new("L", im.size, 0)
    ImageDraw.Draw(bayang).text((cx, cy + f.size * 0.06), teks, font=f, fill=190, anchor="mm",
                               stroke_width=max(2, int(f.size * 0.09)), stroke_fill=190)
    bayang = bayang.filter(ImageFilter.GaussianBlur(max(2, f.size * 0.07)))
    im.paste(Image.new("RGB", im.size, GELAP), (0, 0), bayang)
    d = ImageDraw.Draw(im)
    if siapa:
        fl = ImageFont.truetype(str(FONT), int(f.size * 0.5))
        lk = d.textbbox((0, 0), siapa, font=fl, anchor="mm")
        lw, lh = lk[2] - lk[0], lk[3] - lk[1]
        px, py = fl.size * 0.55, fl.size * 0.3
        ly = kotak[1] - py - lh / 2 - f.size * 0.18
        d.rounded_rectangle((cx - lw / 2 - px, ly - lh / 2 - py, cx + lw / 2 + px, ly + lh / 2 + py),
                            radius=int(fl.size * 0.35), fill=warna_label)
        d.text((cx, ly), siapa, font=fl, fill=huruf_label, anchor="mm")
    d.text((cx, cy), teks, font=f, fill=warna, anchor="mm", stroke_width=tepi, stroke_fill=GELAP)
    return im


def pasang(path, frame, data):
    """Buka frame, tulis subtitle yang aktif di frame itu, kembalikan gambarnya."""
    key = id(data)
    if key not in _CACHE:
        _CACHE[key] = jadwal(data)
    im = Image.open(path).convert("RGB")
    for a, b, teks, siapa in _CACHE[key]:
        if a <= frame <= b:
            tulis(im, teks, siapa)
            break
    return im


def lembar_kontak(gambar, kolom=4, lebar=360):
    """Gabungkan beberapa still (dengan nomor frame) jadi satu gambar untuk dikirim ke Xb."""
    if not gambar:
        raise SystemExit("Tidak ada gambar")
    w0, h0 = gambar[0][1].size
    tinggi = int(lebar * h0 / w0)
    baris = (len(gambar) + kolom - 1) // kolom
    kol = min(kolom, len(gambar))
    L = Image.new("RGB", (kol * (lebar + 12) + 12, baris * (tinggi + 46) + 12), (24, 22, 20))
    d = ImageDraw.Draw(L)
    f = ImageFont.truetype(str(FONT), 26)
    for i, (fr, im) in enumerate(gambar):
        x = 12 + (i % kol) * (lebar + 12)
        y = 12 + (i // kol) * (tinggi + 46)
        L.paste(im.resize((lebar, tinggi)), (x, y + 34))
        d.text((x, y), f"frame {fr}", font=f, fill=(255, 214, 10))
    return L
