# Gaya 3D mainan balok (alat dari Arga)

Serial keluarga lucu: tokoh berkepala kotak besar, wajah sederhana, lampu hangat yang terlihat, latar buram. Video 1080x1920, 30 fps. Dirender dengan Blender (`bpy`, Cycles) lewat Python; Pillow untuk subtitle dan sampul; numpy untuk suara latar; ffmpeg untuk merakit. Semua perintah lewat `alat/muse.py` (lihat `MUSE.md`).

## Supaya hasilnya sama dengan buatan Claude

1. Pakai hanya alat Arga yang diambil `siapkan` (commit di `alat/versi.txt`). Jangan menulis ulang tokoh, wajah, gerak atau cahaya sendiri.
2. Pelajari contoh lengkap yang sudah disetujui Xb sebelum menulis adegan pertama:
   - `.sumber/contoh/surat_seragam/`: video penuh 43 shot (storyboard, latar, benda, adegan, suara latar, perakitan).
   - `.kerja/arga/contoh/lima_alat.py`: adegan pendek yang memakai semua alat terbaru (bibir, ekspresi, cahaya lembut, kamera hidup, duduk di bangku tinggi, minum, rangkul samping).
   - `.kerja/arga/video/remot_hilang/`: video penuh lain beserta storyboard-nya.

   Tirukan cara kerjanya (ukuran, lensa, jarak kamera, tempo gerak, jumlah shot), tapi jangan memakai latar, benda atau adegannya.
3. Kirim still per shot ke Xb dan bandingkan sendiri dengan still contoh sebelum render penuh.

## Pemeran tetap

Keluarga Arga: **Arga** (kelas 3 SMA), **Bunda**, **Abah**, **Kak Nayla** (setara tinggi dan umur dengan Arga). Bangun dengan `tokoh/keluarga_cerah.buat()` dan `SKALA`-nya, bukan `tokoh/keluarga.py`. Wajah: `tokoh/wajah_ekspresif.pasang(t, folder)` (mata, alis dan mulut lebih besar, disetujui Xb 24 Des 2026), lalu `bpy.context.view_layer.update()` sebelum `Ekspresi` supaya mata tidak tertinggal di dalam kepala. Desain mereka jangan diubah tanpa persetujuan Xb. Tokoh lain (tetangga, teman, guru) dibuat baru untuk video itu.

## Alat gerak dan wajah yang sudah disetujui Xb

- `arga/gerak_halus.py`: napas, goyang diam, kepala dan lengan yang menyusul, belokan pelan, kamera halus, blur gerak. Tahan shot sekitar 3 detik.
- `arga/jalan_halus.py`: berjalan (`Jalan(g).jalan(f, (x, y))`).
- `arga/siku_halus.py` dan `arga/duduk_halus.py`: siku, meraih, memegang benda, duduk dan berdiri. `Siku(g).tanam([jalan, duduk])` menggantikan `g.tanam()`.
- `arga/gerak_lanjut.py`: jalan/lari, rebah/bangun, membuka pintu, menepuk lengan tokoh lain (tidak ada pelukan dari depan).
- `arga/mulut_sinkron.py` (`Suara`, `Ucapan`) dan `arga/sinkron_bibir.py`: gerak bibir dari suara. Selalu berikan teks kalimat; jangan menebak vokal dari audio saja.
- `tokoh/wajah_ekspresif.py` (`WE.pasang`, versi besar dari `wajah_hidup`), `arga/ekspresi_wajah.py` (`Ekspresi`), `arga/cahaya_lembut.py`, `arga/kamera_hidup.py` (`KameraHidup`, `rencana_reaksi`), `arga/gerak_perbaikan.py` (`DudukTinggi`, `bangku_tinggi`, `Minum`, `PelukSamping`).
- Cahaya akhir: `alat/cahaya_muse.py` di repo ini (`cahaya_muse.terapkan(sc)`, paling akhir di `bangun()`), pilihan Xb 24 Des 2026: hangat, bayangan terlihat, wajah terbaca. Ia memakai `arga/cahaya_terang.py` dengan angka yang lebih redup; jangan panggil `cahaya_terang` langsung.
- Kamera: `alat/kamera_pintar.py` di repo ini (`Sutradara`), bukan koordinat tangan. Lihat `PANDUAN-SHOT.md`.
- Panduan setara video acuan dari Claude: `.kerja/arga/docs/PANDUAN_SETARA_KACAURUS.md`.
- Ukuran acuan: kepala 0,66 m, jarak duduk dua tokoh 0,84 m, lensa potret 30 sampai 40 mm.

## Tampilan yang diminta Xb

Mirip serial keluarga 3D di TikTok yang Xb jadikan acuan dalam semua aspek, tapi tokoh, nama, wajah, rumah, logo dan cerita buatan sendiri:

- Cahaya hangat dengan bayangan yang terlihat, tanpa garis tepi hitam, kamera dekat setinggi mata, latar belakang buram.
- Subtitle maksimal 3 kata per tampilan, rata tengah di area aman, huruf tebal tegak, label nama pembicara dengan warna tokoh. Ini sudah dikerjakan otomatis oleh `alat/subtitle.py` dari `KALIMAT`.
- Sampul: ilustrasi dari kamera khusus (bukan potongan adegan), tokoh bergaris tepi putih bercahaya, label BAGIAN dan judul putih-kuning huruf Special Elite. Dikerjakan oleh `sampul` dari `kamera_sampul()` dan `JUDUL`.
- Semua tokoh di layar punya gerak kepala, napas dan kedip. Malam atau dalam ruangan: lampu terlihat di gambar sebagai sumber cahaya.

## Isi folder video

`python3 alat/muse.py baru <nama>` membuat `video/<nama>/` dari `video/_templat/`:

| File | Isi |
|---|---|
| `narasi.txt` | Narasi, satu kalimat per baris. Kalimat tokoh diawali nama: `ARGA: ...`, `BUNDA: ...`, `ABAH: ...`, `KAK NAYLA: ...` |
| `vo.mp3` | Voice over dari Xb |
| `waktu.json` | Dibuat oleh perintah `waktu` |
| `storyboard.md` | Storyboard per kalimat (ditulis sebelum adegan) |
| `data.py` | FPS, panjang video, `KALIMAT`, `KEJADIAN` (detik kejadian penting), `JUDUL`, `FRAME_SAMPUL` |
| `adegan.py` | `bangun(folder, mutu)` dan `kamera_sampul(sc)`. Ganti semua isi templat. File tambahan (latar.py, benda.py, tekstur.py) boleh dibuat di folder ini |
| `suara_latar.py` | `buat(path_wav, data)`: suara latar buatan sendiri, sinkron dengan `KEJADIAN` |

VO dan suara latar dicampur otomatis oleh `alat/campur.py`: VO sekitar -14 LUFS, suara latar sekitar 18 dB di bawahnya.
