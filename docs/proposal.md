# Proposal • Lintas Selat 17.0 — Laboratorium dan Mode Presentasi Dosen

Proyek individu. [Panduan dan demo](../README.md)

## 1. Ketentuan dan pilihan topik

Buat satu game yang menggunakan metode numerik dalam simulasi atau mekaniknya. Bahasa pemrograman bebas. Pilih dua topik dari modul berbeda untuk setiap anggota.

| 1 mahasiswa | 2 mahasiswa | 3 mahasiswa |
| --- | --- | --- |
| 2 topik | 4 topik | 6 topik |

### Daftar topik

| Modul | Topik | CPMK |
| --- | --- | --- |
| 2 | Ekspansi deret Taylor, Fourier, dan konvergensi | CPMK4 |
| 3 | Solusi persamaan nirlanjar dengan metode tertutup dan terbuka | CPMK3 |
| 4 | Solusi sistem persamaan lanjar dengan metode eliminasi dan iteratif | CPMK2 |
| 5 | Integrasi numerik dengan metode segi empat, trapesium, dan Simpson | CPMK4 |
| 6 | Turunan numerik dengan beda maju, mundur, dan titik tengah | CPMK2 |
| 7 | Solusi persamaan diferensial biasa (PDB) dengan Euler dan Runge–Kutta | CPMK5 |
| 8 | Interpolasi, regresi linear, dan kuadrat terkecil | CPMK4 |
| 9 | Metode Monte Carlo | CPMK5 |
| 10 | Optimasi dengan Gradient Descent, Newton, dan Simulated Annealing |  |

## 2. Rancangan Game

### 2.1 Tujuan dan alur permainan

Pemain mengirim 2–4 peti ke kapal per level di 30 pelabuhan. Ada 90 level dan 30 operasi tambahan. Semua peti harus tiba di dek tujuan, di dalam radius, dengan energi di bawah batas dan daya tersisa. Pemain kalah jika kesempatan tersisa lebih sedikit daripada jumlah peti yang belum diterima. Batas energi obat 0,8 kg di Tanjung Priok adalah 71,2 J. Dalam uji alat, jatuh bebas menghasilkan 102,39 J, parasut 16,40 J dan winch 9,55 J. Memilih alat yang tepat sama pentingnya dengan membidik pusat dek.

### 2.2 Peran komputasi numerik

Biseksi menentukan durasi jatuh. Euler dan RK4 memperkirakan jarak. Interpolasi melacak dek, Newton memberi saran waktu lepas, Monte Carlo mengukur risiko angin dan trapesium menghitung konsumsi daya. Hasilnya terlihat pada panduan bidik, perbandingan alat dan status baterai.

### 2.3 Lingkungan pengembangan

Python 3.13, Pygame 2.6.1 dan Windows. Kode dapat dijalankan melalui python game.py. Kode menggambar 30 panorama piksel dengan bentuk pesisir dan tengara yang disederhanakan. Uji otomatis menyimpan data CSV serta tangkapan layar.

## 3. Pemetaan topik ke mekanik Game

Modul 3 dan 7 memenuhi dua topik utama individu. Euler serta RK4 dihitung sebagai satu topik.

| Modul | Topik dan metode | Perhitungan dan dampak | Penanggung jawab |
| --- | --- | --- | --- |
| 3 | Biseksi | Waktu tiba menentukan posisi dek saat kontak. | Roufiel Hadi |
| 7 | Euler dan RK4 | Jarak mendatar menentukan titik jatuh. | Roufiel Hadi |

Pengayaan dari empat modul tambahan

| Modul | Topik dan metode | Perhitungan dan dampak | Penanggung jawab |
| --- | --- | --- | --- |
| 8 | Interpolasi linear | Pusat sasaran mengikuti waktu tiba. | Roufiel Hadi |
| 9 | Monte Carlo | Peluang masuk membantu menilai risiko angin. | Roufiel Hadi |
| 10 | Optimasi Newton | Saran waktu lepas membantu membidik. | Roufiel Hadi |
| 5 | Trapesium majemuk | Pemakaian daya menentukan kebutuhan servis. | Roufiel Hadi |

![Simulasi](../bukti/gambar/sar12.png)

Gambar 1. Labuan Bajo. Penanda kuning memprediksi letak sekoci 0,7 s kemudian.

### 3.1 Model numerik untuk tiap topik

Gunakan meter, sekon dan kilogram. Pada Simulation dasar, H = 16 m, V = 10 m/s, k = 0,2 s⁻¹ dan w = 0. Sumbu x positif ke kanan. Rute dan cuaca disederhanakan untuk permainan.

### Modul 3   /   Biseksi

Cari akar y(t) = H − (g/k)[t − (1 − exp(−kt))/k]. H adalah tinggi lepas, g = 9,81 m/s² dan k = 0,2 s⁻¹. Tanda positif menyatakan peti masih di atas dek. Mulai dari [0, 6] s dan berhenti saat setengah lebar selang ≤ ε.

### Modul 7   /   Euler dan RK4

Gunakan x′ = v dan v′ = k(w − v). Euler memberi x₁ = x₀ + hv₀ dan v₁ = v₀ + hk(w − v₀). Untuk Y = (x, v), RK4 memakai Y₁ = Y₀ + h(K₁ + 2K₂ + 2K₃ + K₄)/6 dengan kemiringan awal, dua titik tengah dan akhir.

### Modul 8   /   Interpolasi linear

Untuk waktu t di antara dua simpul, hitung α = (t − t₀)/(t₁ − t₀) lalu S(t) = (1 − α)S₀ + αS₁. Posisi kapal S dan paket X diukur dalam meter. Pada dek datar, paket masuk jika |X − S| ≤ 1,5 m.

### Modul 9   /   Monte Carlo

Ambil N sampel angin seragam pada [−2, 2] m/s. Estimator p̂ = Σ I(|dᵢ| ≤ 1,5)/N. Indikator I bernilai satu untuk kiriman di dalam radius. Model linear memberi d(w) = d₀ + aw dengan a = x(1) − x(0) untuk dua nilai angin.

### Modul 10   /   Optimasi Newton

Minimalkan J(r) = d(r)² dengan d = Vr + x(T) − S(r + T). Pada ruas berkecepatan u, J′ = 2d(V − u) dan J″ = 2(V − u)². Bila V ≠ u, gunakan r baru = r − d/(V − u).

### Modul 5   /   Trapesium majemuk

Untuk terbang datar konstan, laju konsumsi P = 1,48 + 0,010v² + 0,00032|v|³ + 0,5m unit/s. v adalah laju relatif terhadap angin dalam m/s dan m massa peti dalam kg. Hitung E ≈ Σ Δt(Pᵢ + Pᵢ₊₁)/2.

### Rancangan eksperimen 17.0

Gunakan [laboratorium 17.0](laboratorium17.md) untuk menguji dua hipotesis pokok. Pada Modul 3, batas galat waktu mengecil ketika toleransi diperketat. Bandingkan toleransi 0,25 s dengan 0,00001 s pada tinggi 10 m, lepas 3 s, h 0,5 s, angin 0 m/s, N 128 dan benih 42. Ukur residu, peluang simulasi dan kesesuaiannya dengan hasil analitik. Kriteria misi adalah batas bawah Wilson acuan minimal 95% dengan maksimal 128 sampel. Pada Modul 7, galat posisi pada 2 s turun saat h berubah dari 0,5 s ke 0,25 s pada angin nol. Periksa orde dengan langkah lebih halus dan laporkan biaya evaluasi.

Rencana pengayaan mencakup pembanding empat metode akar, RK2, RK45 ternormalisasi, integrasi daya, pelacakan kapal serta optimasi nonlinear. Gunakan A untuk menyimpan konfigurasi, B untuk membandingkan, lalu E untuk ekspor.

### Rancangan eksperimen 16.0

Gunakan [laboratorium interaktif](laboratorium16.md) untuk menguji pengaruh toleransi waktu terhadap residu (Modul 3) dan pengaruh h terhadap keputusan pendaratan serta orde (Modul 7). Hipotesis tambahan untuk uji stabilitas adalah gangguan kecepatan Euler meluruh ketika 0 < kh < 2. Tetapkan k = 5 s⁻¹ dan durasi dua detik, lalu bandingkan h = 0,5 dengan 0,25 s. Simpan parameter, faktor penguatan, galat dan jumlah evaluasi melalui ekspor CSV. Eksperimen 15.1 berikut tetap menjadi pembanding untuk kampanye.

### Rancangan eksperimen 15.1

Modul 3 memakai Simulasi Teluk Pagi. Ubah hanya toleransi biseksi dari 0,25 ke 0,001 s dan 0,00001 s. Hipotesisnya, batas galat waktu mengecil dan prediksi dapat berpindah melewati radius 1,5 m. Catat residu tinggi, jumlah pembelahan dan keputusan bidik.

Modul 7 memakai Ekspedisi Priok tanpa angin. Ukur x dan y pada detik pertama terhadap solusi analitik. Bagi dua h dari 0,25 hingga 0,015625 s. Hipotesisnya, galat Euler turun sekitar dua kali dan RK4 sekitar 16 kali. Terima orde teramati dalam 0,05 dari teori pada pasangan terakhir.

Periksa pula tepi kabin, angin berubah dan konsumsi daya. Lihat [Verifikasi numerik 15.1](verifikasi151.md) untuk hasil serta batas interpretasi.

### Skenario pembanding dari kampanye 13.0

Di komputer penerbangan, pemain membandingkan biaya Euler dan RK4 terhadap acuan RK4 dengan h = 0,005 s. Satu langkah Euler memerlukan satu evaluasi turunan dan RK4 memerlukan empat. Pilih langkah terbesar yang memenuhi ambang galat dan anggaran kontrak.

Level 00 mengenalkan muat dan lepas pada angin 0 dan +2 m/s. Uji perubahan laju kabel 3,5 ke 5,5 m/s pada tinggi tetap 16 m. Catat durasi, energi benturan dan jarak. Uji dua urutan prioritas dengan hembusan pada detik 2–8. Bandingkan servis cepat 80% dengan servis penuh.

Uji indikator dengan margin 0,10 m pada 20, 30, 60 dan 120 Hz. Pertahankan benih dan alat. Catat penerimaan di dek. Uji terpisah mencakup tujuh jenis titipan dengan bonus 35 poin.

Di Tanjung Priok, bandingkan prediksi Euler dengan validasi RK4 pada 32 sampel angin identik. Uji empat strategi pada 32 sampel, GPS dan Kalman serta 30 operasi RK45 pada 20, 30, 60 dan 120 Hz. Buka final setelah enam sertifikat wilayah.

## 4. Rencana pengujian dan percobaan

Bandingkan hasil tiap fungsi dengan hitungan manual atau acuan independen. Gunakan nilai sebelum pembulatan ketika menilai galat.

| Topik | Kasus uji dan acuan | Ukuran | Kriteria |
| --- | --- | --- | --- |
| 3 · Biseksi | H = 16 m. Newton memberi T = 1,921695 s. | Galat T | Galat absolut ≤ ε |
| 7 · Euler dan RK4 | V = 10 m/s. Pada T = 1,921143 s, x = 15,951210 m. | Galat jarak Euler | Galat B < A dan < 0,35 m |
| 8 · Interpolasi linear | Karang Barat, X = 42 m. S(2) = 43 dan S(6) = 38 m. | Galat posisi | Galat ≤ 10⁻⁹ m |
| 9 · Monte Carlo | Angin seragam ±2 m/s dan r = 2,625 s. Peluang 0,782053. | Galat peluang | Galat < 0,08 |
| 10 · Optimasi Newton | Teluk Pagi, solusi r = (32 + 2T − x)/8. | Nilai \|d\| | Residu < 10⁻⁶ m |
| 5 · Trapesium majemuk | Tanpa hembusan selama 3 s, v = 9 m/s. Acuan E = 3P. | Galat daya | Galat < 10⁻⁹ unit |

Ubah satu masukan pada setiap pasangan dengan parameter lain tetap. Gunakan benih 42 untuk sampel angin Simulation dan benih 41 untuk kampanye.

| Parameter | Konfigurasi A | Konfigurasi B | Data yang dicatat |
| --- | --- | --- | --- |
| 3 · ε | 0,25 s | 0,001 s | Durasi dan iterasi |
| 7 · h | 0,5 s | 0,25 s | Jarak dan galat |
| 8 · t | 2 s | 6 s | Posisi kapal dan status |
| 9 · N | 64 | 256 | Proporsi diterima |
| 10 · H | 16 m | 20 m | Waktu lepas optimal |
| 5 · m | 0,8 kg | 1,2 kg | Daya terpakai |

### 4.1 Dugaan hasil

Pada waktu lepas tetap, prediksi dapat berubah tanpa mengubah kontak. Galat Euler diperkirakan turun saat langkah dibagi dua. Tabel berikut menyajikan uji awal untuk menentukan sasaran verifikasi.

M3   /   Toleransi lebih ketat diperkirakan memperbaiki prediksi dengan tambahan iterasi.

M7   /   Euler diperkirakan mendekati solusi analitik ketika h diperkecil.

M8   /   Paket yang tetap di X = 42 m diperkirakan keluar dari zona setelah empat detik.

M9   /   Varians turun dengan bertambahnya N. Galat satu percobaan dapat naik atau turun.

M10   /   Paket dari posisi lebih tinggi perlu dilepas lebih awal.

M5   /   Tambahan massa 0,4 kg diperkirakan menambah konsumsi 0,6 unit dalam tiga detik.

| Modul | Hasil A | Hasil B | Acuan B dan galat |
| --- | --- | --- | --- |
| 3 | 2,062500 s | 1,921143 s | 1,921695  /  0,000552 |
| 7 | 16,620129 m | 16,278288 m | 15,951210  /  0,327077 |
| 8 | 43 m | 38 m | 38  /  0 |
| 9 | 0,828125 proporsi | 0,777344 proporsi | 0,782053  /  0,004710 |
| 10 | 2,483108 s | 2,341630 s | 2,341630  /  < 10⁻⁶ |
| 5 | 8,76984 unit | 9,36984 unit | 9,36984  /  < 10⁻¹² |

### 4.2 Rencana pembagian pekerjaan

Roufiel Hadi menangani enam modul, integrasi dengan mekanik pengiriman, desain visual, pengujian fungsi dan kampanye, serta penyusunan laporan.

### Uji integrasi   /   Tanjung Priok

Pilih Easy, benih 41, tanpa peningkatan. Muat obat, gunakan parasut dan bidik Aruna. Periksa radius 1,5 m serta energi di bawah 71,2 J. Selesaikan kiriman kedua dan periksa bintang. Perluas pengujian ke 90 level × 5 kontrak.

Rujukan   /   Morales (2011), doi.org/10.1139/p11-121. Sikorski (1982), doi.org/10.1007/BF01459080. Yang dkk. (2026), doi.org/10.1088/1361-6404/ae8c8d.
