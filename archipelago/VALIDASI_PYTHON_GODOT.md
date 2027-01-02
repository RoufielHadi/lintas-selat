# Validasi cakupan atlas dan simulasi

Uji melalui python validate.py dengan argumen path Godot konsol atau godot pada PATH. Pengujian memakai Godot 4.8 stable Windows x64. Render preview.gd memakai Vulkan Forward+ pada GeForce RTX 2050. Tidak ada pengukuran FPS.

## Data dan misi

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

Kontak mencari perubahan tanda jarak dasar paket terhadap bidang dek, lalu biseksi hingga lebar interval waktu ≤ 1 µs. Posisi di dalam satu langkah diinterpolasi linier, sudut dek mengikuti waktu. Batas tersebut mengukur lebar interval saja. Pusat dasar paket harus masuk lingkaran radius 3 m. Tabrakan kabin rinci belum dimodelkan. Rumus tinggi gelombang sama di shader dan simulasi di sekitar kapal. Shader meredam gelombang jauh dari area misi.
