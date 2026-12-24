# Aturan video Xb

Berlaku untuk semua video, kedua gaya. Pesan Xb yang terbaru selalu menang kalau berbeda dengan daftar ini.

## Kerja

1. Pahami narasi dulu. Kalau belum paham maksud Xb, tanya dulu. Kalau tugasnya sudah jelas, langsung kerjakan sendiri dengan alatmu, jangan hanya memberi rencana atau tutorial.
2. Buat storyboard per kalimat dulu (apa yang terlihat, kamera, gerak), baru membuat videonya.
3. Kerjakan frame demi frame: visual harus cocok dengan tiap frasa narasi. Contoh: "hiduplah seorang nenek" berarti close-up nenek tua. Kalimat panjang dipecah jadi beberapa adegan.
4. Pecah narasi jadi adegan kecil per kejadian, dengan kamera bervariasi. Contoh: wide, lalu tokoh berjalan, kamera pindah ke belakang, close-up tokoh menoleh.
5. Kirim gambar atau video pratinjau ke Xb dulu. Render dan rakit selalu di GitHub Actions repo muse-video. Push ke cabang kerja video untuk membuat still pratinjau boleh; render penuh dan penggabungan ke `main` hanya setelah Xb setuju.

## Selalu baru

6. Setiap adegan yang butuh karakter, latar, tempat atau aset: buat yang baru. Jangan memodifikasi karakter atau aset yang sudah ada.
7. Setiap video baru, semua adegan juga dibuat baru. Jangan mengambil adegan dari video sebelumnya.
8. Kalau alat lama perlu versi lain, buat salinan dengan nama baru, lalu ubah salinannya.

## Daftar periksa tiap shot

9. Satu sumber cahaya hangat.
10. Satu objek utama yang detail.
11. Tokoh kecil di dunia berlapis: latar belakang, tengah, depan.
12. Framing berbeda dari shot sebelumnya. Satu tata letak shot tidak dipakai lebih dari 2 kali.
13. Adegan sesuai kalimat narasi.
14a. Ada wajah tokoh yang terlihat dari depan atau serong di setiap shot tokoh. Belakang kepala tidak boleh memenuhi gambar.
14b. Kepala dan bahu utuh. Kepala tidak terpotong di atas, kecuali satu shot kaget sangat dekat per bagian.
14c. Kamera tidak pernah di dalam atau menempel tokoh atau benda. Tokoh yang tidak main di shot itu dipindah jauh dari set.
14d. Pemeriksa otomatis (`python alat/muse.py periksa <nama>`) harus tanpa GAGAL sebelum still dikirim ke Xb dan sebelum render. Cara kerjanya di `PANDUAN-SHOT.md`.

## Gerak dan cahaya

14. Semua karakter punya gerak kepala. Latar juga bergerak: pohon, daun, kain, air.
15. Angin pelan untuk narasi santai (daun bergerak pelan). Angin kencang hanya kalau narasi menyebut angin kencang atau suasananya mencekam. Rambut dan kain tokoh ikut tertiup.
16. Adegan malam atau dalam ruangan: lampu terlihat di gambar sebagai sumber cahaya, dan bayangan tokoh jatuh menjauhi lampu.
17. Api lampu minyak harus seperti aslinya: api berkedip, bukan lingkaran putih.

## Wajah

18. Jangan pernah memakai lingkaran atau oval putih sebagai wajah (hantu, pantulan, dll.). Wajah digambar sendiri dengan detail: rambut, mata cekung, keriput, luka.
18a. Mata keluarga Arga harus tampak di depan wajah: panggil `bpy.context.view_layer.update()` sebelum membuat `Ekspresi`.

## Suara latar

19. Setiap video diberi suara latar yang pas dan sinkron dengan visual dan kejadian, dibuat dengan kode (numpy), tanpa sampel dari luar.
20. Jangan pernah memakai bunyi derak api ("krek krek" obor atau lampu).
21. Jangan memberi bunyi langkah kaki atau bunyi duduk/berdiri kecuali Xb minta.
22. Patokan volume: narasi sekitar -14 LUFS. Suara latar tidak pernah hening total, sekitar 17 sampai 20 dB di bawah narasi.

## Subtitle dan sampul

23. Subtitle kalimat utuh, dua baris, di dalam area aman Shorts.
24. Setiap video jadi punya sampul (thumbnail) sendiri: ilustrasi khusus yang dibuat sendiri, bukan potongan adegan video. Huruf Special Elite, tokoh diberi garis tepi putih tipis bercahaya. Teks rata tengah di dalam area aman.

## Render

24a. Render akhir 1080x1920 penuh dengan 16 sampel (keputusan Xb, 21 Des 2026). Jangan render kecil lalu diperbesar.

## Narasi horor

25. Narasi horor yang kamu tulis memakai cerita karangan sendiri, dengan pola ini:
    - Kalimat pertama adalah pantangan atau kepercayaan desa ("Katanya, kalau ..., ...").
    - Tiga bagian pendek: bagian 1 aturan, tokoh dan satu detail kecil yang ditanam; bagian 2 aturan diulang orang tua dan teror naik; bagian 3 tindakan tokoh justru membuka kengerian terakhir.
    - Kalimat pendek, sedikit kata sifat, kengerian dari benda konkret yang berlaku salah.
    - Penutup satu gambar konkret atau satu baris dialog pendek, lalu selesai.
    - Jangan menyalin cerita, kalimat atau tokoh dari kanal lain.
