# Gaya kelir horor siluet (alat dari WINGIT)

Horor wayang kelir: latar berlapis dan detail, tokoh kecil dalam dunia yang ramai, satu lampu hangat, prop sesuai narasi. Video 1080x1920, 60 fps, digambar dengan SVG buatan tangan di Remotion.

Alat diambil dari `~/kerja/wingit-sumber` (hanya baca, lihat `MUSE.md`). Kerjakan di `~/kerja/wingit-kerja`.

## Yang perlu dibaca dulu di wingit-sumber

- `docs/PANDUAN_RITME_KAMERA.md`: tanda ritme per shot (`tahan`, `diam`, `hening`, `kejut`, `dur`, `potong`) dan gerak kamera (`dorong`, `mundur`, `geser`, `ikut`, `getar`).
- `remotion/src/studio/irama/`: mesin `CeritaIrama` dan contoh lengkap `irama/contoh/Ep.tsx` (komposisi `ContohIrama`).
- `remotion/src/studio/visual/`: cahaya (`cahaya.tsx`), wajah close-up detail (`wajah.tsx`), 18 gestur (`gestur.tsx`), cek framing (`framing.ts`).
- `remotion/src/studio/kedung/`: contoh video lengkap terbaru (Ep.tsx, kalimat.ts, tokoh, wajah, rumah, alam, Sampul). Baca untuk belajar strukturnya saja. Tokoh, tempat dan adegannya jangan dipakai ulang.
- `scripts/suara_latar/README.md` dan `scripts/irama/README.md`: suara latar dan penyelarasan VO.

## Langkah

1. **Folder video baru** di repo ini: `video/<nama>/` berisi `narasi.txt`, `storyboard.md`, dan kode Remotion: `Ep.tsx`, `kalimat.ts`, file tokoh, wajah, tempat dan benda yang semuanya baru, plus `Sampul.tsx`.
2. **Waktu kalimat** (`kalimat.ts`): ukur dari VO, misalnya dengan faster-whisper atau `ffmpeg -af silencedetect`. Format sama dengan `studio/kedung/kalimat.ts` (start, end, speech, text per kalimat).
3. **Pasang ke salinan kerja:**
   ```
   cp -r ~/kerja/muse-video/video/<nama> ~/kerja/wingit-kerja/remotion/src/studio/<nama>
   cp vo.mp3 ~/kerja/wingit-kerja/remotion/public/vo/<nama>.mp3
   ```
   Lalu daftarkan komposisi `<Nama>` dan `Sampul<Nama>` di `remotion/src/Root.tsx` salinan kerja, meniru baris `Kedung` dan `SampulKedung`. Perubahan `Root.tsx` ini hanya di salinan kerja; simpan juga potongan barisnya di `video/<nama>/daftar-komposisi.txt` supaya bisa diulang.
4. **Pasang dependensi** sekali: `cd ~/kerja/wingit-kerja/remotion && npm ci`.
5. **Still pratinjau** per shot:
   ```
   npx remotion still src/index.ts <Nama> out/shot01.png --frame=N --gl=angle
   ```
   (tambahkan `--browser-executable=<jalur chrome>` kalau Chrome tidak ditemukan otomatis). Gabungkan jadi lembar kontak dan kirim ke Xb.
6. **Garis waktu dan VO berjeda** (kalau memakai `tahan`/`diam`):
   ```
   npx tsx ../scripts/irama/garis_waktu.ts src/studio/<nama>/Ep.tsx <EKSPOR> ../out/<nama>/garis_waktu.json
   python3 ../scripts/irama/sambung_vo.py vo_asli.wav ../out/<nama>/garis_waktu.json public/vo/<nama>.wav
   ```
7. **Suara latar:** buat skrip baru `video/<nama>/suara_latar.py` di repo ini dengan meniru `scripts/suara_latar/kedung.py` (bahan bunyi dari `sintesis.py`, waktu dari garis waktu yang sama). Daftar bunyi per detik ditulis di `video/<nama>/daftar-suara.md`. Lalu campur:
   ```
   python3 scripts/suara_latar/campur.py vo_48k.wav latar_<nama>.wav remotion/public/vo/<nama>-campur.mp3
   ```
   Ingat: tanpa derak api, tanpa langkah dan duduk-berdiri kecuali diminta.
8. **Render penuh:**
   ```
   npx remotion render src/index.ts <Nama> out/<nama>.mp4 --gl=angle --crf=18 --concurrency=$(nproc)
   ```
   Render 60 fps itu berat. Kalau komputermu lambat, render per potongan dengan `--frames=awal-akhir` lalu sambung dengan ffmpeg.
9. **Sampul:** `npx remotion still src/index.ts Sampul<Nama> out/sampul.png --frame=0 --gl=angle`.

## Ciri gaya yang wajib

- Subtitle kalimat utuh, dua baris.
- Sampul: ilustrasi khusus, font Special Elite (ada di `remotion/public/fonts/special-elite.woff2`), tokoh diberi garis tepi putih tipis bercahaya, teks rata tengah di dalam area aman Shorts.
- Setiap shot lolos daftar periksa di `ATURAN.md` (satu lampu hangat, satu objek utama detail, dunia berlapis, framing baru, sesuai kalimat).
- Wajah close-up digambar detail, tidak pernah oval putih.
