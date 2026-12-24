# muse-video

Panduan dan alat supaya Muse bisa membuat video pendek vertikal untuk Xb, dengan cara, alat dan aturan yang sama seperti yang dipakai Claude. Gaya yang dipakai sekarang: 3D mainan balok keluarga Arga.

Render dan rakit berjalan di GitHub Actions repo ini: push `video/<nama>/minta_still.txt` untuk still pratinjau, `video/<nama>/minta_render.txt` untuk video jadi. Hasilnya di cabang `hasil` dan di Artifacts halaman run. Lihat `MUSE.md` bagian 2.

- `MUSE.md`: panduan utama untuk Muse (repo yang boleh disentuh, persiapan, perintah, alur satu video, cara melapor).
- `ATURAN.md`: aturan video Xb, dipakai sebagai daftar periksa tiap shot.
- `PANDUAN-SHOT.md`: cara Claude membuat setiap shot: storyboard per kalimat, kamera pintar, pemeriksa otomatis.
- `gaya/arga-3d.md`: gaya 3D mainan balok keluarga Arga (alat dari repo Arga, Blender).
- `gaya/kelir-wingit.md`: gaya horor siluet kelir (alat dari repo WINGIT, Remotion), disiapkan untuk nanti.
- `alat/`: `muse.py` (semua perintah), `kamera_pintar.py`, `cahaya_muse.py` (cahaya pilihan Xb), `periksa.py` (pemeriksa otomatis), `sampul_muse.py`, `siapkan.sh`, subtitle, campuran suara, pengukur waktu VO.
- `font/`: huruf Special Elite untuk sampul.
- `video/_templat/`: templat folder video. `video/<nama>/`: satu folder per video buatan Muse.
- `.github/workflows/`: still pratinjau, render dan rakit video, dan pengukur waktu VO di GitHub Actions.
- `PESAN-PERTAMA.md`: pesan pembuka yang ditempel Xb ke Muse.

Repo Arga dan WINGIT hanya dibaca sebagai alat. Semua video baru disimpan di repo ini.
