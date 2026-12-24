"""Tentukan video dan pengaturan untuk workflow GitHub, dari tombol Run workflow atau dari file permintaan.

File permintaan di folder video (Muse cukup mengubah dan push file ini):
  video/<nama>/minta_still.txt    frame=shot (atau 1,45,80)   mutu=cepat
  video/<nama>/minta_render.txt   mutu=akhir      bagian=10   paksa=tidak
Satu pengaturan per baris (kunci=nilai). Baris lain, misalnya ke=2, boleh ditambah supaya file berubah
dan workflow jalan lagi.

Pakai (di workflow): python alat/permintaan.py <still|render|waktu> >> "$GITHUB_OUTPUT"
Membaca env: NAMA, MUTU, BAGIAN, FRAME (dari tombol), SEBELUM dan SESUDAH (commit push).
"""
import os
import re
import subprocess
import sys
from pathlib import Path

BAWAAN = {"still": {"mutu": "cepat", "frame": "shot"}, "render": {"mutu": "video", "bagian": "10", "paksa": "tidak"}, "waktu": {"model": "small"}}
FILE = {"still": "minta_still.txt", "render": "minta_render.txt", "waktu": "vo.mp3"}


def berubah():
    sebelum, sesudah = os.environ.get("SEBELUM", ""), os.environ.get("SESUDAH", "HEAD")
    if not sebelum or set(sebelum) == {"0"}:
        r = subprocess.run(["git", "show", "--name-only", "--pretty=", sesudah], capture_output=True, text=True)
    else:
        r = subprocess.run(["git", "diff", "--name-only", sebelum, sesudah], capture_output=True, text=True)
    return [x for x in r.stdout.splitlines() if x]


def baca(path):
    out = {}
    for baris in Path(path).read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\s*([a-z_]+)\s*=\s*(.+?)\s*$", baris)
        if m:
            out[m.group(1)] = m.group(2)
    return out


def main():
    jenis = sys.argv[1]
    hasil = []
    if os.environ.get("NAMA"):
        nilai = dict(BAWAAN[jenis])
        for k in ("mutu", "bagian", "frame", "model", "paksa"):
            if os.environ.get(k.upper()):
                nilai[k] = os.environ[k.upper()]
        hasil.append((os.environ["NAMA"], nilai))
    else:
        for p in berubah():
            m = re.match(r"^video/([a-z0-9_]+)/(minta_still\.txt|minta_render\.txt|vo\.mp3|narasi\.txt)$", p)
            if not m or not Path(p).exists():
                continue
            nama, f = m.groups()
            if jenis == "waktu" and f in ("vo.mp3", "narasi.txt") and Path(f"video/{nama}/vo.mp3").exists():
                hasil.append((nama, dict(BAWAAN["waktu"])))
            elif f == FILE[jenis]:
                nilai = dict(BAWAAN[jenis])
                nilai.update(baca(p))
                hasil.append((nama, nilai))
    # satu video per jalan; kalau beberapa berubah sekaligus, ambil yang pertama
    if not hasil:
        print("ada=0")
        return
    nama, nilai = hasil[0]
    if not re.fullmatch(r"[a-z0-9_]+", nama) or not Path(f"video/{nama}/data.py").exists():
        sys.exit(f"Folder video/{nama} tidak valid")
    print("ada=1")
    print(f"nama={nama}")
    for k, v in nilai.items():
        if not re.fullmatch(r"[0-9a-z,\-]+", v):
            sys.exit(f"Nilai {k} tidak valid: {v}")
        print(f"{k}={v}")


if __name__ == "__main__":
    main()
