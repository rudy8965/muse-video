"""TEMPLAT adegan video gaya 3D Arga. Jangan dipakai sebagai adegan video sungguhan.

`python alat/muse.py baru <nama>` menyalin folder ini. Setelah itu GANTI SEMUA latar, benda, gerak dan kamera
sesuai storyboard video baru (aturan Xb: setiap video, semua latar, tempat, aset dan adegan dibuat baru).
Templat ini hanya menunjukkan cara memakai alat Arga yang sudah disetujui Xb:

- keluarga cerah (tokoh/keluarga_cerah.buat + SKALA), wajah ekspresif (WE.pasang, mata dan mulut besar)
- gerak halus: napas, goyang diam, toleh, condong (arga/gerak_halus.Gerak) + siku dan raihan (arga/siku_halus.Siku)
- ekspresi wajah dan kedip otomatis (arga/ekspresi_wajah.Ekspresi)
- sinkron bibir dari VO (arga/mulut_sinkron.Suara, Ucapan) untuk kalimat tokoh
- cahaya lembut + lampu yang terlihat di gambar (arga/cahaya_lembut, render.lampu_titik), lalu cahaya_muse (pilihan Xb)
- kamera pintar (alat/kamera_pintar.Sutradara): posisi kamera dihitung dari wajah tokoh, bukan angka tetap
- latar ikut bergerak (daun tanaman bergoyang pelan)

Kontrak yang dibaca alat/muse.py:
  bangun(folder, mutu) -> scene Blender (frame 1 .. data.FRAME_AKHIR, data.FPS)
  kamera_sampul(sc)    -> kamera khusus untuk sampul (bukan kamera adegan)
"""
import math
from pathlib import Path

import bpy

from arga import render as R, bentuk as B, bahan as M
from arga import gerak_halus as GH, siku_halus as SH
from arga import mulut_sinkron as MS, ekspresi_wajah as EW
from arga import cahaya_lembut as CL
from tokoh import keluarga_cerah as KC, wajah_ekspresif as WE
from kamera_pintar import Sutradara
import cahaya_muse

from . import data as D

FOLDER = Path(__file__).resolve().parent
AKHIR = D.FRAME_AKHIR
POSISI_ARGA = (0.0, 0.0)


def latar(kol, kol_tg):
    """Kamar kecil sore hari. GANTI untuk video baru."""
    L = {}
    B.lantai("lantai", 6, 5, (0, 0.5, 0), bahan=M.polos("lantai_templat", "#c99566", kasar=0.6), koleksi=kol)
    dinding = M.polos("dinding_templat", "#cfe3d6", kasar=0.9)
    B.kotak("dinding_belakang", (6, 0.1, 3.0), (0, 1.2, 1.5), 0.0, bahan=dinding, koleksi=kol)
    B.kotak("dinding_kiri", (0.1, 5, 3.0), (-1.9, 0.2, 1.5), 0.0, bahan=dinding, koleksi=kol)
    # meja kecil dengan lampu meja (sumber cahaya yang terlihat)
    kayu = M.polos("meja_templat", "#a8693a", kasar=0.5)
    B.kotak("meja_kecil", (0.5, 0.4, 0.05), (0.85, 0.55, 0.62), 0.015, bahan=kayu, koleksi=kol)
    for sx in (-0.2, 0.2):
        for sy in (-0.15, 0.15):
            B.kotak(f"kaki_{sx}_{sy}", (0.04, 0.04, 0.6), (0.85 + sx, 0.55 + sy, 0.3), 0.01, bahan=kayu, koleksi=kol)
    B.silinder("tiang_lampu", 0.012, 0.32, (0.85, 0.6, 0.8), bahan=M.polos("tiang_templat", "#3b3b3b"), koleksi=kol)
    B.silinder("kap_lampu_meja", 0.13, 0.16, (0.85, 0.6, 1.02), jari_atas=0.08,
               bahan=M.polos("kap_templat", "#f3d27a", kasar=0.7), koleksi=kol, tutup=False)
    B.bola("bohlam_meja", 0.035, (0.85, 0.6, 0.98), (1, 1, 1), M.cahaya("bohlam_templat", "#fff0cc", 14), None, kol_tg)
    L["lampu"] = R.lampu_titik("lampu_meja", (0.85, 0.6, 0.97), "#ffd29a", watt=40, jari=0.05, koleksi=kol_tg)
    # tanaman yang daunnya bergoyang pelan (latar ikut bergerak)
    B.silinder("pot_templat", 0.14, 0.26, (-1.3, 0.8, 0.13), jari_atas=0.17,
               bahan=M.polos("pot_templat_w", "#c66b46", kasar=0.7), koleksi=kol, tumpul=0.02)
    daun = M.polos("daun_templat", "#559c5a", kasar=0.6)
    L["daun"] = []
    for i in range(6):
        a = i * 2 * math.pi / 6
        ob = B.bola(f"daun_t_{i}", 0.13, (-1.3 + math.cos(a) * 0.1, 0.8 + math.sin(a) * 0.1, 0.48 + (i % 3) * 0.1),
                    (0.6, 0.35, 1.3), daun, None, kol)
        ob.rotation_euler = (math.sin(a) * 0.5, -math.cos(a) * 0.5, a)
        L["daun"].append(ob)
    return L


def bangun(folder, mutu="video"):
    folder = Path(folder)
    sc = R.kosongkan()
    R.atur(sc, mutu, D.FPS, garis=False)
    sc.cycles.samples = {"cepat": 12, "video": 16, "pratinjau": 16, "akhir": 16}[mutu]   # keputusan Xb: 16 sampel
    CL.atur(sc)
    sc.frame_start, sc.frame_end = 1, AKHIR
    kol = bpy.data.collections.new("benda")
    kol_tg = bpy.data.collections.new("hiasan")
    sc.collection.children.link(kol)
    sc.collection.children.link(kol_tg)
    R.dunia(sc, "#ffe6cc", 0.22)
    L = latar(kol, kol_tg)

    # ---- tokoh
    kel = KC.buat(folder, kol, kol_tg, ("arga",))
    arga = kel["arga"]
    arga.taruh(POSISI_ARGA[0], POSISI_ARGA[1], 0, math.radians(-8), KC.SKALA["arga"])
    WE.pasang(arga, folder)
    # tokoh yang tidak main di shot ini: taruh jauh di luar set (misalnya x=60), jangan di dekat kamera

    # ---- gerak tubuh: napas dan goyang diam sudah otomatis di Gerak
    ga = GH.Gerak(arga, 1, AKHIR, acak=3)
    sa = SH.Siku(ga)
    f_toleh = D.F(D.KEJADIAN["toleh"])
    ga.toleh(10, 12, durasi=14)
    ga.toleh(f_toleh, -18, durasi=10)

    # ---- suara dan bibir (hanya kalimat tokoh, dan hanya kalau vo.mp3 ada)
    ucap = []
    vo = FOLDER / D.VO
    if vo.exists():
        suara = MS.Suara(str(vo))
        for k in D.KALIMAT:
            if k.get("label") == "ARGA":
                u = MS.Ucapan(suara, "arga", k["mulai"], k["selesai"], k["teks"])
                ucap.append(u)
                f0, f1 = u.rentang_frame(D.FPS)
                ga.bicara_kepala(f0, f1)
    sa.tanam()

    # ---- wajah. WAJIB: segarkan matriks dulu, kalau tidak mata dan alis tertinggal di dalam kepala
    bpy.context.view_layer.update()
    ea = EW.Ekspresi(arga, 1, AKHIR, acak=3)
    ea.emosi(1, "netral")
    ea.lirik(10, 0.6, 0.0, durasi=6, tahan=10)
    ea.emosi(f_toleh, "khawatir")
    for u in ucap:
        ea.bicara(u)
    ea.kedip_otomatis()
    ea.tanam()

    # ---- cahaya lembut dan bayangan
    CL.pasang_lampu((0, 0, 0.6), arah_jendela=(-0.9, -0.5), tinggi=2.4, kuat=1.0, koleksi=kol_tg)
    CL.bayang_kontak(arga, kol_tg, kuat=0.5)
    CL.bayang_sudut("sudut_templat", (-1.85, 1.15, 0), (3, 1.15, 0), kol_tg, tinggi=0.5, kuat=0.4, normal=(0, -1, 0))

    # ---- latar bergerak pelan (angin tenang)
    for i, d in enumerate(L["daun"]):
        r0 = tuple(d.rotation_euler)
        for f in range(1, AKHIR + 1, 6):
            d.rotation_euler = (r0[0] + 0.03 * math.sin(f / D.FPS * 1.3 + i), r0[1] + 0.025 * math.sin(f / D.FPS * 1.1 + 2 * i), r0[2])
            d.keyframe_insert("rotation_euler", frame=f)

    # ---- kamera pintar: satu baris per shot storyboard, posisi dihitung dari wajah tokoh
    S = Sutradara(sc)
    f_dekat = max(2, f_toleh - 8)
    S.shot("1a", 1, f_dekat - 1).lebar(dari=(0.9, -3.4, 1.55), ke=(0.45, 0.45, 0.95), dari_akhir=(0.8, -3.0, 1.5))
    S.shot("1b", f_dekat, AKHIR).depan(arga, ukuran="dekat", sudut=15, dorong=True)
    S.selesai()

    # ---- cahaya akhir pilihan Xb: hangat, ada bayangan, wajah terbaca (paling akhir, sesudah lampu dan kamera)
    cahaya_muse.terapkan(sc)
    sc.frame_set(1)
    return sc


def kamera_sampul(sc):
    """Kamera khusus sampul: rendah dari samping, tokoh dan lampu sama-sama terlihat. GANTI untuk video baru."""
    return R.Kamera("k_sampul", (-0.9, -1.9, 1.1), (0.15, 0.1, 1.2), lensa=30, fstop=2.0)
