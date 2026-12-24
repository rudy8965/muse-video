"""Lembar kontak bertanda hasil pemeriksa: setiap still diberi bingkai hijau (lolos), kuning (peringatan)
atau merah (gagal), kode shot, dan catatan pertama. Dikirim ke Xb bersama still pratinjau."""
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

AKAR = Path(__file__).resolve().parents[1]
FONT = AKAR / ".kerja" / "arga" / "font" / "Oswald-Bold.woff"
WARNA = {"LOLOS": (46, 184, 92), "PERINGATAN": (245, 190, 20), "GAGAL": (225, 50, 45)}
TANDA = {"LOLOS": "LOLOS", "PERINGATAN": "CEK", "GAGAL": "GAGAL"}


def _font(uk):
    try:
        return ImageFont.truetype(str(FONT), uk)
    except OSError:
        return ImageFont.load_default()


def buat(gambar, hasil, keluar, kolom=4, lebar=360):
    """gambar: [(frame, PIL.Image)]; hasil: dict dari periksa.semua (frame_cek dipakai untuk mencocokkan)."""
    per_frame = {s["frame_cek"]: s for s in hasil["shot"]}
    tinggi = int(lebar * 16 / 9)
    bawah = 96
    baris = (len(gambar) + kolom - 1) // kolom
    pad = 12
    W = kolom * (lebar + pad) + pad
    H = 70 + baris * (tinggi + bawah + pad) + pad
    lembar = Image.new("RGB", (W, H), (20, 20, 20))
    d = ImageDraw.Draw(lembar)
    j = hasil["jumlah"]
    judul = f"{j['LOLOS']} lolos   {j['PERINGATAN']} cek   {j['GAGAL']} gagal"
    d.text((pad, 14), judul, font=_font(40), fill=(255, 255, 255))
    fk, fc = _font(30), _font(19)
    for i, (f, im) in enumerate(gambar):
        x = pad + (i % kolom) * (lebar + pad)
        y = 70 + (i // kolom) * (tinggi + bawah + pad)
        s = per_frame.get(f)
        st = s["status"] if s else "LOLOS"
        w = WARNA[st]
        d.rectangle((x - 5, y - 5, x + lebar + 4, y + tinggi + bawah + 4), fill=w)
        lembar.paste(im.convert("RGB").resize((lebar, tinggi)), (x, y))
        d.rectangle((x, y + tinggi, x + lebar - 1, y + tinggi + bawah - 1), fill=(24, 24, 24))
        kode = s["kode"] if s else str(f)
        d.text((x + 8, y + tinggi + 4), f"{kode}  {TANDA[st]}", font=fk, fill=w)
        cat = (s["gagal"] + s["peringatan"])[0] if s and (s["gagal"] + s["peringatan"]) else ""
        for k, b in enumerate(textwrap.wrap(cat, 38)[:2]):
            d.text((x + 8, y + tinggi + 42 + k * 23), b, font=fc, fill=(230, 230, 230))
    lembar.save(keluar)
    return keluar
