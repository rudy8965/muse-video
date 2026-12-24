"""Cahaya akhir studio muse-video (dipilih Xb 24 Des 2026, "Pilihan 2"): hangat, bayangan terlihat,
warna dinding tetap kelihatan, wajah tetap terbaca. Versi lebih redup dari arga/cahaya_terang bawaan,
yang membuat dinding dan lantai pucat.

Panggil paling akhir di bangun(), sesudah semua lampu dan kamera pintar:

    import cahaya_muse
    cahaya_muse.terapkan(sc)

Jangan memanggil arga/cahaya_terang.terapkan langsung, dan jangan mengubah angka di bawah tanpa izin Xb.
"""
from arga import cahaya_terang as CT

PENGATURAN = dict(eksposur=-0.3, netral=0.2, isi=20.0, fstop_min=4.0)


def terapkan(sc):
    return CT.terapkan(sc, **PENGATURAN)
