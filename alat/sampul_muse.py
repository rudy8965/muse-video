"""Sampul (thumbnail) sesuai aturan Xb: ilustrasi khusus dari kamera sampul (bukan potongan adegan video),
tokoh diberi garis tepi putih tipis bercahaya, judul huruf Special Elite.

Dipanggil oleh alat/_blender.py (perintah sampul). Cara yang sama dengan sampul video Arga buatan Claude:
1. render gambar utama dari kamera_sampul(sc)
2. render kedua: hanya tokoh (benda lain jadi holdout, latar transparan) sebagai topeng
3. garis tepi putih bercahaya dari topeng, gradasi gelap di bawah, label BAGIAN di pil kuning,
   judul dua baris (putih lalu kuning) bergaris gelap, judul kecil. Semua rata tengah di area aman.

data.JUDUL = {"bagian": "BAGIAN 1/3", "baris1": "...", "baris2": "...", "kecil": "...", "gaya": "elite"}
gaya "elite" (bawaan, Special Elite) atau "tebal" (Oswald Bold dari scripts/sampul_tebal.py repo Arga).
"""
from pathlib import Path

import bpy
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

AKAR = Path(__file__).resolve().parents[1]
FONT = AKAR / "font" / "SpecialElite-Regular.ttf"
KUNING = (255, 214, 10)
GELAP = (18, 12, 8)
UKURAN = (1080, 1920)


def render_dua(sc, keluar_utama, keluar_tokoh):
    import periksa
    akar = [t["akar"] for t in periksa.tokoh_semua().values()]

    def milik_tokoh(ob):
        return any(periksa._milik(ob, a) for a in akar)

    sc.render.filepath = str(keluar_utama)
    bpy.ops.render.render(write_still=True)
    simpan = {}
    for ob in sc.objects:
        if ob.type in ("LIGHT", "CAMERA") or ob.hide_render:
            continue
        if not milik_tokoh(ob) or "bayang" in ob.name:
            simpan[ob.name] = ob.is_holdout
            ob.is_holdout = True
    ft, cm = sc.render.film_transparent, sc.render.image_settings.color_mode
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.filepath = str(keluar_tokoh)
    bpy.ops.render.render(write_still=True)
    for n, v in simpan.items():
        sc.objects[n].is_holdout = v
    sc.render.film_transparent, sc.render.image_settings.color_mode = ft, cm


def cahaya_tepi(utama, topeng, tebal=7):
    a = topeng.split()[-1]
    besar = a.filter(ImageFilter.MaxFilter(tebal * 2 + 1))
    tepi = ImageChops.subtract(besar, a)
    pendar = besar.filter(ImageFilter.GaussianBlur(tebal * 1.6))
    putih = Image.new("RGB", utama.size, (255, 255, 255))
    hasil = Image.composite(putih, utama, pendar.point(lambda v: int(v * 0.45)))
    hasil = Image.composite(putih, hasil, tepi.filter(ImageFilter.GaussianBlur(1.2)))
    return Image.composite(utama, hasil, a)


def _pas(d, teks, lebar_maks, uk_awal):
    uk = uk_awal
    while uk > 20:
        f = ImageFont.truetype(str(FONT), uk)
        if d.textlength(teks, font=f) <= lebar_maks:
            return f
        uk -= 3
    return ImageFont.truetype(str(FONT), uk)


def teks_elite(im, judul):
    w, h = im.size
    gr = Image.new("L", (1, h))
    for y in range(h):
        t = max(0.0, (y / h - 0.55) / 0.45)
        gr.putpixel((0, y), int(230 * t ** 1.3))
    im = Image.composite(Image.new("RGB", (w, h), GELAP), im, gr.resize((w, h)))
    d = ImageDraw.Draw(im, "RGBA")
    lebar = w - 2 * int(w * 0.07)
    b1, b2 = judul.get("baris1", ""), judul.get("baris2", "")
    f1 = _pas(d, b1, lebar, int(w * 0.12))
    f2 = _pas(d, b2, lebar, int(w * 0.1))
    fl = ImageFont.truetype(str(FONT), int(w * 0.055))
    fk = ImageFont.truetype(str(FONT), int(w * 0.045))
    garis = max(3, int(w * 0.006))
    y = int(h * 0.7)
    if judul.get("bagian"):
        lb = d.textlength(judul["bagian"], font=fl)
        px, py = int(w * 0.035), int(w * 0.014)
        tl = fl.size + py * 2
        x0 = (w - lb) / 2 - px
        d.rounded_rectangle((x0, y, x0 + lb + px * 2, y + tl), radius=tl // 2, fill=KUNING)
        d.text(((w - lb) / 2, y + py - fl.size * 0.05), judul["bagian"], font=fl, fill=GELAP)
        y += tl + int(h * 0.018)
    for teks, f, warna in ((b1, f1, (255, 255, 255)), (b2, f2, KUNING)):
        if teks:
            lt = d.textlength(teks, font=f)
            d.text(((w - lt) / 2, y), teks, font=f, fill=warna, stroke_width=garis, stroke_fill=GELAP)
            y += int(f.size * 1.3)
    if judul.get("kecil"):
        y += int(h * 0.008)
        lk = d.textlength(judul["kecil"], font=fk)
        d.text(((w - lk) / 2, y), judul["kecil"], font=fk, fill=(255, 255, 255), stroke_width=2, stroke_fill=GELAP)
    return im


def susun(utama_png, tokoh_png, judul, keluar, folder_arga=None):
    utama = Image.open(utama_png).convert("RGB").resize(UKURAN, Image.LANCZOS)
    topeng = Image.open(tokoh_png).convert("RGBA").resize(UKURAN, Image.LANCZOS)
    im = cahaya_tepi(utama, topeng)
    if judul.get("gaya") == "tebal" and folder_arga:
        import sys
        sys.path.insert(0, str(Path(folder_arga) / "scripts"))
        import sampul_tebal as ST
        im = ST.tulis(im, judul.get("bagian", ""), judul.get("baris1", ""), judul.get("baris2", ""), judul.get("kecil", ""))
    else:
        im = teks_elite(im, judul)
    im.save(keluar)
    return keluar
