"""Adegan 'Kucing Putri' gaya 3D keluarga Arga. Storyboard: storyboard.md (27 shot).

Satu adegan Blender, dua tempat berjauhan: dapur (x=0) dan teras belakang (x=9).
Tokoh dipindah antar tempat tepat sebelum potongan shot. Semua latar, benda dan
adegan dibuat baru untuk video ini. Alat yang dipakai: keluarga_cerah, wajah_hidup,
gerak_halus, jalan_halus, siku_halus, ekspresi_wajah, mulut_sinkron (bila vo.mp3 ada),
cahaya_lembut, kamera_hidup.
Kontrak: bangun(folder, mutu) -> scene; kamera_sampul(sc) -> kamera sampul.
"""
import math
from pathlib import Path

import bpy
from mathutils import Vector

from arga import render as R, bentuk as B, bahan as M
from arga import gerak_halus as GH, siku_halus as SH, jalan_halus as JH
from arga import mulut_sinkron as MS, ekspresi_wajah as EW
from arga import cahaya_lembut as CL, kamera_hidup as KH
from tokoh import keluarga_cerah as KC, wajah_hidup as WH

from . import data as D

FOLDER = Path(__file__).resolve().parent
AKHIR = D.FRAME_AKHIR
TX = 9.0  # geser teras belakang

# detik mulai tiap shot (storyboard yang disetujui Rudi)
MULAI = [0.0, 1.9, 3.66, 6.44, 11.18, 13.92, 16.72, 18.82, 21.08, 24.6, 26.26, 27.2,
         30.14, 33.78, 36.9, 38.12, 40.38, 42.32, 45.4, 49.4, 51.8, 53.96, 57.12,
         59.02, 62.76, 64.6, 67.68]  # dari waktu.json (workflow Waktu VO)


def SF(n):
    """Frame mulai shot n (1..27)."""
    return max(1, D.F(MULAI[n - 1]) - (6 if n > 1 else 0))


def kunci(ob, frame, lokasi=None, rotasi=None, skala=None):
    if lokasi is not None:
        ob.location = lokasi
        ob.keyframe_insert("location", frame=frame)
    if rotasi is not None:
        ob.rotation_euler = rotasi
        ob.keyframe_insert("rotation_euler", frame=frame)
    if skala is not None:
        ob.scale = skala
        ob.keyframe_insert("scale", frame=frame)


def tampil(ob, f0, f1):
    """Benda (akar kosong) hanya terlihat antara f0..f1."""
    kunci(ob, 1, skala=(0.001, 0.001, 0.001))
    if f0 > 2:
        kunci(ob, f0 - 1, skala=(0.001, 0.001, 0.001))
    kunci(ob, f0, skala=(1, 1, 1))
    kunci(ob, f1, skala=(1, 1, 1))
    if f1 < AKHIR:
        kunci(ob, f1 + 1, skala=(0.001, 0.001, 0.001))


def pindah(g, j, f, xy, hadap=None):
    """Pindah tempat seketika tepat sebelum potongan shot (tidak terlihat)."""
    x, y = xy
    g._j("akar", "loc", 0).ke(f, 1, x)
    g._j("akar", "loc", 1).ke(f, 1, y)
    j.seg.append((f, f, (x, y), (x, y), [0.0], [0.0]))
    j.seg.sort(key=lambda s: s[0])
    j._posisi = (x, y)
    if hadap is not None:
        g._j("akar", "rot", 2).ke(f, 1, hadap)
        j._hadap = hadap


def jongkok(g, f, turun=0.30, condong=38.0, durasi=16, tahan=None):
    """Berjongkok: pinggul turun, badan condong, kepala mengimbangi. tahan=None: tetap jongkok."""
    rest_z = g.rest["pinggul"]["loc"][2]
    g._j("pinggul", "loc", 2).ke(f, durasi, rest_z - turun)
    g.condong(f, maju=condong, durasi=durasi)
    g.toleh(f, g._j("kepala", "rot", 2).nilai(f), durasi=durasi, tunduk=-condong * 0.55)
    if tahan is not None:
        f2 = f + durasi + tahan
        g._j("pinggul", "loc", 2).ke(f2, durasi, rest_z)
        g.condong(f2, maju=0.0, durasi=durasi)
        g.toleh(f2, g._j("kepala", "rot", 2).nilai(f2), durasi=durasi, tunduk=0.0)


def berdiri_lagi(g, f, durasi=14):
    rest_z = g.rest["pinggul"]["loc"][2]
    g._j("pinggul", "loc", 2).ke(f, durasi, rest_z)
    g.condong(f, maju=0.0, durasi=durasi)
    g.toleh(f, g._j("kepala", "rot", 2).nilai(f), durasi=durasi, tunduk=0.0)


# ---------------------------------------------------------------- benda kecil
def piring(kol, nama, isi):
    """Piring kecil + isi: 'ikan', 'sosis', 'nasi', atau 'kosong'. Akar kosong di lantai."""
    akar = B.kosong(nama, (0, 0, 0), koleksi=kol)
    putih = M.polos(nama + "_putih", "#f6f1e7", kasar=0.35)
    B.silinder(nama + "_alas", 0.16, 0.025, (0, 0, 0.02), jari_atas=0.19, bahan=putih,
               induk=akar, koleksi=kol)
    if isi == "ikan":
        coklat = M.polos(nama + "_ikan", "#b06a35", kasar=0.6)
        B.bola(nama + "_badan", 0.09, (0, 0, 0.06), (1.5, 0.55, 0.4), coklat, akar, kol)
        B.silinder(nama + "_ekor", 0.055, 0.02, (0.15, 0, 0.06), jari_atas=0.005,
                   bahan=coklat, induk=akar, koleksi=kol).rotation_euler = (0, math.radians(90), 0)
        B.bola(nama + "_mata", 0.012, (-0.09, -0.035, 0.085), (1, 1, 1),
               M.polos(nama + "_hitam", "#2b2118"), akar, kol)
    elif isi == "sosis":
        merah = M.polos(nama + "_sosis", "#c04a38", kasar=0.45)
        s = B.silinder(nama + "_batang", 0.035, 0.24, (0, 0, 0.06), bahan=merah,
                       induk=akar, koleksi=kol)
        s.rotation_euler = (math.radians(90), 0, math.radians(25))
        for ujung in (-0.12, 0.12):
            B.bola(nama + f"_ujung{ujung}", 0.035,
                   (math.sin(math.radians(25)) * ujung, -math.cos(math.radians(25)) * ujung * -1, 0.06),
                   (1, 1, 1), merah, akar, kol)
    elif isi == "nasi":
        B.bola(nama + "_nasi", 0.11, (-0.03, 0, 0.055), (1, 1, 0.55),
               M.polos(nama + "_nasiw", "#fffaf0", kasar=0.8), akar, kol)
        B.silinder(nama + "_telur", 0.075, 0.02, (0.09, 0.05, 0.045),
                   bahan=M.polos(nama + "_putiht", "#fff6e8", kasar=0.5), induk=akar, koleksi=kol)
        B.bola(nama + "_kuning", 0.035, (0.09, 0.05, 0.06), (1, 1, 0.6),
               M.polos(nama + "_kuningw", "#f2a81d", kasar=0.4), akar, kol)
    return akar


def kucing(kol, kol_tg, nama="putri", skala=1.0, warna="#e8862e"):
    """Kucing oranye gendut, mata bulat, ujung ekor bengkok. Mengembalikan dict bagian."""
    akar = B.kosong(nama, (0, 0, 0), koleksi=kol)
    akar.scale = (skala, skala, skala)
    oranye = M.polos(nama + "_oranye", warna, kasar=0.75)
    gelap = M.polos(nama + "_gelap", "#c96a1e", kasar=0.75)
    krem = M.polos(nama + "_krem", "#f7e3c2", kasar=0.8)
    badan = B.bola(nama + "_badan", 0.21, (0, 0.03, 0.24), (1.05, 1.15, 0.95), oranye, akar, kol)
    B.bola(nama + "_perut", 0.17, (0, -0.10, 0.20), (0.9, 0.8, 0.9), krem, akar, kol)
    for i, z in enumerate((0.40, 0.36, 0.31)):
        B.kotak(nama + f"_garis{i}", (0.20 - i * 0.03, 0.05, 0.03), (0, 0.10 + i * 0.07, z),
                0.012, bahan=gelap, induk=akar, koleksi=kol)
    kepala = B.kosong(nama + "_kepala", (0, -0.17, 0.47), akar, kol)
    B.bola(nama + "_muka", 0.165, (0, 0, 0), (1.08, 0.92, 0.95), oranye, kepala, kol)
    B.bola(nama + "_moncong", 0.085, (0, -0.11, -0.05), (1.15, 0.7, 0.7), krem, kepala, kol)
    telinga = {}
    for sisi, sx in (("L", -1), ("R", 1)):
        t = B.silinder(nama + f"_telinga{sisi}", 0.062, 0.13, (sx * 0.105, 0.01, 0.16),
                       jari_atas=0.004, bahan=oranye, induk=kepala, koleksi=kol)
        t.rotation_euler = (0, math.radians(sx * -14), 0)
        B.silinder(nama + f"_dalam{sisi}", 0.036, 0.09, (sx * 0.10, -0.035, 0.145),
                   jari_atas=0.003, bahan=M.polos(nama + "_pink", "#f2a7a0", kasar=0.7),
                   induk=kepala, koleksi=kol).rotation_euler = (0, math.radians(sx * -14), 0)
        telinga[sisi] = t
    mata = {}
    hitam = M.polos(nama + "_mataw", "#241a12", kasar=0.25)
    for sisi, sx in (("L", -1), ("R", 1)):
        m = B.bola(nama + f"_mata{sisi}", 0.037, (sx * 0.068, -0.135, 0.035), (1, 0.55, 1.25),
                   hitam, kepala, kol)
        B.bola(nama + f"_kilau{sisi}", 0.011, (sx * 0.068 - 0.012, -0.155, 0.055), (1, 1, 1),
               M.cahaya(nama + "_kilauw", "#ffffff", 3), kepala, kol_tg)
        mata[sisi] = m
    B.bola(nama + "_hidung", 0.018, (0, -0.165, -0.035), (1.3, 0.6, 0.8),
           M.polos(nama + "_hidungw", "#e2707a", kasar=0.5), kepala, kol)
    kumis = M.polos(nama + "_kumisw", "#f3ead8", kasar=0.6)
    for sisi, sx in (("L", -1), ("R", 1)):
        for i, miring in enumerate((-14, 0, 14)):
            k = B.silinder(nama + f"_kumis{sisi}{i}", 0.0028, 0.17,
                           (sx * 0.16, -0.15, -0.04 + i * 0.012), bahan=kumis,
                           induk=kepala, koleksi=kol_tg, seg=6)
            k.rotation_euler = (0, math.radians(90), math.radians(sx * miring))
    for sisi, sx in (("L", -1), ("R", 1)):
        B.silinder(nama + f"_kaki{sisi}", 0.045, 0.24, (sx * 0.11, -0.13, 0.12),
                   bahan=oranye, induk=akar, koleksi=kol)
        B.bola(nama + f"_tapak{sisi}", 0.055, (sx * 0.11, -0.18, 0.035), (1, 1.35, 0.55),
               krem, akar, kol)
        B.bola(nama + f"_paha{sisi}", 0.11, (sx * 0.17, 0.10, 0.14), (0.75, 1.25, 0.9),
               oranye, akar, kol)
    # ekor tiga ruas, ujungnya bengkok
    ekor = B.kosong(nama + "_ekor", (0.16, 0.16, 0.16), akar, kol)
    ruas1 = B.silinder(nama + "_ekor1", 0.038, 0.30, (0.10, 0.06, 0.10), bahan=oranye,
                       induk=ekor, koleksi=kol)
    ruas1.rotation_euler = (math.radians(35), math.radians(-38), 0)
    ujung = B.kosong(nama + "_ekor_ujung", (0.20, 0.13, 0.24), ekor, kol)
    ruas2 = B.silinder(nama + "_ekor2", 0.034, 0.22, (0.03, -0.02, 0.09), bahan=gelap,
                       induk=ujung, koleksi=kol)
    ruas2.rotation_euler = (math.radians(-52), math.radians(-20), 0)  # bengkok ke depan
    B.bola(nama + "_ekor_tip", 0.04, (0.075, -0.10, 0.17), (1, 1, 1), krem, ujung, kol)
    return {"akar": akar, "badan": badan, "kepala": kepala, "ekor": ekor,
            "ujung": ujung, "mata": mata, "telinga": telinga}


def tanaman(kol, nama, lokasi, tinggi=0.55):
    akar = B.kosong(nama, lokasi, koleksi=kol)
    B.silinder(nama + "_pot", 0.16, 0.30, (0, 0, 0.15), jari_atas=0.20,
               bahan=M.polos(nama + "_potw", "#b85c3c", kasar=0.7), induk=akar, koleksi=kol,
               tumpul=0.02)
    B.silinder(nama + "_tanah", 0.17, 0.03, (0, 0, 0.30),
               bahan=M.polos(nama + "_tanahw", "#5a4030", kasar=0.95), induk=akar, koleksi=kol)
    daun = []
    hijau = M.polos(nama + "_daunw", "#4e9a52", kasar=0.6)
    hijau2 = M.polos(nama + "_daunw2", "#67b364", kasar=0.6)
    for i in range(9):
        a = i * 2 * math.pi / 9
        d = B.bola(nama + f"_daun{i}", 0.13,
                   (math.cos(a) * 0.13, math.sin(a) * 0.13, 0.30 + tinggi * (0.45 + (i % 3) * 0.22)),
                   (0.55, 0.32, 1.35), hijau if i % 2 else hijau2, akar, kol)
        d.rotation_euler = (math.sin(a) * 0.55, -math.cos(a) * 0.55, a)
        daun.append(d)
    return akar, daun


# ---------------------------------------------------------------- latar
def dapur(kol, kol_tg):
    L = {"daun": [], "tirai": []}
    B.lantai("lantai_dapur", 7, 6, (0, 0.2, 0),
             bahan=M.polos("lantai_dapur_w", "#d9b285", kasar=0.55), koleksi=kol)
    dinding = M.polos("dinding_dapur_w", "#f3e2c8", kasar=0.9)
    B.kotak("dinding_belakang", (7, 0.12, 3.4), (0, 1.95, 1.7), 0.0, bahan=dinding, koleksi=kol)
    B.kotak("dinding_kiri", (0.12, 6, 3.4), (-2.45, 0.2, 1.7), 0.0, bahan=dinding, koleksi=kol)
    B.kotak("dinding_kanan", (0.12, 6, 3.4), (2.45, 0.2, 1.7), 0.0, bahan=dinding, koleksi=kol)
    # jendela belakang kiri + tirai bergoyang
    kayu = M.polos("kayu_dapur_w", "#9a6538", kasar=0.55)
    B.kotak("bingkai_jendela", (1.15, 0.08, 1.25), (-1.25, 1.88, 1.85), 0.02, bahan=kayu, koleksi=kol)
    B.bidang("kaca_jendela", 1.0, 1.1, (-1.25, 1.90, 1.85), (math.radians(90), 0, 0),
             M.cahaya("kaca_jendela_w", "#ffe9bf", 1.6), None, kol_tg)
    tirai_w = M.polos("tirai_w", "#e8a2a2", kasar=0.85)
    for i, sx in enumerate((-0.42, 0.42)):
        t = B.kotak(f"tirai_{i}", (0.34, 0.04, 1.15), (-1.25 + sx, 1.80, 1.82), 0.015,
                    bahan=tirai_w, koleksi=kol)
        L["tirai"].append(t)
    # pintu dapur belakang kanan (terbuka sedikit, gelap di baliknya)
    B.kotak("bingkai_pintu", (1.0, 0.10, 2.25), (1.25, 1.90, 1.12), 0.02, bahan=kayu, koleksi=kol)
    B.bidang("gelap_pintu", 0.86, 2.1, (1.25, 1.94, 1.05), (math.radians(90), 0, 0),
             M.polos("gelap_pintu_w", "#4a3826", kasar=0.95), None, kol)
    pintu = B.kotak("daun_pintu", (0.84, 0.05, 2.08), (0.86, 1.72, 1.04), 0.015,
                    bahan=M.polos("pintu_w", "#b57a45", kasar=0.6), koleksi=kol)
    pintu.rotation_euler = (0, 0, math.radians(24))
    B.bola("gagang_pintu", 0.035, (1.18, 1.58, 1.02), (1, 1, 1),
           M.polos("gagang_w", "#8a8f96", kasar=0.35, kilap=0.4), None, kol)
    # lemari dapur kiri belakang, pintu bisa dibuka (shot 24)
    lemari_w = M.polos("lemari_w", "#7fae8e", kasar=0.6)
    B.kotak("badan_lemari", (0.95, 0.42, 1.9), (-1.75, 1.62, 0.95), 0.02, bahan=lemari_w, koleksi=kol)
    B.kotak("rak_lemari", (0.82, 0.34, 0.04), (-1.75, 1.60, 1.15), 0.01, bahan=kayu, koleksi=kol)
    for i, (dx, dz, warna) in enumerate(((-0.25, 1.32, "#d96b4f"), (0.05, 1.30, "#e8b84b"),
                                         (0.28, 0.82, "#7a9cc6"), (-0.18, 0.80, "#c6d97a"))):
        B.silinder(f"toples_{i}", 0.075, 0.20, (-1.75 + dx, 1.58, dz),
                   bahan=M.polos(f"toples_w{i}", warna, kasar=0.4), koleksi=kol)
    engsel = B.kosong("engsel_lemari", (-2.20, 1.38, 0), koleksi=kol)
    B.kotak("pintu_lemari", (0.88, 0.045, 1.78), (0.44, 0, 0.95), 0.015,
            bahan=M.polos("pintu_lemari_w", "#93c2a2", kasar=0.6), induk=engsel, koleksi=kol)
    B.bola("gagang_lemari", 0.03, (0.80, -0.05, 0.95), (1, 1, 1),
           M.polos("gagang_lemari_w", "#8a8f96", kasar=0.35), engsel, kol)
    L["engsel_lemari"] = engsel
    # meja dapur kanan + kompor + panci beruap tipis
    B.kotak("meja_dapur", (1.5, 0.62, 0.07), (1.55, 1.55, 0.88), 0.02, bahan=kayu, koleksi=kol)
    B.kotak("kaki_meja_dapur", (1.4, 0.52, 0.85), (1.55, 1.58, 0.43), 0.02,
            bahan=M.polos("kaki_meja_w", "#c8a06e", kasar=0.7), koleksi=kol)
    B.silinder("panci", 0.17, 0.16, (1.30, 1.55, 1.0),
               bahan=M.polos("panci_w", "#9aa1a8", kasar=0.3, kilap=0.5), koleksi=kol)
    B.silinder("tutup_panci", 0.18, 0.035, (1.30, 1.55, 1.10),
               bahan=M.polos("tutup_panci_w", "#7e868e", kasar=0.3, kilap=0.5), koleksi=kol)
    for i in range(4):
        B.bola(f"uap_{i}", 0.045 + i * 0.012, (1.30 + (i % 2 - 0.5) * 0.05, 1.55, 1.22 + i * 0.11),
               (1, 1, 1.3), M.polos(f"uap_w{i}", "#ffffff", kasar=1.0), None, kol_tg)
    # rak piring dinding
    B.kotak("rak_dinding", (1.1, 0.24, 0.04), (0.15, 1.80, 2.05), 0.01, bahan=kayu, koleksi=kol)
    for i in range(4):
        B.silinder(f"piring_rak_{i}", 0.11, 0.02, (-0.25 + i * 0.27, 1.78, 2.18),
                   bahan=M.polos(f"piring_rak_w{i}", "#f6f1e7", kasar=0.35), koleksi=kol
                   ).rotation_euler = (math.radians(78), 0, 0)
    # lampu gantung hangat yang terlihat (sumber cahaya)
    B.silinder("kabel_lampu", 0.012, 0.75, (0, 0.15, 3.05),
               bahan=M.polos("kabel_w", "#3b332a"), koleksi=kol_tg)
    B.silinder("kap_lampu", 0.30, 0.26, (0, 0.15, 2.62), jari_atas=0.11,
               bahan=M.polos("kap_lampu_w", "#e8a13c", kasar=0.55), koleksi=kol, tutup=False)
    B.bola("bohlam", 0.075, (0, 0.15, 2.52), (1, 1, 1.15),
           M.cahaya("bohlam_w", "#fff0cc", 16), None, kol_tg)
    L["lampu"] = R.lampu_titik("lampu_gantung", (0, 0.15, 2.48), "#ffd29a", watt=55,
                               jari=0.07, koleksi=kol_tg)
    # kursi Abah (shot 27 anak kucing di bawahnya)
    kursi = B.kosong("kursi_abah", (-0.95, 0.30, 0), koleksi=kol)
    kursi.rotation_euler = (0, 0, math.radians(-12))
    B.kotak("dudukan_kursi", (0.58, 0.52, 0.07), (0, 0, 0.47), 0.02, bahan=kayu,
            induk=kursi, koleksi=kol)
    B.kotak("sandaran_kursi", (0.58, 0.07, 0.62), (0, 0.25, 0.82), 0.02, bahan=kayu,
            induk=kursi, koleksi=kol)
    for sx in (-0.24, 0.24):
        for sy in (-0.20, 0.20):
            B.kotak(f"kaki_kursi_{sx}_{sy}", (0.055, 0.055, 0.47), (sx, sy, 0.235), 0.012,
                    bahan=kayu, induk=kursi, koleksi=kol)
    B.kotak("bantal_kursi", (0.50, 0.44, 0.07), (0, 0, 0.54), 0.03,
            bahan=M.polos("bantal_w", "#c65b4e", kasar=0.85), induk=kursi, koleksi=kol)
    L["kursi"] = kursi
    # tanaman sudut + karpet
    _, daun = tanaman(kol, "tanaman_dapur", (-2.0, -0.55, 0), 0.7)
    L["daun"] += daun
    B.silinder("karpet", 0.85, 0.018, (0.1, -0.15, 0.012),
               bahan=M.polos("karpet_w", "#b8574a", kasar=0.9), koleksi=kol)
    return L


def teras(kol, kol_tg):
    L = {"daun": [], "kain": []}
    B.lantai("lantai_teras", 7, 6.5, (TX, 0.1, 0),
             bahan=M.polos("lantai_teras_w", "#cbb59a", kasar=0.8), koleksi=kol)
    dinding = M.polos("dinding_teras_w", "#f6e7ce", kasar=0.9)
    B.kotak("dinding_rumah", (7, 0.14, 3.6), (TX, 2.0, 1.8), 0.0, bahan=dinding, koleksi=kol)
    kayu = M.polos("kayu_teras_w", "#8f5c33", kasar=0.6)
    # pintu dapur dari luar + undakan
    B.kotak("bingkai_pintu_luar", (1.05, 0.10, 2.3), (TX, 1.90, 1.15), 0.02, bahan=kayu, koleksi=kol)
    pintu = B.kotak("daun_pintu_luar", (0.9, 0.06, 2.14), (TX - 0.30, 1.80, 1.07), 0.015,
                    bahan=M.polos("pintu_luar_w", "#a96f3e", kasar=0.6), koleksi=kol)
    pintu.rotation_euler = (0, 0, math.radians(-16))
    B.bola("gagang_luar", 0.035, (TX + 0.28, 1.72, 1.02), (1, 1, 1),
           M.polos("gagang_luar_w", "#8a8f96", kasar=0.35), None, kol)
    B.kotak("undakan", (1.3, 0.55, 0.14), (TX, 1.55, 0.07), 0.02,
            bahan=M.polos("undakan_w", "#b8a58c", kasar=0.85), koleksi=kol)
    # jendela samping + pot di ambang
    B.kotak("bingkai_jendela_luar", (1.1, 0.08, 1.15), (TX + 1.65, 1.92, 1.85), 0.02,
            bahan=kayu, koleksi=kol)
    B.bidang("kaca_luar", 0.96, 1.0, (TX + 1.65, 1.94, 1.85), (math.radians(90), 0, 0),
             M.cahaya("kaca_luar_w", "#ffe2ae", 1.2), None, kol_tg)
    # atap teras miring + tiang
    atap = B.kotak("atap_teras", (5.6, 2.2, 0.09), (TX, 1.05, 3.05), 0.02,
                   bahan=M.polos("atap_w", "#b8574a", kasar=0.8), koleksi=kol)
    atap.rotation_euler = (math.radians(14), 0, 0)
    for sx in (-2.4, 2.4):
        B.silinder(f"tiang_teras_{sx}", 0.055, 2.75, (TX + sx, 0.05, 1.37),
                   bahan=kayu, koleksi=kol)
    # jemuran kain tertiup angin pelan
    B.silinder("tali_jemuran", 0.008, 3.4, (TX - 0.4, 0.55, 2.35),
               bahan=M.polos("tali_w", "#6b5a48"), koleksi=kol_tg).rotation_euler = (
        0, math.radians(90), 0)
    for i, (dx, warna) in enumerate(((-1.55, "#7a9cc6"), (-0.85, "#f2e3c9"), (-0.15, "#e8a2a2"))):
        kain = B.kotak(f"kain_{i}", (0.58, 0.03, 0.72), (TX + dx, 0.55, 1.98), 0.01,
                       bahan=M.polos(f"kain_w{i}", warna, kasar=0.9), koleksi=kol)
        L["kain"].append(kain)
    # pot tanaman berlapis: depan, tengah, belakang
    for nama, lok, t in (("pot_depan_kiri", (TX - 1.55, -0.75, 0), 0.75),
                         ("pot_depan_kanan", (TX + 1.65, -0.85, 0), 0.65),
                         ("pot_pintu_kiri", (TX - 1.05, 1.45, 0), 0.55),
                         ("pot_pintu_kanan", (TX + 1.05, 1.45, 0), 0.6),
                         ("pot_besar_sembunyi", (TX - 1.85, 0.55, 0), 1.0)):
        _, daun = tanaman(kol, nama, lok, t)
        L["daun"] += daun
    # pagar + semak latar, langit pagi lewat dunia
    for i in range(9):
        B.kotak(f"pagar_{i}", (0.09, 0.05, 0.85), (TX - 2.6 + i * 0.65, -1.85, 0.42), 0.015,
                bahan=kayu, koleksi=kol)
    B.kotak("palang_pagar", (5.4, 0.05, 0.09), (TX, -1.85, 0.68), 0.015, bahan=kayu, koleksi=kol)
    for i, dx in enumerate((-2.2, -0.7, 0.9, 2.3)):
        B.bola(f"semak_{i}", 0.42, (TX + dx, -2.25, 0.38), (1.25, 0.9, 0.95),
               M.polos(f"semak_w{i}", "#5d9c5f", kasar=0.85), None, kol)
    # lampu teras kecil terlihat di dinding (cahaya hangat sore/malam)
    B.silinder("kap_lampu_teras", 0.13, 0.15, (TX + 0.85, 1.80, 2.45), jari_atas=0.07,
               bahan=M.polos("kap_teras_w", "#e8a13c", kasar=0.55), koleksi=kol, tutup=False)
    B.bola("bohlam_teras", 0.045, (TX + 0.85, 1.80, 2.38), (1, 1, 1),
           M.cahaya("bohlam_teras_w", "#fff0cc", 10), None, kol_tg)
    L["lampu"] = R.lampu_titik("lampu_teras", (TX + 0.85, 1.65, 2.35), "#ffd29a", watt=35,
                               jari=0.05, koleksi=kol_tg)
    return L


# ---------------------------------------------------------------- bangun
def bangun(folder, mutu="video"):
    folder = Path(folder)
    sc = R.kosongkan()
    R.atur(sc, mutu, D.FPS, garis=False)
    sc.cycles.samples = {"cepat": 12, "video": 20, "pratinjau": 32, "akhir": 64}[mutu]
    CL.atur(sc)
    sc.frame_start, sc.frame_end = 1, AKHIR
    kol = bpy.data.collections.new("benda")
    kol_tg = bpy.data.collections.new("hiasan")
    sc.collection.children.link(kol)
    sc.collection.children.link(kol_tg)
    R.dunia(sc, "#ffe6cc", 0.30)
    LD = dapur(kol, kol_tg)
    LT = teras(kol, kol_tg)

    kel = KC.buat(folder, kol, kol_tg, ("arga", "bunda", "abah", "nayla"))
    for nama, t in kel.items():
        WH.pasang(t, folder)
    # posisi awal shot 1; yang lain menunggu di luar frame dapur
    awal = {"bunda": (0.15, 0.55, 0), "arga": (-0.80, -0.55, 28),
            "abah": (1.85, -1.15, -30), "nayla": (-1.95, -1.15, 30)}
    G, J, SK, E = {}, {}, {}, {}
    for i, (nama, t) in enumerate(kel.items()):
        x, y, hadap = awal[nama]
        t.taruh(x, y, 0, math.radians(hadap), KC.SKALA[nama])
        G[nama] = GH.Gerak(t, 1, AKHIR, acak=3 + i * 2)
        J[nama] = JH.Jalan(G[nama])
        SK[nama] = SH.Siku(G[nama])
        E[nama] = EW.Ekspresi(t, 1, AKHIR, acak=3 + i * 2)
        E[nama].emosi(1, "netral")

    putri = kucing(kol, kol_tg)
    kunci(putri["akar"], 1, lokasi=(TX, 1.02, 0.14))
    anak = []
    for i, (dx, dy, warna) in enumerate(((-0.16, -0.05, "#f0a04e"), (0.02, -0.14, "#e8862e"),
                                         (0.18, -0.02, "#f7e3c2"))):
        a = kucing(kol, kol_tg, nama=f"anak{i}", skala=0.34, warna=warna)
        kunci(a["akar"], 1, lokasi=(-0.95 + dx, 0.18 + dy, 0.0),
              rotasi=(0, 0, math.radians(-20 + i * 25)))
        tampil(a["akar"], SF(27), AKHIR)
        anak.append(a)

    # ---- benda cerita
    p_ikan = piring(kol, "piring_ikan", "ikan")
    kunci(p_ikan, 1, lokasi=(TX - 0.42, 0.72, 0.0))
    tampil(p_ikan, SF(6), SF(19) - 1)
    p_sosis = piring(kol, "piring_sosis", "sosis")
    kunci(p_sosis, 1, lokasi=(TX + 0.45, 0.70, 0.0))
    tampil(p_sosis, SF(9), SF(19) - 1)
    p_nasi = piring(kol, "piring_nasi", "nasi")
    tampil(p_nasi, SF(13), SF(19) - 1)
    # tiga piring berjejer di lantai dapur (malam)
    baris = []
    for i, isi in enumerate(("ikan", "sosis", "nasi")):
        p = piring(kol, f"piring_baris_{isi}", isi)
        kunci(p, 1, lokasi=(0.55 + i * 0.42, 1.18, 0.0))
        tampil(p, SF(19), AKHIR)
        baris.append(p)
    # kantong makanan kucing setengah kosong
    kantong = B.kosong("kantong_makanan", (0, 0, 0), koleksi=kol)
    B.kotak("badan_kantong", (0.34, 0.16, 0.46), (0, 0, 0.23), 0.03,
            bahan=M.polos("kantong_w", "#e8b84b", kasar=0.7), induk=kantong, koleksi=kol)
    B.kotak("label_kantong", (0.26, 0.02, 0.20), (0, -0.085, 0.26), 0.008,
            bahan=M.polos("label_kantong_w", "#c65b4e", kasar=0.7), induk=kantong, koleksi=kol)
    B.bola("gambar_kucing_label", 0.055, (0, -0.10, 0.28), (1, 0.35, 1),
           M.polos("gambar_label_w", "#e8862e", kasar=0.7), kantong, kol)
    lipat = B.kotak("lipatan_kantong", (0.34, 0.15, 0.10), (0, 0.01, 0.47), 0.02,
                    bahan=M.polos("lipatan_w", "#d9a83c", kasar=0.75), induk=kantong, koleksi=kol)
    lipat.rotation_euler = (math.radians(18), 0, 0)
    for i in range(7):
        B.bola(f"butir_{i}", 0.022, (-0.11 + (i % 4) * 0.07, -0.03 + (i // 4) * 0.07, 0.455),
               (1, 1, 0.8), M.polos(f"butir_w{i}", "#8a5a33", kasar=0.9), kantong, kol)
    tampil(kantong, SF(24), AKHIR)
    # tisu Abah, gayung + air siraman
    tisu = B.kosong("tisu", (0, 0, 0), koleksi=kol)
    B.kotak("lembar_tisu", (0.16, 0.03, 0.18), (0, 0, 0), 0.01,
            bahan=M.polos("tisu_w", "#ffffff", kasar=0.9), induk=tisu, koleksi=kol)
    gayung = B.kosong("gayung", (0, 0, 0), koleksi=kol)
    B.silinder("mangkuk_gayung", 0.11, 0.13, (0, 0, 0), jari_atas=0.13,
               bahan=M.polos("gayung_w", "#7a9cc6", kasar=0.5), induk=gayung, koleksi=kol)
    B.kotak("gagang_gayung", (0.035, 0.30, 0.035), (0, 0.22, 0.05), 0.01,
            bahan=M.polos("gagang_gayung_w", "#7a9cc6", kasar=0.5), induk=gayung, koleksi=kol)
    air = B.silinder("air_siraman", 0.03, 0.55, (0, 0, 0), jari_atas=0.10,
                     bahan=M.kaca("air_w", "#bcd9ea", kasar=0.15), koleksi=kol_tg)
    tampil(air, D.F(D.KEJADIAN["siram"]), SF(19) - 1)
    bulu = []
    for i in range(6):
        b = B.bola(f"bulu_{i}", 0.016, (0.35 + i * 0.09, 0.25, 1.65 - i * 0.07), (1.6, 0.5, 0.35),
                   M.polos(f"bulu_w{i}", "#f7e3c2", kasar=0.9), None, kol_tg)
        tampil(b, SF(3), SF(4) - 1)
        bulu.append(b)

    def K(nama):
        return D.F(D.KEJADIAN[nama])

    # ================================================================ gerak per shot
    # 1-2 Bunda aturan, Arga foreground
    G["bunda"].lengan(K("aturan"), "R", (-95, 0, -8), durasi=14, tahan=70)
    SK["bunda"].tekuk(K("aturan"), "R", 55, durasi=14)
    E["bunda"].emosi(K("aturan"), "curiga")
    G["arga"].toleh(K("aturan"), -25, durasi=12)
    E["arga"].emosi(K("aturan"), "khawatir")
    G["bunda"].toleh(K("geleng"), 22, durasi=9)
    G["bunda"].toleh(K("geleng") + 12, -22, durasi=9)
    G["bunda"].toleh(K("geleng") + 24, 0, durasi=9)
    G["bunda"].lengan(K("geleng"), "L", (-55, 0, 55), durasi=12, tahan=55)
    G["bunda"].lengan(K("geleng"), "R", (-55, 0, -55), durasi=12, tahan=55)
    G["arga"].toleh(K("geleng") + 6, 0, durasi=12, tunduk=18)
    E["arga"].emosi(K("geleng"), "sedih")
    # 3 Abah bersin di dapur
    pindah(G["abah"], J["abah"], SF(3) - 2, (0.55, 0.45), -18)
    pindah(G["bunda"], J["bunda"], SF(3) - 2, (-1.85, -1.15), 20)
    pindah(G["arga"], J["arga"], SF(3) - 2, (-1.15, -0.75), 35)
    for f in (K("bersin_awal"), K("bersin_awal") + 34):
        G["abah"].condong(f - 8, maju=-8, durasi=8)
        G["abah"].condong(f, maju=34, durasi=6)
        G["abah"].condong(f + 10, maju=0, durasi=14)
        G["abah"].angguk(f, 16, durasi=10)
    G["abah"].lengan(K("bersin_awal") - 14, "R", (-105, 0, -18), durasi=12, tahan=85)
    SK["abah"].tekuk(K("bersin_awal") - 14, "R", 95, durasi=12)
    E["abah"].emosi(K("bersin_awal"), "khawatir")
    tampil(tisu, SF(3), SF(4) - 1)
    kunci(tisu, SF(3), lokasi=(0.38, 0.02, 1.42), rotasi=(0.3, 0.2, 0.4))
    kunci(tisu, K("bersin_awal"), lokasi=(0.40, 0.08, 1.36))
    kunci(tisu, K("bersin_awal") + 34, lokasi=(0.40, 0.08, 1.36))
    for i, b in enumerate(bulu):
        x0 = 0.30 + i * 0.10
        kunci(b, SF(3), lokasi=(x0, 0.30, 1.75 - i * 0.05))
        kunci(b, SF(4) - 1, lokasi=(x0 + 0.22, 0.05, 1.05 - i * 0.04),
              rotasi=(0, 0, 1.2 + i))
    # 4-5 kucing di pintu dapur teras (tokoh menunggu di dapur, di luar frame)
    # 6-7 Arga kasih ikan, berbisik
    pindah(G["arga"], J["arga"], SF(6) - 2, (TX - 0.78, 0.42), 62)
    jongkok(G["arga"], SF(6) + 2, tahan=SF(8) - SF(6) - 30)
    G["arga"].lengan(SF(6) + 8, "R", (-78, 0, -12), durasi=14, tahan=60)
    SK["arga"].tekuk(SF(6) + 8, "R", 18, durasi=14)
    G["arga"].toleh(K("ikan") + 22, -42, durasi=10)
    G["arga"].toleh(K("bisik") - 6, 18, durasi=10)
    G["arga"].lengan(K("bisik"), "L", (-92, 0, 26), durasi=10, tahan=48)
    SK["arga"].tekuk(K("bisik"), "L", 108, durasi=10)
    E["arga"].emosi(K("bisik"), "curiga")
    E["arga"].lirik(K("bisik"), -0.8, 0.1, tahan=42)
    # 8 kucing masih di sana (Arga mundur ke pintu)
    pindah(G["arga"], J["arga"], SF(8) - 2, (TX + 0.62, 1.42), -25)
    berdiri_lagi(G["arga"], SF(8))
    # 9-10 Nayla sosis
    pindah(G["nayla"], J["nayla"], SF(9) - 2, (TX - 0.80, 0.40), 64)
    jongkok(G["nayla"], SF(9) + 2, tahan=SF(11) - SF(9) - 30)
    G["nayla"].lengan(SF(9) + 8, "R", (-80, 0, -10), durasi=14, tahan=70)
    SK["nayla"].tekuk(SF(9) + 8, "R", 15, durasi=14)
    E["nayla"].emosi(K("sosis"), "senang")
    G["arga"].toleh(K("sosis"), -30, durasi=10)
    # 11-12 Arga protes, debat nama
    pindah(G["arga"], J["arga"], SF(11) - 2, (TX - 0.85, 0.05), 8)
    G["arga"].lengan(SF(11) + 4, "L", (-18, 0, 62), durasi=10, tahan=SF(13) - SF(11) - 30)
    G["arga"].lengan(SF(11) + 4, "R", (-18, 0, -62), durasi=10, tahan=SF(13) - SF(11) - 30)
    SK["arga"].tekuk(SF(11) + 4, "L", 78, durasi=10)
    SK["arga"].tekuk(SF(11) + 4, "R", 78, durasi=10)
    E["arga"].emosi(K("protes"), "kesal")
    G["arga"].toleh(K("protes") + 10, 28, durasi=8)
    G["arga"].toleh(K("protes") + 22, -28, durasi=8)
    pindah(G["arga"], J["arga"], SF(12) - 2, (TX - 0.72, 0.55), 68)
    pindah(G["nayla"], J["nayla"], SF(12) - 2, (TX + 0.72, 0.55), -68)
    berdiri_lagi(G["nayla"], SF(12))
    for f, sisi in ((K("debat"), "R"), (K("debat") + 38, "L"), (K("debat") + 76, "R")):
        G["arga"].lengan(f, sisi, (-72, 0, -20 if sisi == "R" else 20), durasi=10, tahan=22)
        SK["arga"].tekuk(f, sisi, 30, durasi=10)
    G["nayla"].lengan(K("debat") + 18, "L", (-66, 0, 24), durasi=10, tahan=30)
    E["nayla"].emosi(K("debat"), "curiga")
    # 13-15 Abah keluar bawa nasi telur, "Sini, Jenderal"
    pindah(G["abah"], J["abah"], SF(13) - 2, (TX, 1.38), 0)
    pindah(G["arga"], J["arga"], SF(13) - 2, (TX - 1.72, -0.15), 30)
    pindah(G["nayla"], J["nayla"], SF(13) - 2, (TX + 1.78, -0.20), -30)
    J["abah"].jalan(SF(13) + 6, (TX + 0.12, 0.72))
    G["abah"].lengan(SF(13) + 2, "L", (-62, 0, 14), durasi=12, tahan=SF(16) - SF(13) - 40)
    G["abah"].lengan(SF(13) + 2, "R", (-62, 0, -14), durasi=12, tahan=SF(16) - SF(13) - 40)
    SK["abah"].tekuk(SF(13) + 2, "L", 62, durasi=12)
    SK["abah"].tekuk(SF(13) + 2, "R", 62, durasi=12)
    kunci(p_nasi, SF(13), lokasi=(TX, 1.02, 0.92))
    kunci(p_nasi, SF(13) + 42, lokasi=(TX + 0.12, 0.38, 0.92))
    kunci(p_nasi, SF(14) + 26, lokasi=(TX + 0.12, 0.38, 0.55))
    kunci(p_nasi, SF(15), lokasi=(TX + 0.42, 0.62, 0.0))
    jongkok(G["abah"], SF(14) + 4, turun=0.34, condong=42, tahan=SF(16) - SF(14) - 34)
    G["abah"].lengan(K("jenderal") - 12, "R", (-84, 0, -16), durasi=16, tahan=70)
    SK["abah"].tekuk(K("jenderal") - 12, "R", 12, durasi=16)
    E["abah"].emosi(K("jenderal"), "ramah")
    # kucing mendekat lalu menggosok kepala ke tangan Abah
    kunci(putri["akar"], SF(13), lokasi=(TX, 1.02, 0.14))
    kunci(putri["akar"], SF(14) + 30, lokasi=(TX + 0.05, 0.78, 0.0))
    kunci(putri["akar"], SF(15) + 18, lokasi=(TX + 0.02, 0.55, 0.0),
          rotasi=(0, 0, math.radians(8)))
    kunci(putri["akar"], SF(16) - 1, lokasi=(TX + 0.02, 0.55, 0.0),
          rotasi=(0, 0, math.radians(-6)))
    # 16-17 saling pandang, Arga bingung
    pindah(G["arga"], J["arga"], SF(16) - 2, (TX - 0.48, -0.30), 42)
    pindah(G["nayla"], J["nayla"], SF(16) - 2, (TX + 0.48, -0.30), -42)
    E["arga"].emosi(K("saling_pandang"), "kaget")
    E["nayla"].emosi(K("saling_pandang"), "kaget")
    G["arga"].toleh(K("saling_pandang"), 38, durasi=7)
    G["nayla"].toleh(K("saling_pandang"), -38, durasi=7)
    pindah(G["arga"], J["arga"], SF(17) - 2, (TX - 0.55, -0.05), 18)
    E["arga"].emosi(SF(17) + 4, "bingung")
    G["arga"].lengan(SF(17) + 10, "R", (-88, 0, -30), durasi=12, tahan=55)
    SK["arga"].tekuk(SF(17) + 10, "R", 40, durasi=12)
    G["arga"].miring(SF(17) + 14, 10, durasi=12)
    # 18 Abah bersin, pura-pura menyiram
    pindah(G["abah"], J["abah"], SF(18) - 2, (TX + 0.95, 0.75), -28)
    berdiri_lagi(G["abah"], SF(18))
    G["abah"].condong(K("bersin") - 8, maju=-8, durasi=8)
    G["abah"].condong(K("bersin"), maju=36, durasi=6)
    G["abah"].condong(K("bersin") + 12, maju=6, durasi=16)
    G["abah"].angguk(K("bersin"), 18, durasi=10)
    G["abah"].lengan(K("siram") - 6, "R", (-96, 0, -22), durasi=14, tahan=60)
    SK["abah"].tekuk(K("siram") - 6, "R", 28, durasi=14)
    G["abah"].toleh(K("siram") + 18, 34, durasi=9)
    E["abah"].emosi(K("bersin"), "khawatir")
    tampil(gayung, K("siram") - 8, SF(19) - 1)
    kunci(gayung, K("siram") - 8, lokasi=(TX + 0.62, 0.38, 0.95), rotasi=(0.5, 0, -0.4))
    kunci(gayung, K("siram") + 30, lokasi=(TX + 0.58, 0.34, 1.0), rotasi=(0.9, 0, -0.5))
    kunci(air, K("siram"), lokasi=(TX + 0.88, 0.30, 0.62), rotasi=(0.35, 0, -0.25))
    kunci(putri["akar"], SF(18), lokasi=(TX - 0.25, 0.85, 0.0), rotasi=(0, 0, 0))
    # 19-22 malam dapur: Bunda masuk, tiga piring, menunjuk tiga arah
    pindah(G["bunda"], J["bunda"], SF(19) - 2, (1.25, 1.45), 0)
    pindah(G["arga"], J["arga"], SF(19) - 2, (-1.85, -1.15), 20)
    pindah(G["nayla"], J["nayla"], SF(19) - 2, (1.95, -1.15), -20)
    pindah(G["abah"], J["abah"], SF(19) - 2, (0.15, -1.35), 0)
    J["bunda"].jalan(SF(19) + 4, (0.78, 0.72))
    G["bunda"].toleh(K("bunda_malam") + 34, 0, durasi=12, tunduk=24)
    E["bunda"].emosi(K("bunda_malam") + 34, "curiga")
    kunci(putri["akar"], SF(19) - 1, lokasi=(0.05, 0.55, 0.0))
    pindah(G["bunda"], J["bunda"], SF(21) - 2, (0.30, 0.50), 0)
    pindah(G["arga"], J["arga"], SF(21) - 2, (-1.05, 1.05), 12)
    pindah(G["nayla"], J["nayla"], SF(21) - 2, (1.45, 1.10), -12)
    pindah(G["abah"], J["abah"], SF(21) - 2, (0.25, 1.30), 0)
    G["bunda"].lengan(K("tanya") - 6, "L", (-20, 0, 60), durasi=10, tahan=70)
    G["bunda"].lengan(K("tanya") - 6, "R", (-20, 0, -60), durasi=10, tahan=70)
    SK["bunda"].tekuk(K("tanya") - 6, "L", 80, durasi=10)
    SK["bunda"].tekuk(K("tanya") - 6, "R", 80, durasi=10)
    E["bunda"].emosi(K("tanya"), "marah")
    pindah(G["arga"], J["arga"], SF(22) - 2, (-0.95, 0.55), 10)
    pindah(G["nayla"], J["nayla"], SF(22) - 2, (0.95, 0.55), -10)
    pindah(G["abah"], J["abah"], SF(22) - 2, (0.0, 0.95), 0)
    pindah(G["bunda"], J["bunda"], SF(22) - 2, (-1.95, -1.05), 25)
    kunci(putri["akar"], SF(22) - 1, lokasi=(0.0, 0.05, 0.0))
    for nama, sisi, sudut in (("arga", "L", (-88, 0, 78)), ("nayla", "R", (-88, 0, -78)),
                              ("abah", "R", (-150, 0, -30))):
        G[nama].lengan(K("tunjuk"), sisi, sudut, durasi=7, tahan=62)
        SK[nama].tekuk(K("tunjuk"), sisi, 4, durasi=7)
        E[nama].emosi(K("tunjuk"), "kaget")
    G["arga"].toleh(K("tunjuk"), -40, durasi=7)
    G["nayla"].toleh(K("tunjuk"), 40, durasi=7)
    G["abah"].toleh(K("tunjuk"), 0, durasi=7, tunduk=-22)
    # 23-26 Bunda hela napas, lemari, kantong, Putri
    pindah(G["bunda"], J["bunda"], SF(23) - 2, (0.25, 0.50), 0)
    E["bunda"].emosi(K("napas"), "khawatir")
    G["bunda"].condong(K("napas"), maju=7, durasi=26)
    G["bunda"].angguk(K("napas") + 8, 9, durasi=26)
    pindah(G["bunda"], J["bunda"], SF(24) - 2, (-1.18, 1.02), 128)
    pindah(G["arga"], J["arga"], SF(24) - 2, (0.75, 0.65), -38)
    pindah(G["nayla"], J["nayla"], SF(24) - 2, (1.35, 0.95), -48)
    pindah(G["abah"], J["abah"], SF(24) - 2, (0.15, 1.05), -30)
    G["bunda"].lengan(K("lemari"), "R", (-86, 0, -24), durasi=14, tahan=66)
    SK["bunda"].tekuk(K("lemari"), "R", 20, durasi=14)
    kunci(LD["engsel_lemari"], K("lemari"), rotasi=(0, 0, 0))
    kunci(LD["engsel_lemari"], K("lemari") + 26, rotasi=(0, 0, math.radians(-108)))
    kunci(LD["engsel_lemari"], AKHIR, rotasi=(0, 0, math.radians(-108)))
    kunci(kantong, SF(24), lokasi=(-1.72, 1.42, 0.72))
    kunci(kantong, K("lemari") + 30, lokasi=(-1.30, 0.86, 0.78), rotasi=(0, 0, math.radians(20)))
    for nama in ("arga", "nayla", "abah"):
        E[nama].emosi(K("lemari") + 24, "kaget")
        G[nama].toleh(K("lemari") + 24, -34, durasi=9)
    pindah(G["bunda"], J["bunda"], SF(25) - 2, (-0.55, 0.55), 18)
    kunci(kantong, SF(25), lokasi=(-0.78, 0.18, 0.82), rotasi=(0, 0, math.radians(8)))
    kunci(kantong, SF(26) - 1, lokasi=(-0.78, 0.18, 0.82), rotasi=(0, 0, math.radians(-6)))
    pindah(G["bunda"], J["bunda"], SF(26) - 2, (-0.25, 0.42), 14)
    jongkok(G["bunda"], SF(26) + 2, turun=0.32, condong=34, tahan=SF(27) - SF(26) - 30)
    E["bunda"].emosi(K("putri"), "senang")
    G["bunda"].lengan(K("putri") + 16, "R", (-76, 0, -18), durasi=16, tahan=55)
    SK["bunda"].tekuk(K("putri") + 16, "R", 16, durasi=16)
    kunci(kantong, SF(26), lokasi=(-0.62, 0.10, 0.45), rotasi=(0, 0, math.radians(6)))
    kunci(putri["akar"], SF(26) - 1, lokasi=(0.28, 0.30, 0.0), rotasi=(0, 0, math.radians(-24)))
    kunci(putri["akar"], SF(26) + 34, lokasi=(0.02, 0.22, 0.0), rotasi=(0, 0, math.radians(18)))
    for nama in ("arga", "nayla", "abah"):
        E[nama].emosi(K("putri") + 10, "senang")
    # 27 pagi: bawah kursi Abah, anak kucing; kaki Abah & Arga di tepi frame
    pindah(G["abah"], J["abah"], SF(27) - 2, (-1.75, -0.35), 55)
    pindah(G["arga"], J["arga"], SF(27) - 2, (-0.10, -0.55), -48)
    pindah(G["bunda"], J["bunda"], SF(27) - 2, (1.95, -1.15), -20)
    pindah(G["nayla"], J["nayla"], SF(27) - 2, (-2.05, 1.15), 30)
    kunci(putri["akar"], SF(27) - 1, lokasi=(-0.95, 0.30, 0.0), rotasi=(0, 0, math.radians(96)))
    kunci(kantong, SF(27), lokasi=(0.65, 0.95, 0.0))

    # ---- bibir sinkron dialog (hanya bila vo.mp3 ada di folder)
    label_ke_nama = {"ARGA": "arga", "KAK NAYLA": "nayla", "ABAH": "abah", "BUNDA": "bunda"}
    vo = FOLDER / D.VO
    if vo.exists():
        suara = MS.Suara(str(vo))
        for k in D.KALIMAT:
            nama = label_ke_nama.get(k.get("label") or "")
            if nama:
                u = MS.Ucapan(suara, nama, k["mulai"], k["selesai"], k["teks"])
                f0, f1 = u.rentang_frame(D.FPS)
                G[nama].bicara_kepala(f0, f1)
                E[nama].bicara(u)
    for nama in kel:
        SK[nama].tanam([J[nama]])
        E[nama].kedip_otomatis()
        E[nama].tanam()
        CL.bayang_kontak(kel[nama], kol_tg, kuat=0.45)

    # ---- gerak kucing terus-menerus: napas, ekor bengkok melambai, kepala, kedip
    for f in range(1, AKHIR + 1, 3):
        t = f / D.FPS
        kunci(putri["ekor"], f, rotasi=(0, 0, 0.30 * math.sin(t * 2.1)))
        kunci(putri["ujung"], f, rotasi=(0.22 * math.sin(t * 2.1 + 0.7), 0,
                                         0.35 * math.sin(t * 2.1 + 0.4)))
        kunci(putri["kepala"], f, rotasi=(0.05 * math.sin(t * 0.9),
                                          0.04 * math.sin(t * 1.3 + 1.0),
                                          0.14 * math.sin(t * 0.55)))
        s = 1.0 + 0.025 * math.sin(t * 2.6)
        kunci(putri["badan"], f, skala=(1.05 * s, 1.15, 0.95 * s))
        kedip = 0.12 if (f % 97) in (0, 3) else 1.25
        for m in putri["mata"].values():
            kunci(m, f, skala=(1, 0.55, kedip))
    for i, a in enumerate(anak):
        for f in range(SF(27), AKHIR + 1, 3):
            t = f / D.FPS
            kunci(a["kepala"], f, rotasi=(0.10 * math.sin(t * 3.1 + i * 2.0), 0,
                                          0.16 * math.sin(t * 2.3 + i)))
            kunci(a["ekor"], f, rotasi=(0, 0, 0.4 * math.sin(t * 3.4 + i * 1.7)))
    # ---- latar bergerak: tirai, kain jemuran, daun (angin pelan)
    for i, ob in enumerate(LD["tirai"] + LT["kain"]):
        r0 = tuple(ob.rotation_euler)
        for f in range(1, AKHIR + 1, 6):
            ob.rotation_euler = (r0[0] + 0.045 * math.sin(f / D.FPS * 1.15 + i * 1.7),
                                 r0[1], r0[2] + 0.03 * math.sin(f / D.FPS * 0.9 + i))
            ob.keyframe_insert("rotation_euler", frame=f)
    for i, ob in enumerate(LD["daun"] + LT["daun"]):
        r0 = tuple(ob.rotation_euler)
        for f in range(1, AKHIR + 1, 6):
            ob.rotation_euler = (r0[0] + 0.035 * math.sin(f / D.FPS * 1.35 + i),
                                 r0[1] + 0.03 * math.sin(f / D.FPS * 1.1 + 2 * i), r0[2])
            ob.keyframe_insert("rotation_euler", frame=f)

    # ---- cahaya lembut hangat; lampu terlihat jadi sumber utama dapur/teras
    CL.pasang_lampu((0, 0.2, 0.6), arah_jendela=(-0.9, -0.5), tinggi=2.6, kuat=0.9,
                    koleksi=kol_tg)
    CL.pasang_lampu((TX, 0.6, 0.4), arah_jendela=(0.8, -0.6), tinggi=2.8, kuat=1.05,
                    koleksi=kol_tg)

    # ================================================================ kamera 27 shot
    # (lokasi awal, lokasi akhir, sasaran, lensa, fstop)
    KAM = [
        ((0.55, -3.35, 1.62), (0.40, -3.0, 1.58), (-0.1, 0.3, 1.12), 32, 2.8),
        ((0.42, -1.55, 1.56), (0.36, -1.42, 1.54), (0.15, 0.55, 1.42), 36, 1.8),
        ((-0.55, -2.15, 1.52), (-0.45, -1.95, 1.50), (0.45, 0.45, 1.30), 34, 2.2),
        ((TX - 1.5, -3.9, 1.65), (TX - 0.9, -3.65, 1.60), (TX, 0.9, 0.75), 30, 3.2),
        ((TX + 0.42, -0.55, 0.62), (TX + 0.34, -0.42, 0.58), (TX, 0.92, 0.48), 38, 1.8),
        ((TX - 1.85, -1.75, 1.05), (TX - 1.65, -1.55, 0.98), (TX - 0.35, 0.55, 0.55), 34, 2.2),
        ((TX - 1.25, -0.85, 1.02), (TX - 1.12, -0.72, 1.0), (TX - 0.72, 0.45, 0.92), 36, 1.8),
        ((TX + 1.65, -3.55, 1.55), (TX + 1.35, -3.35, 1.52), (TX, 0.95, 0.70), 31, 3.0),
        ((TX - 1.80, -1.70, 1.02), (TX - 1.60, -1.52, 0.96), (TX - 0.30, 0.55, 0.55), 34, 2.2),
        ((TX - 1.20, -0.80, 0.98), (TX - 1.08, -0.68, 0.96), (TX - 0.55, 0.55, 0.85), 36, 1.8),
        ((TX - 0.85, -2.05, 1.42), (TX - 0.82, -1.88, 1.40), (TX - 0.85, 0.05, 1.22), 34, 2.0),
        ((TX, -2.55, 1.30), (TX, -2.35, 1.27), (TX, 0.55, 0.95), 33, 2.4),
        ((TX - 1.35, -3.45, 1.58), (TX - 1.05, -3.25, 1.55), (TX + 0.1, 0.9, 0.95), 31, 3.0),
        ((TX - 1.15, -1.55, 0.95), (TX - 1.0, -1.38, 0.90), (TX + 0.1, 0.65, 0.70), 34, 2.2),
        ((TX - 0.95, -0.95, 0.92), (TX - 0.85, -0.82, 0.90), (TX + 0.05, 0.55, 0.78), 36, 1.8),
        ((TX, -1.85, 1.38), (TX, -1.70, 1.36), (TX, -0.25, 1.28), 35, 1.9),
        ((TX - 1.30, -1.35, 1.35), (TX - 1.18, -1.22, 1.33), (TX - 0.55, 0.0, 1.28), 36, 1.8),
        ((TX + 0.15, -2.35, 1.45), (TX + 0.05, -2.15, 1.42), (TX + 0.85, 0.70, 1.10), 33, 2.4),
        ((-0.65, -3.30, 1.60), (-0.45, -3.05, 1.56), (0.55, 0.8, 1.05), 31, 2.8),
        ((0.72, -0.55, 0.40), (0.78, -0.30, 0.36), (0.78, 1.15, 0.14), 36, 2.0),
        ((0.55, -1.70, 1.56), (0.48, -1.56, 1.54), (0.30, 0.55, 1.40), 35, 1.9),
        ((0.0, -3.55, 1.62), (0.0, -3.38, 1.60), (0.0, 0.55, 1.05), 30, 3.0),
        ((0.48, -1.62, 1.54), (0.42, -1.50, 1.52), (0.25, 0.50, 1.40), 36, 1.8),
        ((-2.15, -1.55, 1.45), (-1.95, -1.38, 1.42), (-1.25, 1.05, 1.10), 33, 2.4),
        ((-1.48, -1.00, 1.06), (-1.38, -0.88, 1.04), (-0.70, 0.25, 0.95), 36, 1.8),
        ((-1.05, -2.35, 1.35), (-0.92, -2.15, 1.30), (-0.10, 0.45, 0.85), 33, 2.4),
        ((-0.95, -1.95, 0.55), (-0.95, -1.45, 0.46), (-0.95, 0.28, 0.26), 35, 2.0),
    ]
    rencana = []
    for i, (a, b, sas, lensa, fstop) in enumerate(KAM):
        kam = R.Kamera(f"k_shot{i + 1:02d}", a, sas, lensa=lensa, fstop=fstop)
        f0 = SF(i + 1)
        f1 = SF(i + 2) - 1 if i + 1 < len(KAM) else AKHIR
        GH.KameraHalus(kam, acak=i + 1).shot(f0, max(f0 + 1, f1), a, b, sas)
        KH.KameraHidup(kam, acak=i + 1).fokus(f0, Vector(sas)).tanam(f0, max(f0 + 1, f1))
        rencana.append((f0, kam))
    KH.pasang_potongan(sc, rencana)
    sc.frame_set(1)
    return sc


def kamera_sampul(sc):
    """Sampul: Bunda jongkok + Putri di dapur hangat, lampu gantung terlihat."""
    return R.Kamera("k_sampul", (-1.15, -2.15, 1.25), (-0.05, 0.35, 0.85), lensa=31, fstop=2.0)
