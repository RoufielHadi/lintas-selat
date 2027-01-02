# Validasi cakupan atlas dan simulasi

Uji melalui python validate.py dengan argumen path Godot konsol atau godot pada PATH. Pengujian memakai Godot 4.8 stable Windows x64. Render preview.gd memakai Vulkan Forward+ pada GeForce RTX 2050. Tidak ada pengukuran FPS.

## Kampanye Ekspedisi Maritim

| Uji kontrol dari awal | Kiriman berhasil | Berkas |
|---|---:|---|
| Mudah | 89/89 | [log](bukti/kampanye0.txt) |
| Sedang | 89/89 | [log](bukti/kampanye1.txt) |
| Sulit | 111/111 | [log](bukti/kampanye2.txt) |

campaign_test.gd menerbangkan drone melalui titik lintasan menggunakan masukan terbatas per sumbu. Posisi paket tidak dipindah ke kapal. Pengendali menghindari rintangan dari samping, menjemput korban bila disyaratkan, lalu memilih waktu lepas menggunakan prediksi internal, termasuk pada tingkat Sulit. Hasil berlaku untuk kontrak reguler dengan alat standar. Uji ini tidak membuktikan kelayakan semua kombinasi alat dan kontrak.

journey_test.gd menguji dari menu ke dua kiriman Priok, membuka ulang adegan pada checkpoint, membuka Benoa, menjatuhkan peti ke laut, menabrak derek, kehabisan daya, mengganti kamera, jeda, mengulang, memilih RK45 dan merender preset rendah dan tinggi. Kiriman pertama 0,8 kg menghasilkan galat pusat sekitar 0,6445 m. Render atlas lima lokasi diperiksa pada 1280×720, 1366×768 dan 1920×1080. Tes dijalankan di proyek, sedangkan uji EXE membatasi eksekusi pada 100 frame per renderer. Keduanya keluar dengan kode 0. Vulkan mencatat peringatan pencarian manifes layer di registry, tanpa kesalahan pemuatan game.

### Perbedaan model

Kesulitan mengatur radius 3, 2,5 dan 2 m. Lebar serta panjang dek diperiksa terpisah dan kabin menghalangi paket. Posisi lateral kapal x = 11 sin(0,19 s t / 0,4), dengan s parameter kecepatan dari kampanye. Mode pembanding verify.gd tetap menggunakan laju fase 0,19 rad/s dan massa 1 kg. Definisi model di bawah merujuk pada kasus pembanding itu.

## Data dan misi awal

- 30 nama dan nilai angin cocok dengan voyage.ALL_PORTS. 60 titik KML sesuai koordinat JSON. Di semua kisi terdapat air dan darat. Kotak sampel di sekitar asal hingga radius indeks ceil(83 / jarak sampel) seluruhnya masuk kelas air 80.
- Tanjung Priok berhasil dengan 200 langkah maju dan kanan lalu 740 langkah maju dan Spasi. Posisi pusat paket saat diterima sekitar (10,4934, 2,1311, −54,7187) m.
- Pelepasan terkendali dari (3,12,−54) m dengan kecepatan nol diterima di 30 lokasi. Pengujian ini mengisolasi fase jatuh. Kontrol jatuh di luar kapal dari (20,12,−54) m terdeteksi mencapai air. Profil uji menyimpan dan memuat 30 tanda selesai.
- Lokasi geografis dan kesamaan visual dinilai terpisah. Tes ini tidak memeriksa kecocokan tiap bangunan.

## Kesetaraan integrator

Pada kasus linier satu dimensi, x awal 0 m, v awal 10 m/s, angin −3 m/s, k = 0,2 per detik, tanpa gravitasi, 100 langkah 0,02 s. Batas selisih absolut 1e−11 untuk masing-masing komponen. Nilai terbesar dari selisih angka x dan v sesudah serialisasi konsol ditampilkan di bawah.

| Metode | x Godot (m) | v Godot (m/s) | Selisih terbesar terhadap Python |
|---|---:|---:|---:|
| Euler | 15,464132867278 | 5,7071734265444 | 7,11e−15 |
| Heun | 15,4291503924857 | 5,7141699215029 | 3,55e−14 |
| Midpoint | 15,4291503924857 | 5,7141699215029 | 3,55e−14 |
| RK4 | 15,4291970076461 | 5,7141605984708 | 4,44e−14 |

Selisih ini mengukur kesetaraan implementasi pada satu kasus. Galat diskretisasi terhadap solusi analitik adalah besaran lain.

## Model penerbangan

Satuan meter, sekon dan kilogram. +Y ke atas, −Z menuju perairan dan +X ke kanan. Posisi serta kecepatan disimpan dalam PackedFloat64Array. Kontrol, geometri kontak dan rendering menggunakan Vector3 presisi standar. Langkah RK4 1/120 s. Percepatan = kontrol − g e_y − (k/m) ||v−w|| (v−w). Drone 6 kg memakai k = 0,09 kg/m dan bantuan stabilisasi. Paket 1 kg memakai k = 0,019 kg/m. Angin melintang konstan per lokasi. Baterai adalah indikator permainan empiris.

Kontak mencari perubahan tanda jarak dasar paket terhadap bidang dek, lalu biseksi hingga lebar interval waktu ≤ 1 µs. Posisi di dalam satu langkah diinterpolasi linier, sudut dek mengikuti waktu. Batas tersebut mengukur lebar interval saja. Pusat dasar paket harus masuk lingkaran radius 3 m. Kabin memakai batas kotak lokal sederhana. Rumus tinggi gelombang sama di shader dan simulasi di sekitar kapal. Shader meredam gelombang jauh dari area misi.
