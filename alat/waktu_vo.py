"""Ukur waktu tiap kalimat narasi di rekaman VO dengan transkrip otomatis (faster-whisper).

narasi.txt: satu kalimat per baris. Kalimat yang diucapkan tokoh diberi nama di depan, misalnya
    ARGA: Bukan aku, Bah!
Baris kosong dan baris yang diawali # dilewati.

Hasil waktu.json: [{"mulai": detik, "selesai": detik, "teks": "...", "label": "ARGA" atau null}, ...]
Kata-kata transkrip dicocokkan dengan kata-kata narasi, jadi salah dengar kecil tidak menggeser waktu.

Pakai: python alat/waktu_vo.py vo.mp3 narasi.txt waktu.json [--model small]
"""
import argparse
import difflib
import json
import re
import sys
from pathlib import Path


def _norm(k):
    return re.sub(r"[^0-9a-z]", "", k.lower())


def baca_narasi(path):
    out = []
    for baris in Path(path).read_text(encoding="utf-8").splitlines():
        baris = baris.strip()
        if not baris or baris.startswith("#"):
            continue
        label = None
        m = re.match(r"^([A-Z][A-Z .]{1,20}):\s*(.+)$", baris)
        if m:
            label, baris = m.group(1).strip(), m.group(2).strip()
        out.append({"teks": baris, "label": label})
    return out


def transkrip(vo, model):
    from faster_whisper import WhisperModel
    m = WhisperModel(model, device="cpu", compute_type="int8")
    # suara dibaca lewat ffmpeg (16 kHz mono), bukan PyAV bawaan faster-whisper yang sering tidak cocok versinya
    import subprocess
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(vo), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    audio = np.frombuffer(raw, dtype=np.float32).copy()
    seg, _ = m.transcribe(audio, language="id", word_timestamps=True, vad_filter=False)
    kata = []
    for s in seg:
        for w in s.words or []:
            n = _norm(w.word)
            if n:
                kata.append((n, w.start, w.end))
    return kata


def cocokkan(kalimat, kata):
    nar = []  # (indeks kalimat, kata ternormalisasi)
    for i, k in enumerate(kalimat):
        for w in k["teks"].split():
            n = _norm(w)
            if n:
                nar.append((i, n))
    sm = difflib.SequenceMatcher(a=[n for _, n in nar], b=[n for n, _, _ in kata], autojunk=False)
    waktu_kata = [None] * len(nar)
    for blok in sm.get_matching_blocks():
        for j in range(blok.size):
            waktu_kata[blok.a + j] = kata[blok.b + j][1:]
    hasil = []
    for i, k in enumerate(kalimat):
        w = [waktu_kata[j] for j, (ii, _) in enumerate(nar) if ii == i and waktu_kata[j]]
        hasil.append({"mulai": w[0][0] if w else None, "selesai": w[-1][1] if w else None,
                      "teks": k["teks"], "label": k["label"], "cocok": f"{len(w)}/{sum(1 for ii, _ in nar if ii == i)}"})
    # kalimat yang tidak tertangkap: isi di antara tetangganya
    for i, h in enumerate(hasil):
        if h["mulai"] is None:
            sebelum = next((x["selesai"] for x in reversed(hasil[:i]) if x["selesai"] is not None), 0.0)
            sesudah = next((x["mulai"] for x in hasil[i + 1:] if x["mulai"] is not None), sebelum + 2.0)
            h["mulai"], h["selesai"], h["cocok"] = sebelum, sesudah, "tebakan"
    return hasil


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("vo")
    ap.add_argument("narasi")
    ap.add_argument("keluar")
    ap.add_argument("--model", default="small")
    a = ap.parse_args()
    if not Path(a.vo).exists():
        sys.exit(f"VO tidak ditemukan: {a.vo}")
    kalimat = baca_narasi(a.narasi)
    hasil = cocokkan(kalimat, transkrip(a.vo, a.model))
    Path(a.keluar).write_text(json.dumps(hasil, ensure_ascii=False, indent=1), encoding="utf-8")
    for h in hasil:
        print(f"{h['mulai']:7.2f} {h['selesai']:7.2f}  [{h['cocok']}]  {h['teks']}")
    tebak = [h for h in hasil if h["cocok"] == "tebakan"]
    if tebak:
        print(f"PERHATIAN: {len(tebak)} kalimat tidak terdengar jelas, waktunya ditebak. Cek manual.")


if __name__ == "__main__":
    main()
