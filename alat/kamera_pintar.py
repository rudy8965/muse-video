"""Kamera pintar: posisi kamera dihitung dari letak wajah tokoh yang sebenarnya di setiap shot.

Ini cara Claude menaruh kamera di video Arga (contoh: video Mukaku Jadi Stiker WA bagian 3). Jangan menulis
koordinat kamera dengan tangan: tokoh bergerak, jadi kamera dengan angka tetap mudah berakhir di belakang
kepala, di dalam badan, atau terlalu dekat. Alat ini mencari sudut terdekat dari yang diminta yang wajahnya
tidak tertutup benda, setinggi mata, dengan lensa potret 30 sampai 40 mm.

Pakai di adegan.py, SESUDAH semua gerak tokoh ditanam (tanam()) dan SEBELUM cahaya_terang.terapkan(sc):

    from kamera_pintar import Sutradara
    S = Sutradara(sc)
    S.shot("1a", f0, f1).lebar(dari=(0.4, -4.0, 1.6), ke=(0.0, 0.5, 1.0))     # pembuka: tempat dan tokoh kecil
    S.shot("1b", f0, f1).depan(bunda, ukuran="dekat", sudut=20)              # close-up wajah Bunda
    S.shot("2", f0, f1).dua(arga, nayla, sudut=-10)                          # dua tokoh, dua wajah terlihat
    S.shot("3", f0, f1).balik_bahu(dari=bunda, ke=arga)                      # dari balik bahu Bunda ke wajah Arga
    S.shot("4", f0, f1).benda(piring, lebar=0.5, tinggi=0.35)                # sisipan benda (tulis "4" di SHOT_BENDA)
    S.shot("5", f0, f1).depan(abah, ukuran="bahu", dorong=True)              # dorong pelan ke wajah
    S.selesai()

Ukuran (lebar gambar di wajah tokoh): "dekat" 0,95 m (kepala dan bahu), "bahu" 1,25 m, "setengah" 1,7 m
(setengah badan), "penuh" 2,5 m (seluruh badan). Kepala keluarga Arga lebarnya 0,66 m.
sudut: 0 = tepat dari depan wajah, positif = kamera berputar ke kiri tokoh (dilihat dari atas), derajat.
tinggi: geser kamera di atas (+) atau di bawah (-) garis mata, dalam pecahan jarak (0,1 = sedikit dari atas).

Setiap shot otomatis: gerak kamera halus (dorong pelan 5%), goyang tangan sangat kecil, fokus ke wajah,
lalu potongan kamera dipasang sebagai penanda timeline. Kamera bernama k_<kode>, sehingga laporan
pemeriksa (alat/periksa.py) memakai kode shot dari storyboard.
"""
import math

import bpy
from mathutils import Euler, Vector

from arga import render as R, gerak_halus as GH, kamera_hidup as KH

UKURAN = {"dekat": 0.95, "bahu": 1.25, "setengah": 1.7, "penuh": 2.5}
SENSOR_LEBAR = 36.0 * 1080 / 1920      # potret 1080x1920, sensor_fit AUTO: 36 mm di sisi tinggi


def _jarak_untuk(lebar, lensa):
    return lebar * lensa / SENSOR_LEBAR


def _nama(t):
    return t.nama if hasattr(t, "nama") else t.name.replace("_kepala", "")


def _kepala(t):
    return t.kepala if hasattr(t, "kepala") else t


def _milik(ob, nama):
    o = ob
    while o is not None:
        if o.name.startswith(nama + "_") or o.name == nama:
            return True
        o = o.parent
    return False


class Sutradara:
    def __init__(self, sc, goyang=0.004):
        self.sc = sc
        self.goyang = goyang
        self.rencana = []
        self.hidup = []
        self.kode = set()

    # ------------------------------------------------------------ titik
    def wajah(self, t, f):
        """Titik wajah tokoh di dunia pada frame f (di antara mata dan mulut)."""
        self.sc.frame_set(f)
        if hasattr(t, "ukuran_kepala"):
            return Vector(KH.wajah(t)(f))
        kep = _kepala(t)
        pipi = [c for c in kep.children_recursive if c.name.endswith("_pipi")]
        if pipi:   # tokoh keluarga Arga yang dibaca dari adegan (tanpa objek Tokoh)
            return pipi[0].matrix_world @ Vector((0, 0, -0.04 * pipi[0].dimensions.y))
        return kep.matrix_world @ Vector((0, -0.15, 0))

    def hadap(self, t, f):
        """Arah wajah tokoh (mendatar) pada frame f."""
        self.sc.frame_set(f)
        a = _kepala(t).matrix_world.to_3x3() @ Vector((0, -1, 0))
        a.z = 0
        return a.normalized() if a.length > 1e-6 else Vector((0, -1, 0))

    def _kena(self, dari, ke):
        dg = bpy.context.evaluated_depsgraph_get()
        arah = Vector(ke) - Vector(dari)
        jarak = arah.length
        ada, lok, _, _, ob, _ = self.sc.ray_cast(dg, Vector(dari), arah.normalized(), distance=jarak + 0.05)
        if not ada:
            return None, jarak
        return ob, (lok - Vector(dari)).length

    def bersih(self, cam, titik, nama, lebar=0.3):
        """0..1: seberapa bebas pandangan dari cam ke wajah (beberapa titik di sekitar wajah)."""
        baik = total = 0
        w = Vector(titik)
        maju = (w - Vector(cam)).normalized()
        kanan = maju.cross(Vector((0, 0, 1)))
        kanan = kanan.normalized() if kanan.length > 1e-6 else Vector((1, 0, 0))
        atas = kanan.cross(maju).normalized()
        for dx in (-lebar, 0.0, lebar):
            for dz in (-0.22, 0.0, 0.18):
                p = w + kanan * dx + atas * dz
                ob, d = self._kena(cam, p)
                total += 1
                if ob is None or (nama and _milik(ob, nama)) or d > (p - Vector(cam)).length - 0.12:
                    baik += 1
                elif dx == 0.0 and dz == 0.0:
                    return 0.0
        return baik / total

    def _kepala_semua(self):
        if not hasattr(self, "_kpl"):
            self._kpl = [o for o in bpy.data.objects if o.type == "EMPTY" and o.name.endswith("_kepala")
                         and any(c.type == "MESH" for c in o.children_recursive)]
        return self._kpl

    def ganggu(self, cam, sasaran, subjek, lensa=34.0):
        """Hukuman 0..1 untuk posisi kamera: kepala tokoh lain menempel lensa atau tampak besar di depan
        gambar, atau benda tepat di depan lensa. 1 = tolak."""
        cam, sasaran = Vector(cam), Vector(sasaran)
        maju = (sasaran - cam)
        if maju.length < 1e-6:
            return 1.0
        maju.normalize()
        kanan = maju.cross(Vector((0, 0, 1)))
        kanan = kanan.normalized() if kanan.length > 1e-6 else Vector((1, 0, 0))
        atas = kanan.cross(maju).normalized()
        th, tv = (SENSOR_LEBAR / 2) / lensa, 18.0 / lensa
        hukum = 0.0
        for k in self._kepala_semua():
            n = k.name[:-7]
            if n in subjek:
                continue
            s = k.matrix_world.to_scale()
            if min(abs(s.x), abs(s.y), abs(s.z)) < 0.01:
                continue
            p = k.matrix_world @ Vector((0, 0, 0.3))
            v = p - cam
            if v.length < 0.55:
                return 1.0
            z = v.dot(maju)
            if z <= 0.05:
                continue
            r = 0.4 * max(abs(s.x), abs(s.z))
            if abs(v.dot(kanan)) - r < th * z and abs(v.dot(atas)) - r < tv * z:
                besar = (2 * r) / (2 * tv * z)
                if besar > 0.6:
                    return 1.0
                if besar > 0.3:
                    hukum = max(hukum, 0.7)
        ob, d = self._kena(cam, sasaran)
        if ob is not None and d < 0.35 and not any(_milik(ob, n) for n in subjek):
            return 1.0
        return hukum

    def _di_dalam(self, cam):
        """True kalau titik kamera berada di dalam benda tertutup."""
        dg = bpy.context.evaluated_depsgraph_get()
        for arah in (Vector((0, 0, 1)), Vector((1, 0, 0)), Vector((0, 1, 0))):
            ada, _, normal, _, _, _ = self.sc.ray_cast(dg, Vector(cam), arah, distance=30.0)
            if ada and normal.dot(arah) > 0.2:
                return True
        return False

    def cari(self, f0, f1, sasaran_fn, nama, arah0, jarak, sudut=0.0, tinggi=0.0, subjek=None, lensa=34.0,
             coba=(0, 15, -15, 30, -30, 45, -45, 60, -60, 75, -75, 90, -90)):
        """Cari posisi kamera terbaik di sekitar arah yang diminta. Mengembalikan (posisi, skor)."""
        fm = (f0 + f1) // 2
        terbaik = None
        for ds in coba:
            for kj in (1.0, 0.85, 0.7):
                arah = arah0.copy()
                arah.rotate(Euler((0, 0, math.radians(sudut + ds))))
                self.sc.frame_set(fm)
                pusat = Vector(sasaran_fn(fm))
                d = jarak * kj
                cam = pusat + arah * d + Vector((0, 0, tinggi * d))
                if self._di_dalam(cam):
                    continue
                skor = 0.0
                hukum = 0.0
                for fr in sorted(set((min(f1, f0 + 2), fm, max(f0, f1 - 2)))):
                    self.sc.frame_set(fr)
                    skor += self.bersih(cam, sasaran_fn(fr), nama)
                    hukum = max(hukum, self.ganggu(cam, sasaran_fn(fr), subjek or ([nama] if nama else []), lensa))
                if hukum >= 1.0:
                    continue
                skor = skor / 3 - hukum - abs(ds) / 500 - (1 - kj) / 6
                if terbaik is None or skor > terbaik[1]:
                    terbaik = (cam, skor, kj)
                if skor > 0.97 - abs(ds) / 500 - (1 - kj) / 6:
                    break
            if terbaik and terbaik[1] > 0.9:
                break
        if terbaik is not None and terbaik[1] < 0.6:
            print(f"[kamera] PERINGATAN: tidak ada sudut yang bersih (skor {terbaik[1]:.2f}); ubah sudut, ukuran atau posisi tokoh", flush=True)
        if terbaik is None:
            print("[kamera] PERINGATAN: semua posisi kamera di dalam benda atau menempel tokoh lain", flush=True)
            arah = arah0.copy()
            arah.rotate(Euler((0, 0, math.radians(sudut))))
            pusat = Vector(sasaran_fn(fm))
            terbaik = (pusat + arah * jarak, 0.0, 1.0)
        return terbaik

    # ------------------------------------------------------------ shot
    def shot(self, kode, f0, f1):
        kode = str(kode)
        if kode in self.kode:
            raise ValueError(f"kode shot {kode} dipakai dua kali")
        self.kode.add(kode)
        return _Shot(self, kode, int(f0), int(f1))

    def selesai(self):
        """Tanam semua gerak kamera dan pasang potongan kamera di timeline."""
        for kh, f0, f1 in self.hidup:
            kh.tanam(f0, f1)
        self.rencana.sort(key=lambda x: x[0])
        KH.pasang_potongan(self.sc, self.rencana)
        self.sc.frame_set(self.sc.frame_start)
        return self.rencana


class _Shot:
    def __init__(self, sd, kode, f0, f1):
        self.sd, self.kode, self.f0, self.f1 = sd, kode, f0, f1

    def _pasang(self, dari, sasaran, lensa, fstop, fokus, dorong=False, ke=None, sasaran_ke=None, lensa_akhir=None):
        sd = self.sd
        dari, sasaran = Vector(dari), Vector(sasaran)
        if ke is None:
            ke = dari + (sasaran - dari) * (0.1 if dorong else 0.05)
        k = R.Kamera("k_" + self.kode, tuple(dari), tuple(sasaran), lensa=lensa, fstop=fstop)
        GH.KameraHalus(k, acak=len(sd.rencana), goyang=sd.goyang).shot(
            self.f0, self.f1, tuple(dari), tuple(ke), tuple(sasaran), tuple(sasaran_ke) if sasaran_ke is not None else None)
        kh = KH.KameraHidup(k, acak=len(sd.rencana))
        kh.fokus(self.f0, fokus, durasi=1)
        if lensa_akhir:
            kh.dorong(self.f0 + 6, lensa_akhir, durasi=max(8, self.f1 - self.f0 - 12))
        sd.hidup.append((kh, self.f0, self.f1))
        sd.rencana.append((self.f0, k))
        print(f"[kamera] {self.kode}: frame {self.f0}-{self.f1}", flush=True)
        return k

    def depan(self, t, ukuran="dekat", sudut=0.0, tinggi=0.04, lensa=34, fstop=2.0, dorong=False):
        """Wajah satu tokoh dari depan atau serong (sudut). Kepala dan bahu utuh."""
        sd = self.sd
        fm = (self.f0 + self.f1) // 2
        lebar = UKURAN.get(ukuran, ukuran) if isinstance(ukuran, str) else float(ukuran)
        jarak = _jarak_untuk(lebar, lensa)
        arah0 = sd.hadap(t, fm)
        cam, skor, kj = sd.cari(self.f0, self.f1, lambda f: sd.wajah(t, f), _nama(t), arah0, jarak, sudut, tinggi, lensa=lensa)
        w = sd.wajah(t, fm)
        print(f"[kamera] {self.kode}: depan {_nama(t)} skor {skor:.2f}", flush=True)
        return self._pasang(cam, w + Vector((0, 0, -0.06 * lebar)), lensa, fstop,
                            KH.wajah(t) if hasattr(t, "ukuran_kepala") else tuple(w), dorong=dorong,
                            lensa_akhir=lensa * 1.12 if dorong else None)

    def dua(self, t1, t2, sudut=0.0, tinggi=0.08, lensa=30, fstop=2.4, sisa=0.9):
        """Dua tokoh dalam satu gambar, kamera di sisi yang membuat kedua wajah terlihat."""
        sd = self.sd
        fm = (self.f0 + self.f1) // 2
        w1, w2 = sd.wajah(t1, fm), sd.wajah(t2, fm)
        arah0 = sd.hadap(t1, fm) + sd.hadap(t2, fm)
        garis = (w2 - w1)
        garis.z = 0
        tegak = Vector((-garis.y, garis.x, 0)).normalized() if garis.length > 1e-6 else Vector((0, -1, 0))
        if arah0.length < 0.3:
            arah0 = tegak
        if tegak.dot(arah0) < 0:
            tegak = -tegak
        arah0 = (arah0.normalized() + tegak).normalized()
        lebar = (w2 - w1).length + sisa
        jarak = _jarak_untuk(lebar, lensa)

        def tengah(f):
            return (sd.wajah(t1, f) + sd.wajah(t2, f)) / 2

        cam, skor, _ = sd.cari(self.f0, self.f1, tengah, None, arah0, jarak, sudut, tinggi, subjek=[_nama(t1), _nama(t2)], lensa=lensa)
        print(f"[kamera] {self.kode}: dua {_nama(t1)}+{_nama(t2)} skor {skor:.2f}", flush=True)
        c = tengah(fm)
        return self._pasang(cam, c + Vector((0, 0, -0.1)), lensa, fstop, tuple(c))

    def balik_bahu(self, dari, ke, sisi=1, lensa=35, fstop=2.0, mundur=0.55, samping=0.4):
        """Dari balik bahu tokoh 'dari' ke wajah tokoh 'ke'. Kepala 'dari' di tepi gambar, wajah 'ke' jelas."""
        sd = self.sd
        fm = (self.f0 + self.f1) // 2
        wd, wk = sd.wajah(dari, fm), sd.wajah(ke, fm)
        maju = wk - wd
        maju.z = 0
        maju.normalize()
        kanan = maju.cross(Vector((0, 0, 1))).normalized()
        terbaik = None
        for m in (mundur, mundur + 0.2, mundur + 0.4):
            for sp in (samping, samping + 0.15, samping - 0.1):
                for s in (sisi, -sisi):
                    cam = wd - maju * m + kanan * sp * s + Vector((0, 0, 0.12))
                    if sd._di_dalam(cam):
                        continue
                    skor = sd.bersih(cam, sd.wajah(ke, fm), _nama(ke))
                    skor -= sd.ganggu(cam, wk, [_nama(dari), _nama(ke)], lensa)
                    # kepala 'dari' tidak boleh menutupi lebih dari tepi gambar
                    if (cam - wd).length < 0.45:
                        skor -= 1.0
                    if terbaik is None or skor > terbaik[1]:
                        terbaik = (cam, skor)
        print(f"[kamera] {self.kode}: balik bahu {_nama(dari)} -> {_nama(ke)} skor {terbaik[1]:.2f}", flush=True)
        return self._pasang(terbaik[0], wk + Vector((0, 0, -0.05)), lensa, fstop,
                            KH.wajah(ke) if hasattr(ke, "ukuran_kepala") else tuple(wk))

    def benda(self, ob, lebar=0.5, sudut=0.0, tinggi=0.35, lensa=40, fstop=2.8, arah=None):
        """Sisipan benda (piring, surat, HP). Tulis kodenya di SHOT_BENDA di data.py."""
        sd = self.sd
        fm = (self.f0 + self.f1) // 2
        sd.sc.frame_set(fm)

        def pusat(f):
            sd.sc.frame_set(f)
            mw = ob.matrix_world
            pts = [mw @ Vector(c) for c in ob.bound_box] if ob.type == "MESH" else [mw.translation]
            return sum(pts, Vector()) / len(pts)

        if arah is None:
            arah = ob.matrix_world.to_3x3() @ Vector((0, -1, 0))
            arah.z = 0
            arah = arah.normalized() if arah.length > 1e-6 else Vector((0, -1, 0))
        jarak = _jarak_untuk(lebar, lensa)
        cam, skor, _ = sd.cari(self.f0, self.f1, pusat, ob.name, Vector(arah), jarak, sudut, tinggi, lensa=lensa)
        p = pusat(fm)
        return self._pasang(cam, p, lensa, fstop, tuple(p))

    def lebar(self, dari, ke, lensa=26, fstop=5.6, dari_akhir=None):
        """Shot pembuka atau shot tempat: posisi ditentukan sendiri, tokoh kecil di dunia berlapis."""
        return self._pasang(dari, ke, lensa, fstop, tuple(ke), ke=dari_akhir)

    def bebas(self, dari, sasaran, lensa=34, fstop=2.0, fokus=None, dari_akhir=None, sasaran_akhir=None):
        """Posisi bebas. Pemeriksa tetap mengecek hasilnya."""
        return self._pasang(dari, sasaran, lensa, fstop, fokus or tuple(sasaran), ke=dari_akhir, sasaran_ke=sasaran_akhir)
