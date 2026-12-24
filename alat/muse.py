"""Alat utama muse-video untuk video gaya 3D Arga.

Semua perintah dijalankan dari akar repo muse-video:

  python alat/muse.py siapkan                       ambil alat Arga (hanya baca) dan buat salinan kerja
  python alat/muse.py baru <nama>                   buat folder video baru dari templat
  python alat/muse.py waktu <nama>                  ukur waktu tiap kalimat dari vo.mp3 + narasi.txt -> waktu.json
  python alat/muse.py periksa <nama>                pemeriksa otomatis tiap shot (tanpa render), wajib lolos
  python alat/muse.py still <nama> --frame shot     still tengah tiap shot + lembar kontak + lembar periksa
  python alat/muse.py render <nama> --mutu video    render frame (bisa --dari N --sampai M)
  python alat/muse.py rakit <nama> --mutu video     subtitle + VO + suara latar -> MP4
  python alat/muse.py sampul <nama>                 sampul (thumbnail) dari kamera khusus
  python alat/muse.py semua <nama> --mutu akhir     render + rakit + sampul sekaligus

Mutu: cepat (432x768), video (576x1024), pratinjau (720x1280), akhir (1080x1920).
Hasil ada di hasil/<nama>/. Repo Arga tidak pernah diubah: alatnya disalin ke .kerja/arga.
"""
import argparse
import importlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

AKAR = Path(__file__).resolve().parents[1]
SUMBER = AKAR / ".sumber" / "arga"
KERJA = AKAR / ".kerja" / "arga"
HASIL = AKAR / "hasil"
VIDEO = AKAR / "video"
PY = sys.executable


def _versi():
    v = {}
    for baris in (AKAR / "alat" / "versi.txt").read_text().splitlines():
        if "=" in baris and not baris.startswith("#"):
            k, x = baris.split("=", 1)
            v[k.strip()] = x.strip()
    return v


def _git(*args, cwd=None):
    subprocess.run(["git", *args], cwd=cwd, check=True)


def siapkan():
    v = _versi()
    commit = v["ARGA_COMMIT"]
    if not (SUMBER / ".git").exists():
        SUMBER.parent.mkdir(parents=True, exist_ok=True)
        _git("clone", "--filter=blob:none", "--no-checkout", v["ARGA_REPO"], str(SUMBER))
    ada = subprocess.run(["git", "cat-file", "-e", commit + "^{commit}"], cwd=SUMBER, capture_output=True).returncode == 0
    if not ada:
        _git("fetch", "-q", "origin", commit, cwd=SUMBER)
    _git("checkout", "-q", "-f", "--detach", commit, cwd=SUMBER)
    tanda = KERJA / ".versi"
    if not tanda.exists() or tanda.read_text().strip() != commit:
        if KERJA.exists():
            shutil.rmtree(KERJA)
        shutil.copytree(SUMBER, KERJA, ignore=shutil.ignore_patterns(".git", "build", "__pycache__"))
        tanda.write_text(commit + "\n")
    # contoh video lengkap untuk dipelajari (hanya dibaca): .sumber/contoh/<nama>
    if v.get("CONTOH_COMMIT"):
        cc, cf = v["CONTOH_COMMIT"], v["CONTOH_FOLDER"]
        tujuan = AKAR / ".sumber" / "contoh" / Path(cf).name
        if not tujuan.exists():
            if subprocess.run(["git", "cat-file", "-e", cc + "^{commit}"], cwd=SUMBER, capture_output=True).returncode:
                _git("fetch", "-q", "origin", cc, cwd=SUMBER)
            tujuan.mkdir(parents=True)
            arsip = subprocess.run(["git", "archive", cc, cf], cwd=SUMBER, capture_output=True, check=True).stdout
            subprocess.run(["tar", "-x", "--strip-components=2", "-C", str(tujuan)], input=arsip, check=True)
        print("contoh video lengkap untuk dibaca:", tujuan)
    print("alat Arga siap di", KERJA, "(commit", commit[:7] + ")")


def _pasang(nama):
    """Pastikan salinan kerja ada dan folder video ini terhubung ke dalamnya sebagai video.<nama>."""
    folder = VIDEO / nama
    if not (folder / "adegan.py").exists():
        sys.exit(f"Folder video/{nama} belum ada atau tidak punya adegan.py")
    if not (KERJA / ".versi").exists():
        siapkan()
    tautan = KERJA / "video" / nama
    if tautan.is_symlink() or tautan.exists():
        if tautan.resolve() != folder.resolve():
            sys.exit(f"{tautan} sudah dipakai video lain dari repo Arga. Pakai nama lain.")
    else:
        tautan.symlink_to(folder.resolve(), target_is_directory=True)
    keluar = HASIL / nama
    keluar.mkdir(parents=True, exist_ok=True)
    return keluar


def _env():
    e = dict(os.environ)
    e["PYTHONPATH"] = os.pathsep.join([str(KERJA), str(AKAR / "alat")] + ([e["PYTHONPATH"]] if e.get("PYTHONPATH") else []))
    e["MUSE_HASIL"] = str(HASIL)
    return e


def _blender(*args):
    subprocess.run([PY, str(AKAR / "alat" / "_blender.py"), *map(str, args)], cwd=KERJA, env=_env(), check=True)


def _data(nama):
    for p in (str(KERJA), str(AKAR / "alat")):
        if p not in sys.path:
            sys.path.insert(0, p)
    return importlib.import_module(f"video.{nama}.data")


def baru(nama):
    if not nama.isidentifier() or nama.startswith("_"):
        sys.exit("Nama video harus huruf kecil, angka dan garis bawah, misalnya surat_hilang")
    tujuan = VIDEO / nama
    if tujuan.exists():
        sys.exit(f"video/{nama} sudah ada")
    shutil.copytree(VIDEO / "_templat", tujuan, ignore=shutil.ignore_patterns("__pycache__", "waktu.json", "vo.mp3", "minta_render.txt"))
    print(f"video/{nama} dibuat. Isi narasi.txt, taruh vo.mp3, lalu: python alat/muse.py waktu {nama}")


def waktu(nama, model):
    folder = VIDEO / nama
    subprocess.run([PY, str(AKAR / "alat" / "waktu_vo.py"), str(folder / "vo.mp3"), str(folder / "narasi.txt"),
                    str(folder / "waktu.json"), "--model", model], check=True)


def _daftar_frame(teks):
    out = []
    for p in teks.split(","):
        if "-" in p:
            a, b = p.split("-")
            out += list(range(int(a), int(b) + 1))
        else:
            out.append(int(p))
    return out


def still(nama, frame, mutu, cek=True):
    """Still pratinjau + lembar kontak. frame="shot": satu frame di tengah setiap shot.
    cek=True: pemeriksa otomatis ikut jalan, hasilnya periksa.md dan lembar_periksa_<mutu>.png."""
    keluar = _pasang(nama)
    folder = keluar / f"still_{mutu}"
    args = ["render", nama, mutu, folder, "--frame", frame]
    if cek:
        args += ["--periksa", keluar]
    _blender(*args)
    import subtitle
    d = _data(nama)
    gambar = []
    for f in _daftar_frame((folder / "frame.txt").read_text()):
        p = folder / f"{f:04d}.png"
        im = subtitle.pasang(p, f, d)
        im.save(folder / f"{f:04d}_sub.png")
        gambar.append((f, im))
    lembar = subtitle.lembar_kontak(gambar)
    lembar.save(keluar / f"lembar_{mutu}.png")
    print("lembar kontak:", keluar / f"lembar_{mutu}.png")
    if cek and (keluar / "periksa.json").exists():
        import lembar_periksa
        hasil = json.loads((keluar / "periksa.json").read_text(encoding="utf-8"))
        lembar_periksa.buat(gambar, hasil, keluar / f"lembar_periksa_{mutu}.png")
        print("lembar periksa:", keluar / f"lembar_periksa_{mutu}.png")


def periksa(nama, mutu="cepat"):
    """Pemeriksa otomatis tanpa render. Keluar dengan kode 1 kalau ada shot yang GAGAL."""
    keluar = _pasang(nama)
    _blender("periksa", nama, mutu, keluar)
    hasil = json.loads((keluar / "periksa.json").read_text(encoding="utf-8"))
    if not hasil["lolos"]:
        print(f"BELUM LOLOS: lihat {keluar / 'periksa.md'}")
        sys.exit(1)
    print("LOLOS")


def render(nama, mutu, dari=None, sampai=None, keluar=None):
    k = _pasang(nama)
    folder = Path(keluar) if keluar else k / f"frame_{mutu}"
    args = ["render", nama, mutu, folder]
    if dari:
        args += ["--dari", dari]
    if sampai:
        args += ["--sampai", sampai]
    _blender(*args)
    return folder


def _subtitle_semua(nama, masuk, keluar):
    import subtitle
    d = _data(nama)
    keluar.mkdir(parents=True, exist_ok=True)
    for p in sorted(masuk.glob("[0-9]*.png")):
        if not p.stem.isdigit():
            continue
        subtitle.pasang(p, int(p.stem), d).save(keluar / p.name)


def _encode(folder_frame, fps, keluar, mulai=None):
    args = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps)]
    if mulai:
        args += ["-start_number", str(mulai)]
    args += ["-i", str(folder_frame / "%04d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16",
             "-preset", "medium", "-movflags", "+faststart", str(keluar)]
    subprocess.run(args, check=True)


def _audio(nama, keluar):
    import campur
    d = _data(nama)
    folder = VIDEO / nama
    sl = importlib.import_module(f"video.{nama}.suara_latar")
    latar = sl.buat(keluar.parent / "latar.wav", d)
    vo = folder / getattr(d, "VO", "vo.mp3")
    return campur.campur(vo if vo.exists() else None, latar, d.FRAME_AKHIR / d.FPS, keluar)


def bagian(nama, mutu, dari, sampai, keluar):
    """Untuk GitHub Actions: render satu rentang frame, beri subtitle, jadikan MP4 tanpa suara."""
    k = _pasang(nama)
    mentah = k / f"bagian_{dari}" / "mentah"
    jadi = k / f"bagian_{dari}" / "sub"
    render(nama, mutu, dari, sampai, mentah)
    _subtitle_semua(nama, mentah, jadi)
    _encode(jadi, _data(nama).FPS, Path(keluar), mulai=dari)


def _mux(video, wav, keluar):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(keluar)],
                   check=True)


def gabung(nama, folder_bagian, keluar):
    """Untuk GitHub Actions: sambung potongan MP4 berurutan, lalu tambah VO dan suara latar."""
    k = _pasang(nama)
    daftar = sorted(Path(folder_bagian).rglob("bagian_*.mp4"))
    if not daftar:
        sys.exit("Tidak ada potongan bagian_*.mp4")
    lst = k / "daftar_bagian.txt"
    lst.write_text("".join(f"file '{p.resolve()}'\n" for p in daftar))
    tanpa_suara = k / "tanpa_suara.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
                    str(tanpa_suara)], check=True)
    wav = _audio(nama, k / "suara.wav")
    _mux(tanpa_suara, wav, keluar)
    print("selesai:", keluar)


def rakit(nama, mutu):
    k = _pasang(nama)
    d = _data(nama)
    mentah = k / f"frame_{mutu}"
    if not any(mentah.glob("*.png")):
        sys.exit(f"Belum ada frame di {mentah}. Jalankan dulu: python alat/muse.py render {nama} --mutu {mutu}")
    jadi = k / "frame_rakit"
    if jadi.exists():
        shutil.rmtree(jadi)
    _subtitle_semua(nama, mentah, jadi)
    awal = min(int(p.stem) for p in jadi.glob("*.png"))
    tanpa_suara = k / "tanpa_suara.mp4"
    _encode(jadi, d.FPS, tanpa_suara, mulai=awal)
    wav = _audio(nama, k / "suara.wav")
    keluar = k / f"{nama}.mp4"
    _mux(tanpa_suara, wav, keluar)
    print("selesai:", keluar)


def sampul(nama, mutu="akhir"):
    k = _pasang(nama)
    _blender("sampul", nama, mutu, k / "sampul.png")
    print("sampul:", k / "sampul.png")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="perintah", required=True)
    sub.add_parser("siapkan")
    for n in ("baru", "sampul"):
        p = sub.add_parser(n)
        p.add_argument("nama")
    p = sub.add_parser("waktu")
    p.add_argument("nama")
    p.add_argument("--model", default="small")
    p = sub.add_parser("still")
    p.add_argument("nama")
    p.add_argument("--frame", default="shot")
    p.add_argument("--mutu", default="cepat")
    p.add_argument("--tanpa-periksa", action="store_true")
    p = sub.add_parser("periksa")
    p.add_argument("nama")
    for n in ("render", "rakit", "semua"):
        p = sub.add_parser(n)
        p.add_argument("nama")
        p.add_argument("--mutu", default="video")
        if n == "render":
            p.add_argument("--dari")
            p.add_argument("--sampai")
    p = sub.add_parser("bagian")
    p.add_argument("nama")
    p.add_argument("--mutu", default="video")
    p.add_argument("--dari", type=int, required=True)
    p.add_argument("--sampai", type=int, required=True)
    p.add_argument("--keluar", required=True)
    p = sub.add_parser("gabung")
    p.add_argument("nama")
    p.add_argument("--bagian", required=True)
    p.add_argument("--keluar", required=True)
    a = ap.parse_args()

    if a.perintah == "siapkan":
        siapkan()
    elif a.perintah == "baru":
        baru(a.nama)
    elif a.perintah == "waktu":
        waktu(a.nama, a.model)
    elif a.perintah == "still":
        still(a.nama, a.frame, a.mutu, cek=not a.tanpa_periksa)
    elif a.perintah == "periksa":
        periksa(a.nama)
    elif a.perintah == "render":
        render(a.nama, a.mutu, a.dari, a.sampai)
    elif a.perintah == "rakit":
        rakit(a.nama, a.mutu)
    elif a.perintah == "sampul":
        sampul(a.nama)
    elif a.perintah == "semua":
        render(a.nama, a.mutu)
        rakit(a.nama, a.mutu)
        sampul(a.nama)
    elif a.perintah == "bagian":
        bagian(a.nama, a.mutu, a.dari, a.sampai, a.keluar)
    elif a.perintah == "gabung":
        gabung(a.nama, a.bagian, a.keluar)


if __name__ == "__main__":
    main()
