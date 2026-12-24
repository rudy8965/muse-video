"""Data video (tanpa Blender): dibaca oleh adegan, subtitle, suara latar dan sampul.
Waktu kalimat diambil dari waktu.json kalau ada (python alat/muse.py waktu <nama>)."""
import json
import math
from pathlib import Path

FOLDER = Path(__file__).resolve().parent
FPS = 30
VO = "vo.mp3"

# KALIMAT: {"mulai", "selesai" (detik di video), "teks", "label" (nama pembicara atau None untuk narator)}
_waktu = FOLDER / "waktu.json"
if _waktu.exists():
    KALIMAT = json.loads(_waktu.read_text(encoding="utf-8"))
else:
    # contoh saja, untuk mencoba templat tanpa VO
    KALIMAT = [
        {"mulai": 0.2, "selesai": 1.6, "teks": "Sore itu, Arga sendirian di kamar.", "label": None},
        {"mulai": 1.8, "selesai": 2.9, "teks": "Kok sepi banget, ya?", "label": "ARGA"},
    ]

FRAME_AKHIR = int(math.ceil((KALIMAT[-1]["selesai"] + 0.8) * FPS))

# detik kejadian penting, dipakai adegan (gerak) dan suara latar (bunyi) supaya sinkron
KEJADIAN = {"toleh": 1.7}

# shot sisipan benda (tanpa wajah tokoh), kode sama dengan storyboard dan kamera k_<kode>
SHOT_BENDA = []
# pengecualian pemeriksa HANYA kalau Xb sendiri meminta shot itu, misalnya {"7b": "Xb minta close-up kaget"}
PENGECUALIAN = {}

# sampul: label BAGIAN, judul dua baris (putih lalu kuning), judul kecil. gaya "elite" (Special Elite) atau "tebal"
JUDUL = {"bagian": "BAGIAN 1", "baris1": "JUDUL BARIS SATU,", "baris2": "BARIS DUA KUNING?", "kecil": "Judul kecil",
         "gaya": "elite"}
FRAME_SAMPUL = 40


def F(detik):
    """Detik -> nomor frame (frame pertama = 1)."""
    return int(round(detik * FPS)) + 1
