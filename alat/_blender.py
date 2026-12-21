"""Bagian yang memakai Blender (bpy). Dipanggil oleh muse.py dari dalam salinan kerja .kerja/arga.

  _blender.py render <nama> <mutu> <folder> [--frame 1,5-9 | --dari N --sampai M]
  _blender.py sampul <nama> <mutu> <file.png>
"""
import argparse
import importlib
import os
import sys
import time
from pathlib import Path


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
    ap.add_argument("aksi", choices=["render", "sampul"])
    ap.add_argument("nama")
    ap.add_argument("mutu")
    ap.add_argument("keluar")
    ap.add_argument("--frame")
    ap.add_argument("--dari", type=int)
    ap.add_argument("--sampai", type=int)
    a = ap.parse_args()

    import bpy
    mod = importlib.import_module(f"video.{a.nama}.adegan")
    data = importlib.import_module(f"video.{a.nama}.data")
    aset = Path(os.environ.get("MUSE_HASIL", "build")) / a.nama / "aset"
    aset.mkdir(parents=True, exist_ok=True)
    sc = mod.bangun(aset, a.mutu)
    if isinstance(sc, tuple):
        sc = sc[0]

    if a.aksi == "render":
        keluar = Path(a.keluar)
        keluar.mkdir(parents=True, exist_ok=True)
        if a.frame:
            frames = _frame(a.frame)
        else:
            frames = list(range(a.dari or sc.frame_start, (a.sampai or sc.frame_end) + 1))
        for f in frames:
            t0 = time.time()
            sc.frame_set(f)
            sc.render.filepath = str(keluar / f"{f:04d}.png")
            bpy.ops.render.render(write_still=True)
            print(f"frame {f} selesai dalam {time.time() - t0:.1f} detik", flush=True)
        return

    # sampul: ilustrasi dari kamera khusus (bukan potongan adegan), lalu label BAGIAN dan judul putih-kuning
    sc.cycles.samples = max(sc.cycles.samples, 64)
    sc.frame_set(getattr(data, "FRAME_SAMPUL", 1))
    kam = mod.kamera_sampul(sc)
    for m in list(sc.timeline_markers):
        sc.timeline_markers.remove(m)
    sc.camera = kam.ob if hasattr(kam, "ob") else kam
    keluar = Path(a.keluar)
    sc.render.filepath = str(keluar)
    bpy.ops.render.render(write_still=True)
    sys.path.insert(0, str(Path.cwd() / "scripts"))
    import sampul as S  # scripts/sampul.py dari repo Arga, dipakai tanpa diubah
    S.tulis(keluar, data.JUDUL)


if __name__ == "__main__":
    main()
