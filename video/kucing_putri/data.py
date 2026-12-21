"""Data video Kucing Putri (tanpa Blender): dibaca adegan, subtitle, suara latar, sampul.

Waktu kalimat: waktu.json dari workflow Waktu VO bila ada. Selama vo.mp3 belum
ter-push ke repo, dipakai perkiraan proporsional dari storyboard (VO 71,8 detik);
waktu.json akan menimpanya otomatis begitu tersedia.
"""
import json
import math
from pathlib import Path

FOLDER = Path(__file__).resolve().parent
FPS = 30
VO = "vo.mp3"

_PERKIRAAN = [
    (0.1, 5.5, "Bunda punya satu aturan di rumah: tidak boleh ada kucing.", None),
    (5.6, 8.7, "Katanya, bulu kucing bikin Abah bersin-bersin.", None),
    (8.8, 11.3, "Tapi Sabtu pagi, ada kucing oranye gendut duduk di depan pintu dapur.", None),
    (11.4, 14.1, "Matanya bulat, ujung ekornya bengkok.", None),
    (14.2, 16.5, "Aku diam-diam memberinya sepotong ikan goreng.", None),
    (16.6, 18.2, "Jangan bilang Bunda, ya,", "ARGA"),
    (18.3, 19.1, "bisikku.", None),
    (19.2, 21.9, "Siangnya, kucing itu masih di sana.", None),
    (22.0, 24.1, "Kali ini Kak Nayla yang berjongkok sambil menyodorkan sosis.", None),
    (24.2, 26.3, "Namamu Mochi, oke?", "KAK NAYLA"),
    (26.4, 27.6, "Aku protes.", None),
    (27.7, 32.5, "Namanya Gembul, aku yang kasih makan duluan.", None),
    (32.6, 35.3, "Sorenya, Abah keluar membawa piring kecil berisi nasi dan telur.", None),
    (35.4, 37.5, "Abah memanggilnya dengan suara paling lembut yang pernah kudengar.", None),
    (37.6, 40.1, "Sini, Jenderal.", "ABAH"),
    (40.2, 42.5, "Aku dan Kak Nayla saling pandang.", None),
    (42.6, 45.1, "Bukannya Abah alergi kucing?", None),
    (45.2, 48.3, "Abah bersin sekali, lalu pura-pura menyiram tanaman.", None),
    (48.4, 51.1, "Malamnya, Bunda masuk ke dapur dan berhenti di depan pintu.", None),
    (51.2, 53.5, "Di lantai ada tiga piring kecil berjejer.", None),
    (53.6, 56.3, "Siapa yang kasih makan kucing?", "BUNDA"),
    (56.4, 58.9, "Kami bertiga langsung menunjuk ke arah yang berbeda.", None),
    (59.0, 61.1, "Bunda menghela napas panjang.", None),
    (61.2, 63.7, "Lalu Bunda membuka lemari dan mengeluarkan sekantong makanan kucing.", None),
    (63.8, 66.1, "Kantongnya sudah setengah kosong.", None),
    (66.2, 68.9, "Namanya Putri. Dia sudah datang sejak minggu lalu.", "BUNDA"),
    (69.0, 71.7, "Besok paginya, dari bawah kursi Abah, terdengar suara cicit kecil.", None),
]

_waktu = FOLDER / "waktu.json"
if _waktu.exists():
    KALIMAT = json.loads(_waktu.read_text(encoding="utf-8"))
else:
    KALIMAT = [{"mulai": a, "selesai": b, "teks": t, "label": lab} for a, b, t, lab in _PERKIRAAN]

FRAME_AKHIR = int(math.ceil((KALIMAT[-1]["selesai"] + 0.8) * FPS))

KEJADIAN = {
    "aturan": 0.4, "geleng": 1.9, "bersin_awal": 4.0, "kucing_pagi": 7.0,
    "ikan": 14.6, "bisik": 16.9, "sosis": 22.2, "mochi": 24.8,
    "protes": 26.4, "debat": 27.8, "abah_keluar": 30.8, "jenderal": 37.0,
    "saling_pandang": 38.4, "bersin": 42.7, "siram": 43.7,
    "bunda_malam": 45.8, "piring": 49.8, "tanya": 52.2, "tunjuk": 54.2,
    "napas": 57.4, "lemari": 59.6, "kantong": 63.0, "putri": 64.9,
    "cicit": 68.6,
}

JUDUL = {"bagian": "BAGIAN 1", "baris1": "KUCING DI DEPAN", "baris2": "PINTU DAPUR?",
         "kecil": "Kucing Putri"}
FRAME_SAMPUL = 1980


def F(detik):
    """Detik -> nomor frame (frame pertama = 1)."""
    return int(round(detik * FPS)) + 1
