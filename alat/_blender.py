"""Bagian yang memakai Blender (bpy). Dipanggil oleh muse.py dari dalam salinan kerja .kerja/arga.

  _blender.py render  <nama> <mutu> <folder> [--frame 1,5-9 | --frame shot | --dari N --sampai M] [--periksa FOLDER]
  _blender.py periksa <nama> <mutu> <folder>          hanya pemeriksa otomatis, tanpa render
  _blender.py sampul  <nama> <mutu> <file.png>

--frame shot   = satu frame di tengah setiap shot (untuk still pratinjau dan pemeriksa).
--periksa DIR  = jalankan pemeriksa otomatis sebelum render dan tulis periksa.json + periksa.md ke DIR.
"""
import argparse
import importlib
import os
import time
from pathlib import Path

# Keputusan Xb (21 Des 2026): video jadi dirender 16 sampel di 1080x1920 penuh (denoise menjaga mutu).
SAMPEL = {"cepat": 12, "video": 16, "pratinjau": 16, "akhir": 16}


def _frame(teks):
    out = []
    for p in teks.split(","):
        if "-" in p:
            a, b = p.split("-")
            out += list(range(int(a), int(b) + 1))
        else:
            out.append(int(p))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("aksi", choices=["render", "sampul", "periksa"])
    ap.add_argument("nama")
    ap.add_argument("mutu")
    ap.add_argument("keluar")
    ap.add_argument("--frame")
    ap.add_argument("--dari", type=int)
    ap.add_argument("--sampai", type=int)
    ap.add_argument("--periksa")
    a = ap.parse_args()

    import bpy
    mod = importlib.import_module(f"video.{a.nama}.adegan")
    data = importlib.import_module(f"video.{a.nama}.data")
    folder_video = Path(mod.__file__).resolve().parent
    aset = Path(os.environ.get("MUSE_HASIL", "build")) / a.nama / "aset"
    aset.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    sc = mod.bangun(aset, a.mutu)
    if isinstance(sc, tuple):
        sc = sc[0]
    sc.cycles.samples = SAMPEL.get(a.mutu, sc.cycles.samples)
    print(f"adegan dibangun dalam {time.time() - t0:.0f} detik", flush=True)

    import periksa
    if a.aksi == "periksa" or a.periksa:
        tujuan = Path(a.keluar if a.aksi == "periksa" else a.periksa)
        hasil = periksa.semua(sc, data, folder_video)
        periksa.simpan(hasil, a.nama, tujuan)
        print(periksa.laporan_md(hasil, a.nama), flush=True)
        if a.aksi == "periksa":
            return

    if a.aksi == "render":
        keluar = Path(a.keluar)
        keluar.mkdir(parents=True, exist_ok=True)
        if a.frame == "shot":
            frames = periksa.frame_tengah(sc)
        elif a.frame:
            frames = _frame(a.frame)
        else:
            frames = list(range(a.dari or sc.frame_start, (a.sampai or sc.frame_end) + 1))
        (keluar / "frame.txt").write_text(",".join(map(str, frames)))
        for f in frames:
            t0 = time.time()
            sc.frame_set(f)
            sc.render.filepath = str(keluar / f"{f:04d}.png")
            bpy.ops.render.render(write_still=True)
            print(f"frame {f} selesai dalam {time.time() - t0:.1f} detik", flush=True)
        return

    # sampul: ilustrasi dari kamera khusus (bukan potongan adegan), tokoh bergaris tepi putih bercahaya,
    # label BAGIAN dan judul putih-kuning huruf Special Elite (atau gaya tebal kalau JUDUL["gaya"] == "tebal")
    sc.cycles.samples = 64 if a.mutu == "akhir" else 24
    sc.frame_set(getattr(data, "FRAME_SAMPUL", 1))
    kam = mod.kamera_sampul(sc)
    for m in list(sc.timeline_markers):
        sc.timeline_markers.remove(m)
    sc.camera = kam.ob if hasattr(kam, "ob") else kam
    keluar = Path(a.keluar)
    kerja = keluar.parent / "sampul_kerja"
    kerja.mkdir(parents=True, exist_ok=True)
    import sampul_muse
    sampul_muse.render_dua(sc, kerja / "utama.png", kerja / "tokoh.png")
    sampul_muse.susun(kerja / "utama.png", kerja / "tokoh.png", data.JUDUL, keluar, folder_arga=Path.cwd())
    print("sampul:", keluar)


if __name__ == "__main__":
    main()
