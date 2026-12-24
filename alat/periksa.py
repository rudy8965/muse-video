"""Pemeriksa otomatis adegan (dijalankan di dalam Blender, sesudah bangun()).

Mengecek setiap shot (potongan kamera di timeline) sebelum render, dengan ukuran geometri adegan,
bukan tebakan dari gambar. Hasilnya: GAGAL (harus diperbaiki sebelum render), PERINGATAN (periksa
sendiri di still), atau LOLOS.

Yang dicek per shot (aturan Xb, lihat ATURAN.md dan PANDUAN-SHOT.md):
  - kamera tidak berada di dalam benda atau tokoh, dan tidak menempel benda
  - ada wajah tokoh yang terlihat dari depan dan tidak tertutup benda (kecuali shot benda di data.SHOT_BENDA)
  - belakang kepala tidak memenuhi gambar
  - kepala tidak terpotong di atas dan tidak terlalu dekat (kepala dan bahu utuh)
  - mata tokoh benar-benar di depan wajah (bukan tertinggal di dalam kepala) dan tidak hilang
  - kepala setiap tokoh yang terlihat bergerak, dan ada latar yang bergerak
  - ada sumber cahaya (lampu, bohlam, jendela) yang terlihat di gambar
  - framing berbeda dari shot sebelumnya, satu tata letak paling banyak 2 kali
  - lama shot wajar (sekitar 1 sampai 4,5 detik)

Cara kerja tokoh yang dikenali: objek kosong bernama <nama>_kepala (keluarga Arga dan tokoh buatan
sendiri). Wajah menghadap sumbu -Y lokal kepala. Lapisan mata keluarga Arga bernama <nama>_hmata_*.

Dipakai oleh alat/_blender.py:  hasil = periksa.semua(sc, data, folder_video)
"""
import json
import math
import re
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

LAPIS = re.compile(r"_(h?mata|h?alis|h?mulut|pipi|kacamata|kilau)")
MATA = re.compile(r"_(hmata_|mata_)")
BAGIAN_MATA = re.compile(r"(mata|eye)", re.I)

# ambang (pecahan tinggi gambar)
KEPALA_KECIL = 0.05      # kepala lebih kecil dari ini dianggap latar, tidak dicek wajahnya
KEPALA_DEKAT = 0.85      # wajah lebih besar dari ini: terlalu dekat (GAGAL)
KEPALA_RAPAT = 0.65      # di atas ini: sangat dekat, paling banyak satu per bagian (PERINGATAN)
BELAKANG_BESAR = 0.30    # belakang kepala sebesar ini menutupi gambar
SUDUT_DEPAN = 80.0       # wajah dianggap terlihat kalau sudut wajah-ke-kamera di bawah ini
SUDUT_BELAKANG = 115.0   # di atas ini: kamera melihat belakang kepala


# ------------------------------------------------------------------ bantuan
def _keturunan(ob):
    for c in ob.children:
        yield c
        yield from _keturunan(c)


def _milik(ob, akar):
    o = ob
    while o is not None:
        if o == akar:
            return True
        o = o.parent
    return False


def _akar_tokoh(kepala):
    o = kepala
    while o.parent is not None:
        o = o.parent
    return o


def _terlihat(ob):
    if ob.hide_render:
        return False
    o = ob
    while o is not None:
        if o.hide_render:
            return False
        o = o.parent
    s = ob.matrix_world.to_scale()
    return min(abs(s.x), abs(s.y), abs(s.z)) > 0.01


def _kotak_dunia(obs):
    titik = []
    for ob in obs:
        mw = ob.matrix_world
        titik += [mw @ Vector(c) for c in ob.bound_box]
    return titik


def _proyeksi(sc, cam, titik):
    return [world_to_camera_view(sc, cam, p) for p in titik]


def _rentang(proj):
    xs = [p.x for p in proj]
    ys = [p.y for p in proj]
    return min(xs), max(xs), min(ys), max(ys), min(p.z for p in proj)


def _kena(sc, dari, ke):
    dg = bpy.context.evaluated_depsgraph_get()
    arah = Vector(ke) - Vector(dari)
    jarak = arah.length
    if jarak < 1e-6:
        return None, 0.0, None
    ada, lok, normal, _, ob, _ = sc.ray_cast(dg, Vector(dari), arah.normalized(), distance=jarak + 0.02)
    if not ada:
        return None, jarak, None
    return ob, (lok - Vector(dari)).length, normal


def tokoh_semua():
    """Semua tokoh di adegan: dict nama -> {kepala, akar}."""
    hasil = {}
    for ob in bpy.data.objects:
        if ob.type == "EMPTY" and ob.name.endswith("_kepala"):
            mesh = [c for c in _keturunan(ob) if c.type == "MESH"]
            if mesh:
                hasil[ob.name[:-7]] = {"kepala": ob, "akar": _akar_tokoh(ob)}
    return hasil


def _mesh_kepala(kepala):
    return [c for c in _keturunan(kepala) if c.type == "MESH" and not LAPIS.search(c.name) and _terlihat(c)]


def _pemancar():
    """Benda yang memancarkan cahaya dan terlihat kamera: bohlam, lampu, jendela terang."""
    out = []
    for ob in bpy.data.objects:
        if ob.type != "MESH" or LAPIS.search(ob.name):
            continue
        for s in ob.material_slots:
            m = s.material
            if not m or not m.node_tree:
                continue
            for n in m.node_tree.nodes:
                if n.type == "EMISSION" and n.inputs["Strength"].default_value > 0.5:
                    out.append(ob)
                    break
                if n.type == "BSDF_PRINCIPLED" and n.inputs["Emission Strength"].default_value > 0.5:
                    out.append(ob)
                    break
            else:
                continue
            break
    return out


def _penanda(sc):
    tanda = sorted([m for m in sc.timeline_markers if m.camera], key=lambda m: m.frame)
    if not tanda:
        return [(sc.frame_start, sc.frame_end, sc.camera)]
    out = []
    for i, m in enumerate(tanda):
        f1 = tanda[i + 1].frame - 1 if i + 1 < len(tanda) else sc.frame_end
        if f1 >= m.frame:
            out.append((m.frame, f1, m.camera))
    return out


def daftar_shot(sc):
    """[(kode, f0, f1, kamera)]. Kode diambil dari nama kamera k_<kode>, kalau tidak: nomor urut."""
    out = []
    for i, (f0, f1, cam) in enumerate(_penanda(sc)):
        kode = cam.name[2:] if cam.name.startswith("k_") else str(i + 1)
        out.append((kode, f0, f1, cam))
    return out


def frame_tengah(sc):
    return [(f0 + f1) // 2 for _, f0, f1, _ in daftar_shot(sc)]


# ------------------------------------------------------------------ satu frame
def _lihat_tokoh(sc, cam, nama, tk):
    """Keadaan satu tokoh di frame aktif dilihat dari cam. None kalau tidak ada di gambar."""
    kepala = tk["kepala"]
    if not _terlihat(kepala):
        return None
    mesh = _mesh_kepala(kepala)
    if not mesh:
        return None
    titik = _kotak_dunia(mesh)
    x0, x1, y0, y1, zmin = _rentang(_proyeksi(sc, cam, titik))
    proj = _proyeksi(sc, cam, titik)
    if all(p.z <= 0 for p in proj) or x1 < 0 or x0 > 1 or y1 < 0 or y0 > 1:
        return None
    if zmin <= 0.0:
        # sebagian kepala di belakang bidang kamera: hanya dihitung kalau kamera menempel kepala itu
        pusat0 = sum(titik, Vector()) / len(titik)
        besar0 = max((p - pusat0).length for p in titik)
        if (cam.matrix_world.translation - pusat0).length > besar0 * 1.2:
            return None
        depan_kam = [p for p in proj if p.z > 0]
        if not any(0 <= p.x <= 1 and 0 <= p.y <= 1 for p in depan_kam):
            return None
        y0, y1 = -1.0, 2.0
    tinggi = y1 - y0
    pusat = sum(titik, Vector()) / len(titik)
    mw = kepala.matrix_world
    depan = (mw.to_3x3() @ Vector((0, -1, 0))).normalized()
    ke_kam = (cam.matrix_world.translation - pusat).normalized()
    sudut = math.degrees(depan.angle(ke_kam)) if ke_kam.length > 0 else 0.0
    # titik wajah: permukaan depan kepala
    inv = mw.inverted()
    lokal = [inv @ p for p in titik]
    ymin = min(p.y for p in lokal)
    zs = [p.z for p in lokal]
    titik_wajah = mw @ Vector((0.0, ymin - 0.01, (min(zs) + max(zs)) / 2))
    # mata
    mata_lapis = [c for c in _keturunan(kepala) if MATA.search(c.name)]
    mata_tampak = [c for c in mata_lapis if _terlihat(c)]
    # acuan permukaan wajah: lapisan pipi keluarga Arga (jilbab dan rambut bisa lebih maju dari wajah)
    pipi = [c for c in _keturunan(kepala) if c.name.endswith("_pipi")]
    acuan = (inv @ pipi[0].matrix_world.translation).y if pipi else ymin
    if pipi:
        titik_wajah = pipi[0].matrix_world.translation + (mw.to_3x3() @ Vector((0, -0.01, 0)))
    mata_dalam = [c.name for c in mata_tampak if (inv @ c.matrix_world.translation).y > acuan + 0.015]
    ada_bagian_mata = bool(mata_lapis) or any(BAGIAN_MATA.search(c.name) for c in _keturunan(kepala))
    # wajah tertutup kalau lebih dari separuh titik wajah (tengah, dua mata, mulut, dahi) terhalang benda lain
    kp = cam.matrix_world.translation
    m3 = mw.to_3x3()
    lebar_w = (max(p.x for p in lokal) - min(p.x for p in lokal)) * 0.25
    tinggi_w = (max(zs) - min(zs)) * 0.18
    terhalang = 0
    titik_cek = [titik_wajah + m3 @ Vector(o) for o in ((0, 0, 0), (-lebar_w, 0, tinggi_w * 0.4), (lebar_w, 0, tinggi_w * 0.4),
                                                       (0, 0, -tinggi_w), (0, 0, tinggi_w))]
    for q in titik_cek:
        ob, d, _ = _kena(sc, kp, q)
        if ob is not None and not _milik(ob, tk["akar"]) and d < (q - kp).length - 0.06:
            terhalang += 1
    tertutup = terhalang > len(titik_cek) / 2
    if tertutup and zmin > 0:
        # kepala sama sekali tidak terlihat (di balik dinding atau benda): tidak dihitung
        terlihat_sebagian = False
        for q in [pusat] + [titik[i] for i in (0, 2, 4, 6)]:
            q = q + (q - pusat) * -0.15
            o2, d2, _ = _kena(sc, cam.matrix_world.translation, q)
            if o2 is None or _milik(o2, tk["akar"]) or d2 >= (q - cam.matrix_world.translation).length - 0.06:
                terlihat_sebagian = True
                break
        if not terlihat_sebagian:
            return None
    vw = world_to_camera_view(sc, cam, titik_wajah)
    wajah_di_gambar = vw.z > 0 and 0.02 <= vw.x <= 0.98 and 0.02 <= vw.y <= 0.98
    potong_atas = (y1 - 1.0) / max(1e-6, y1 - y0) if (y1 > 1.0 and y0 < 1.0) else 0.0
    keluar = max(0.0, -x0) + max(0.0, x1 - 1) + max(0.0, -y0) + max(0.0, y1 - 1)
    lebar = max(1e-6, (x1 - x0) + (y1 - y0))
    return {
        "nama": nama, "tinggi": tinggi, "wajah_di_gambar": wajah_di_gambar, "sudut": sudut, "tertutup": tertutup,
        "potong_atas": potong_atas, "bagian_keluar": keluar / lebar,
        "lapis_mata": bool(mata_lapis), "mata_tampak": len(mata_tampak), "mata_dalam": mata_dalam,
        "ada_mata": ada_bagian_mata, "pusat": (x0 + x1) / 2, "rot": mw.to_quaternion(), "lok": mw.translation.copy(),
    }


def _kamera_di_dalam(sc, cam):
    p = cam.matrix_world.translation
    arah = (cam.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()
    dg = bpy.context.evaluated_depsgraph_get()
    ada, lok, normal, _, ob, _ = sc.ray_cast(dg, p, arah, distance=50.0)
    if not ada:
        return None
    d = (lok - p).length
    if normal.dot(arah) > 0.2:
        return f"kamera berada di dalam {ob.name}"
    if d < 0.12:
        return f"lensa kamera menempel {ob.name} ({d * 100:.0f} cm)"
    return None


def _lampu_tampak(sc, cam, pemancar):
    kp = cam.matrix_world.translation
    # bohlam (benda bercahaya) atau lampu titik; kap lampu di sekeliling bohlam tetap dihitung terlihat
    titik = [(ob.name, sum(_kotak_dunia([ob]), Vector()) / 8) for ob in pemancar if _terlihat(ob)]
    titik += [(ob.name, ob.matrix_world.translation.copy()) for ob in bpy.data.objects
              if ob.type == "LIGHT" and ob.data.type in ("POINT", "SPOT") and not ob.hide_render
              and not ob.name.startswith("terang_isi")]
    for nama, pusat in titik:
        v = world_to_camera_view(sc, cam, pusat)
        if v.z <= 0 or not (0.0 <= v.x <= 1.0 and 0.0 <= v.y <= 1.0):
            continue
        hit, d, _ = _kena(sc, kp, pusat)
        if hit is None or hit.name == nama or d >= (pusat - kp).length - 0.25:
            return nama
    return None


def _ukuran(t):
    if t < 0.13:
        return "lebar"
    if t < 0.32:
        return "sedang"
    return "dekat"


def _arah(sudut):
    if sudut < 30:
        return "depan"
    if sudut < 75:
        return "serong"
    if sudut < 120:
        return "samping"
    return "belakang"


# ------------------------------------------------------------------ semua shot
def semua(sc, data=None, folder_video=None):
    tokoh = tokoh_semua()
    pemancar = _pemancar()
    fps = sc.render.fps
    shot_benda = set(str(x) for x in getattr(data, "SHOT_BENDA", []) or [])
    pengecualian = {str(k): v for k, v in (getattr(data, "PENGECUALIAN", {}) or {}).items()}
    hasil_shot = []
    animasi = [ob for ob in bpy.data.objects
               if ob.animation_data and ob.animation_data.action and ob.type in ("MESH", "EMPTY")
               and not any(_milik(ob, t["akar"]) for t in tokoh.values())]
    sebelum = None
    pakai_tata = {}
    for kode, f0, f1, cam in daftar_shot(sc):
        gagal, ingat, info = [], [], {}
        fm = (f0 + f1) // 2
        detik = (f1 - f0 + 1) / fps
        info["detik"] = round(f0 / fps, 2)
        info["lama"] = round(detik, 2)
        sampel = sorted(set([min(f1, f0 + 2), fm, max(f0, f1 - 2)]))
        keadaan = {}
        latar_gerak = False
        posisi_latar = {}
        for f in sampel:
            sc.frame_set(f)
            for nama, tk in tokoh.items():
                k = _lihat_tokoh(sc, cam, nama, tk) if f == fm else None
                if f == fm and k:
                    keadaan[nama] = k
                if _terlihat(tk["kepala"]):
                    mw = tk["kepala"].matrix_world
                    keadaan.setdefault("_gerak_" + nama, []).append((mw.to_quaternion(), mw.translation.copy()))
            for ob in animasi:
                if not _terlihat(ob):
                    continue
                posisi_latar.setdefault(ob.name, []).append(ob.matrix_world.copy())
        sc.frame_set(fm)
        # kamera
        m = _kamera_di_dalam(sc, cam)
        if m:
            gagal.append(m)
        tampak = {n: k for n, k in keadaan.items() if not n.startswith("_") and k["tinggi"] >= KEPALA_KECIL}
        wajah_ok = [k for k in tampak.values() if k["sudut"] < SUDUT_DEPAN and not k["tertutup"] and k["wajah_di_gambar"]]
        info["tokoh"] = sorted(tampak)
        info["wajah"] = sorted(k["nama"] for k in wajah_ok)
        terbesar = max(tampak.values(), key=lambda k: k["tinggi"]) if tampak else None
        if kode in shot_benda:
            info["jenis"] = "benda"
        elif not tampak:
            ingat.append("tidak ada tokoh di gambar; kalau ini shot benda, tulis kodenya di SHOT_BENDA (data.py)")
        elif not wajah_ok:
            if terbesar["tinggi"] >= 0.25:
                gagal.append("tidak ada wajah tokoh yang terlihat dari depan (kamera di belakang/samping kepala atau wajah tertutup)")
            else:
                ingat.append("semua tokoh membelakangi kamera; pastikan memang disengaja (tokoh melihat sesuatu)")
        for k in tampak.values():
            n = k["nama"]
            menghadap = k["sudut"] < SUDUT_DEPAN and not k["tertutup"]
            if k["sudut"] > SUDUT_BELAKANG and k["tinggi"] > BELAKANG_BESAR:
                if not wajah_ok and kode not in shot_benda:
                    gagal.append(f"belakang kepala {n} memenuhi gambar")
                elif k["tinggi"] > 0.6:
                    ingat.append(f"belakang kepala {n} besar di depan kamera")
            if kode in shot_benda:
                continue
            if menghadap or not wajah_ok:
                if k["tinggi"] > KEPALA_DEKAT:
                    gagal.append(f"kepala {n} terlalu dekat ({min(k['tinggi'], 9.99) * 100:.0f}% tinggi gambar), kepala dan bahu harus utuh")
                elif k["tinggi"] > KEPALA_RAPAT and menghadap:
                    ingat.append(f"close-up sangat dekat ke {n}; paling banyak satu per bagian")
            if menghadap and k["potong_atas"] > 0.3:
                gagal.append(f"kepala {n} terpotong di atas ({k['potong_atas'] * 100:.0f}%)")
            elif menghadap and k["potong_atas"] > 0.1:
                ingat.append(f"ujung kepala {n} sedikit terpotong")
            if menghadap:
                if k["lapis_mata"] and k["mata_tampak"] == 0:
                    gagal.append(f"mata {n} tidak tampak")
                if k["mata_dalam"]:
                    gagal.append(f"mata {n} tertinggal di dalam kepala (panggil bpy.context.view_layer.update() sebelum Ekspresi)")
                if not k["ada_mata"]:
                    ingat.append(f"{n} tidak punya bagian mata")
        # gerak kepala tokoh yang tampak
        for n in tampak:
            g = keadaan.get("_gerak_" + n, [])
            if len(g) >= 2:
                putar = max(math.degrees(g[0][0].rotation_difference(q).angle) for q, _ in g[1:])
                geser = max((g[0][1] - l).length for _, l in g[1:])
                if putar < 0.4 and geser < 0.004:
                    gagal.append(f"kepala {n} diam sepanjang shot")
        # latar bergerak
        for nama_ob, mats in posisi_latar.items():
            if len(mats) >= 2 and any((mats[0].translation - m.translation).length > 0.002
                                      or math.degrees(mats[0].to_quaternion().rotation_difference(m.to_quaternion()).angle) > 0.3
                                      for m in mats[1:]):
                v = world_to_camera_view(sc, cam, mats[-1].translation)
                if v.z > 0 and -0.1 <= v.x <= 1.1 and -0.1 <= v.y <= 1.1:
                    latar_gerak = True
                    break
        if not latar_gerak:
            ingat.append("tidak ada latar yang bergerak di gambar (daun, kain, air, tirai)")
        # cahaya terlihat
        lampu = _lampu_tampak(sc, cam, pemancar)
        info["lampu"] = lampu
        besar = max([k["tinggi"] for k in tampak.values()] or [0.0])
        if not lampu and besar < 0.32 and kode not in shot_benda:
            ingat.append("shot lebar/sedang tanpa lampu atau sumber cahaya yang terlihat di gambar")
        # lama shot
        if detik < 0.9:
            ingat.append(f"shot sangat pendek ({detik:.1f} detik)")
        elif detik > 4.6:
            ingat.append(f"shot panjang ({detik:.1f} detik); pecah jadi beberapa shot")
        # framing
        if tampak:
            utama = max(tampak.values(), key=lambda k: k["tinggi"])
            tata = (tuple(sorted(tampak)), _ukuran(utama["tinggi"]), _arah(utama["sudut"]))
            info["framing"] = f"{_ukuran(utama['tinggi'])}, {_arah(utama['sudut'])}, {', '.join(sorted(tampak))}"
        else:
            tata = ("benda", round(cam.matrix_world.translation.x, 1), round(cam.matrix_world.translation.y, 1))
            info["framing"] = "benda"
        if sebelum is not None and tata == sebelum:
            gagal.append("framing sama dengan shot sebelumnya")
        pakai_tata[tata] = pakai_tata.get(tata, 0) + 1
        if pakai_tata[tata] == 3:
            ingat.append("tata letak ini sudah dipakai 3 kali")
        sebelum = tata
        if kode in pengecualian and gagal:
            ingat += [f"{g} (dikecualikan: {pengecualian[kode]})" for g in gagal]
            gagal = []
        status = "GAGAL" if gagal else ("PERINGATAN" if ingat else "LOLOS")
        hasil_shot.append({"kode": kode, "f0": f0, "f1": f1, "frame_cek": fm, "kamera": cam.name,
                           "status": status, "gagal": gagal, "peringatan": ingat, "info": info})
    umum = periksa_file(folder_video) if folder_video else []
    tanpa_lampu = sum(1 for s in hasil_shot if not s["info"].get("lampu"))
    if hasil_shot and tanpa_lampu > len(hasil_shot) / 2:
        umum.append({"status": "PERINGATAN", "teks": f"{tanpa_lampu} dari {len(hasil_shot)} shot tanpa lampu yang terlihat"})
    jml = {s: sum(1 for x in hasil_shot if x["status"] == s) for s in ("LOLOS", "PERINGATAN", "GAGAL")}
    lolos = jml["GAGAL"] == 0 and not any(u["status"] == "GAGAL" for u in umum)
    return {"lolos": lolos, "jumlah": jml, "shot": hasil_shot, "umum": umum}


# ------------------------------------------------------------------ cek file (tanpa Blender)
LARANGAN_SUARA = re.compile(r"(derak|krek|kretek|crackl|langkah|footstep)", re.I)


def periksa_file(folder):
    folder = Path(folder)
    out = []
    sl = folder / "suara_latar.py"
    if sl.exists():
        import io
        import tokenize
        baris_kena = set()
        try:
            for tok in tokenize.generate_tokens(io.StringIO(sl.read_text(encoding="utf-8")).readline):
                # hanya nama di kode (fungsi, variabel), bukan komentar atau teks penjelasan
                if tok.type == tokenize.NAME and LARANGAN_SUARA.search(tok.string):
                    baris_kena.add(tok.start[0])
        except (tokenize.TokenError, SyntaxError):
            pass
        for i in sorted(baris_kena):
            out.append({"status": "PERINGATAN", "teks": f"suara_latar.py baris {i}: bunyi derak api atau langkah kaki dilarang kecuali Xb minta"})
    ad = folder / "adegan.py"
    if ad.exists():
        t = ad.read_text(encoding="utf-8")
        if "cahaya_terang" not in t:
            out.append({"status": "PERINGATAN", "teks": "adegan.py belum memanggil cahaya_terang.terapkan(sc) (gambar terang setara video acuan)"})
        if "wajah_hidup" in t and "wajah_ekspresif" not in t:
            out.append({"status": "PERINGATAN", "teks": "adegan.py memakai wajah_hidup; pakai wajah_ekspresif.pasang supaya ekspresi terbaca"})
    narasi = folder / "narasi.txt"
    sb = folder / "storyboard.md"
    if narasi.exists():
        n = len([b for b in narasi.read_text(encoding="utf-8").splitlines() if b.strip() and not b.lstrip().startswith("#")])
        if not sb.exists():
            out.append({"status": "GAGAL", "teks": "storyboard.md belum ada"})
        else:
            baris = [b for b in sb.read_text(encoding="utf-8").splitlines() if re.match(r"\|\s*\d+[a-z]?\s*\|", b)]
            if len(baris) < n:
                out.append({"status": "PERINGATAN", "teks": f"storyboard punya {len(baris)} shot untuk {n} kalimat; tiap kalimat minimal satu shot"})
    return out


# ------------------------------------------------------------------ laporan
def laporan_md(hasil, nama):
    j = hasil["jumlah"]
    baris = [f"# Hasil pemeriksa: {nama}", "",
             ("**LOLOS**: tidak ada yang gagal." if hasil["lolos"] else "**BELUM LOLOS**: perbaiki shot yang GAGAL sebelum render."),
             "", f"{j['LOLOS']} shot lolos, {j['PERINGATAN']} peringatan, {j['GAGAL']} gagal.", ""]
    for u in hasil["umum"]:
        baris.append(f"- {u['status']}: {u['teks']}")
    if hasil["umum"]:
        baris.append("")
    baris += ["| Shot | Detik | Frame | Framing | Status | Catatan |", "|---|---|---|---|---|---|"]
    for s in hasil["shot"]:
        cat = "; ".join(s["gagal"] + s["peringatan"]) or "-"
        baris.append(f"| {s['kode']} | {s['info']['detik']} | {s['frame_cek']} | {s['info'].get('framing', '')} | {s['status']} | {cat} |")
    return "\n".join(baris) + "\n"


def simpan(hasil, nama, folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "periksa.json").write_text(json.dumps(hasil, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    (folder / "periksa.md").write_text(laporan_md(hasil, nama), encoding="utf-8")
