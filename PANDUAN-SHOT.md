# Panduan shot: cara Claude membuat video Arga

Panduan ini menjelaskan cara kerja Claude untuk setiap shot, supaya hasil Muse sedekat mungkin dengan video Arga buatan Claude. Baca bersama `ATURAN.md` (aturan Xb) dan `gaya/arga-3d.md` (alat).

Tiga alat yang membuat hasilnya setara:

1. **Kamera pintar** (`alat/kamera_pintar.py`): posisi kamera dihitung dari wajah tokoh yang sebenarnya.
2. **Pemeriksa otomatis** (`alat/periksa.py`): mengukur setiap shot sebelum render dan menandai yang gagal.
3. **Daftar periksa tiap shot** di bawah, yang kamu cek sendiri di still.

## 1. Urutan kerja satu video

1. Baca narasi sampai paham. Kalau ada yang belum jelas, tanya Xb dulu.
2. Ukur waktu VO (workflow Waktu VO) supaya tiap kalimat punya detik mulai dan selesai.
3. Tulis storyboard per kalimat (bagian 2). Kirim ke Xb, tunggu setuju.
4. Tulis `adegan.py`: latar, tokoh baru, benda, gerak, ekspresi, lalu kamera pintar, lalu `cahaya_muse`.
5. Push `minta_still.txt` dengan `frame=shot`. GitHub merender satu still di tengah setiap shot dan menjalankan pemeriksa.
6. Buka `lembar_periksa_cepat.png` dan `periksa.md` di cabang `hasil`. Perbaiki semua shot merah (GAGAL), cek yang kuning.
7. Ulangi 5 sampai 6 sampai tidak ada yang merah. Baru kirim lembar kontak ke Xb.
8. Render hanya setelah Xb setuju. Workflow render menjalankan pemeriksa lagi dan berhenti kalau ada yang gagal.

## 2. Storyboard per kalimat

Satu baris per shot. Kalimat panjang dipecah jadi beberapa shot, satu per kejadian atau frasa. Kode shot dipakai lagi di `adegan.py` (`S.shot("3b", ...)`) dan di laporan pemeriksa.

| # | Detik | Frasa | Yang terlihat | Kamera (resep) | Gerak tokoh dan latar | Cahaya terlihat |
|---|---|---|---|---|---|---|
| 1a | 0,0 | "Sabtu pagi," | Halaman belakang, jemuran bergoyang, tokoh kecil di tengah | `lebar` dari pagar, lensa 24 | Kain jemuran bergoyang pelan, burung lewat | Matahari pagi, jendela dapur menyala |
| 1b | 1,4 | "ada kucing oranye gendut" | Kucing duduk di depan pintu | `benda` / `depan` kucing, rendah | Ekor melambai, kepala menoleh | Lampu teras |
| 2a | 3,0 | ARGA: "Jangan bilang Bunda, ya," | Wajah Arga berbisik, jari di bibir | `depan` Arga dekat, serong 15 | Bibir sinkron, mata melirik pintu | Lampu dapur di belakang, buram |
| 2b | 4,6 | (reaksi) | Kucing berkedip | `depan` kucing | Kedip, telinga bergerak | - |

Aturan ritme Claude:

- Satu shot rata-rata 2 sampai 3 detik. Lebih dari 4,5 detik dipecah.
- Selang-seling: wajah pembicara, wajah yang bereaksi, dua tokoh, sisipan benda. Jangan dua shot berturut-turut dengan ukuran dan sudut yang sama.
- Setiap kalimat dialog: wajah pembicara terlihat dari depan atau serong, bibir sinkron.
- Setiap kalimat penting punya reaksi wajah yang jelas (kaget, nyengir, kesal) lewat `Ekspresi.emosi`.
- Setiap bagian dibuka shot lebar yang memperlihatkan tempat dan tokoh kecil di dunia berlapis.
- Layar HP penuh paling banyak 1 dari 6 shot.

## 3. Kamera pintar

Jangan menulis koordinat kamera dengan tangan untuk shot wajah. Tokoh bergerak, jadi angka tetap mudah berakhir di belakang kepala, di dalam badan, atau terlalu dekat. Itu sebabnya still Kucing Putri yang pertama banyak memperlihatkan belakang kepala.

Panggil sesudah semua gerak tokoh ditanam (`tanam()`), sebelum `cahaya_muse.terapkan(sc)`:

```python
from kamera_pintar import Sutradara

S = Sutradara(sc)
S.shot("1a", f0, f1).lebar(dari=(0.4, -4.0, 1.6), ke=(0.0, 0.5, 1.0))   # pembuka
S.shot("1b", f0, f1).depan(bunda, ukuran="dekat", sudut=20)            # wajah satu tokoh
S.shot("2", f0, f1).dua(arga, nayla)                                   # dua tokoh, dua wajah
S.shot("3", f0, f1).balik_bahu(dari=bunda, ke=arga)                    # dari balik bahu
S.shot("4", f0, f1).benda(piring, lebar=0.5, tinggi=0.35)              # sisipan benda
S.selesai()
```

| Resep | Kapan | Catatan |
|---|---|---|
| `lebar(dari, ke)` | Pembuka bagian, pindah tempat, adegan ramai | Satu-satunya resep dengan posisi tangan. Lensa 22 sampai 28, fstop 5,6 |
| `depan(t, ukuran, sudut)` | Pembicara, reaksi | ukuran: `dekat` (kepala dan bahu), `bahu`, `setengah`, `penuh`. sudut 10 sampai 30 lebih hidup daripada 0 |
| `dua(t1, t2)` | Debat, saling pandang, dua tokoh bersama | Kamera di sisi yang membuat kedua wajah terlihat |
| `balik_bahu(dari, ke)` | Percakapan, satu tokoh mendengar | Kepala `dari` di tepi gambar, wajah `ke` jelas |
| `benda(ob)` | Surat, piring, HP, kantong | Tulis kode shot-nya di `SHOT_BENDA` di `data.py` |
| `bebas(dari, sasaran)` | Shot khusus yang tidak cocok resep lain | Tetap diperiksa |

Tambahan: `dorong=True` di `depan` untuk dorong pelan ke wajah saat kalimat penting. Kalau log menulis `[kamera] PERINGATAN: tidak ada sudut yang bersih`, ubah `sudut`, ukuran, atau posisi tokoh.

Tokoh yang tidak main di shot itu harus dipindah jauh dari set (misalnya `x=60`) tepat sebelum potongan shot, jangan dibiarkan menunggu di dekat kamera. Tokoh yang menunggu di dekat set akan masuk gambar sebagai kepala besar di depan lensa.

## 4. Angka acuan dari video Claude

- Kepala keluarga Arga lebarnya 0,66 m. Jarak duduk dua tokoh 0,84 m.
- Lensa potret 30 sampai 40 mm, shot lebar 22 sampai 28 mm. Kamera setinggi mata, sedikit di atas.
- Close-up "dekat": lebar gambar sekitar 0,95 m di wajah, sehingga kepala dan bahu utuh.
- Kepala tidak boleh terpotong di atas kecuali satu shot kaget sangat dekat per bagian.
- 30 fps, 1080x1920. Render akhir 16 sampel (keputusan Xb), sudah diatur otomatis.

## 5. Wajah dan tokoh

- Keluarga Arga: `KC.buat(...)` dan `KC.SKALA`, wajah `WE.pasang(t, folder)` (wajah_ekspresif).
- **Wajib** panggil `bpy.context.view_layer.update()` sebelum membuat `EW.Ekspresi(...)`. Tanpa ini mata dan alis tertinggal di dalam kepala dan wajah tampak tanpa mata. Ini terjadi di still Kucing Putri yang pertama.
- Tokoh baru (tetangga, guru, hewan): buat sendiri untuk video itu. Wajah digambar dengan mata, alis, mulut, detail (rambut, keriput), tidak pernah lingkaran atau oval putih.
- Supaya pemeriksa mengenali tokoh baru, beri objek kosong kepala bernama `<nama>_kepala`, dengan wajah menghadap sumbu -Y lokal, dan bagian matanya bernama `<nama>_mata...`.

## 6. Cahaya, gerak, suara

- Dalam ruangan dan malam: lampu terlihat di shot lebar dan sedang (bohlam dengan bahan cahaya + `R.lampu_titik`). Bayangan tokoh menjauhi lampu (`CL.bayang_kontak`).
- Panggil `cahaya_muse.terapkan(sc)` paling akhir di `bangun()`: cahaya pilihan Xb (hangat, bayangan terlihat, warna dinding kelihatan, wajah terbaca). Jangan memanggil `cahaya_terang` langsung: itu membuat dinding pucat.
- Semua tokoh bergerak kepala (napas dan goyang otomatis dari `Gerak`, tambah `toleh`). Latar bergerak: daun, kain, tirai, air. Angin pelan kecuali narasi menyebut angin kencang.
- Suara latar dari kode (numpy) di `suara_latar.py`, sinkron dengan `KEJADIAN`. Tanpa derak api, tanpa langkah kaki kecuali Xb minta.

## 7. Sampul

`kamera_sampul(sc)` di `adegan.py` adalah kamera khusus, bukan potongan adegan. Satu wajah dekat dengan ekspresi kuat, lampu terlihat. Alat sampul otomatis memberi tokoh garis tepi putih tipis bercahaya dan menulis judul huruf Special Elite dari `JUDUL` di `data.py`.

## 8. Pemeriksa otomatis

`python alat/muse.py periksa <nama>` atau otomatis di workflow still dan render. Hasil per shot:

| Status | Arti |
|---|---|
| LOLOS (hijau) | Tidak ada masalah yang terukur |
| PERINGATAN (kuning) | Lihat still-nya sendiri, misalnya shot lebar tanpa lampu terlihat |
| GAGAL (merah) | Harus diperbaiki sebelum dikirim ke Xb. Render berhenti |

Yang diukur: kamera di dalam benda atau menempel benda; wajah tidak terlihat dari depan; belakang kepala memenuhi gambar; kepala terlalu dekat atau terpotong di atas; mata tertinggal di dalam kepala atau hilang; kepala tokoh diam; latar diam; lampu tidak terlihat; framing sama dengan shot sebelumnya; tata letak dipakai lebih dari 2 kali; shot terlalu pendek atau panjang; storyboard kurang dari jumlah kalimat; suara derak api atau langkah kaki di `suara_latar.py`.

Pemeriksa mengukur geometri, bukan rasa. Lolos pemeriksa belum berarti bagus: tetap lihat setiap still dan bandingkan dengan still contoh. `PENGECUALIAN` di `data.py` hanya boleh diisi kalau Xb sendiri meminta shot itu.
