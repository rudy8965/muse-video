"""Campur VO dan suara latar: VO dinaikkan ke sekitar -14 LUFS, suara latar sekitar 18 dB di bawahnya
(tidak pernah hening total), lalu pembatas puncak. Tanpa VO, suara latar saja dipakai."""
import subprocess
from pathlib import Path


def campur(vo, latar, durasi, keluar, jarak_db=18):
    keluar = Path(keluar)
    if vo is None:
        f = f"[0:a]loudnorm=I=-{14 + jarak_db}:TP=-2:LRA=11,apad,atrim=0:{durasi:.3f},alimiter=limit=0.95[a]"
        args = ["-i", str(latar)]
    else:
        f = (f"[0:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-14:TP=-1.5:LRA=11,apad[v];"
             f"[1:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-{14 + jarak_db}:TP=-2:LRA=11,apad[l];"
             f"[v][l]amix=inputs=2:normalize=0,atrim=0:{durasi:.3f},alimiter=limit=0.95[a]")
        args = ["-i", str(vo), "-i", str(latar)]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args, "-filter_complex", f, "-map", "[a]",
                    "-ar", "48000", "-ac", "2", str(keluar)], check=True)
    return keluar
