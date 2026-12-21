# Lintas Selat 2.0 • Proposal

Versi publik tanpa lembar identitas. [Petunjuk dan demo](../README.md)

## 1. Tujuan proyek

Lintas Selat menguji bagaimana ketelitian prediksi, pilihan parasut, gerak dek, dan angin memengaruhi pengiriman paket dari drone. Lima topik dari Modul 3, 7, 8, 9 dan 10 diuji dalam simulasi yang bisa diulang.

## 2. Rancangan Game

### 2.1 Tujuan dan alur permainan

Pilih Main dan salah satu mode. Atur tinggi dan laju, lalu tekan Enter. Lepaskan paket dengan Spasi sebelum detik kedelapan. Pusat paket harus berada dalam radius 1,5 m dari pusat dek ketika tiba. Pemain menang setelah tiga kiriman berhasil. Paket atau baterai yang habis lebih dahulu mengakhiri misi.

### 2.2 Peran komputasi numerik

Simulation menyediakan demo D dan prediksi berulang. Adventure menawarkan Easy, Normal dan Hard dengan 8, 6 dan 4 paket. Pemain mengendalikan laju serta ketinggian memakai panah. C mengaktifkan parasut dan Q memilih hukum hambatan. Tab membandingkan prediksi dengan kontak. F membuka statistik dan S mengatur suara.

### 2.3 Lingkungan pengembangan

Python 3.13 dan Pygame 2.6.1. Gambar piksel dan audio dibuat melalui kode. GitHub Actions menguji kode, membuat aplikasi Windows dan menjalankan demo otomatis.

## 3. Pemetaan topik ke mekanik Game

Lima topik dari lima modul. Euler dan RK4 merupakan satu topik persamaan diferensial biasa.

| Modul | Metode | Perhitungan dan dampak | Penanggung jawab |
| --- | --- | --- | --- |
| 3 | Biseksi | Durasi jatuh menentukan saat paket tiba. | Roufiel Hadi |
| 7 | Euler dan RK4 | Integrasi kecepatan menentukan jarak paket. | Roufiel Hadi |
| 8 | Interpolasi linear | Posisi dek saat tiba menentukan status kiriman. | Roufiel Hadi |
| 9 | Monte Carlo | Proporsi paket masuk memperkirakan risiko angin. | Roufiel Hadi |
| 10 | Optimasi Newton | Waktu lepas yang meminimalkan selisih menjadi panduan. | Roufiel Hadi |

### 3.1 Model numerik untuk tiap topik

Pada Simulation dasar, drone melaju V (m/s) pada tinggi H (m). Paket lepas pada r dan jatuh selama T sekon. Angin w positif ke kanan. Gunakan g = 9,81 m/s² dan k = 0,2 s⁻¹.

3. Biseksi mencari y(t) = H − (g/k)[t − (1 − exp(−kt))/k] = 0 pada [0, 6] s [1, 2].

7. Integrasikan x′ = v dan v′ = k(w − v) dari (0, V) sampai T dengan Euler atau RK4 [3].

8. Interpolasikan posisi kapal S(r + T). Selisih d = Vr + x(T) − S(r + T) dalam meter.

9. Estimasi peluang dari proporsi N sampel angin dengan |d| ≤ 1,5.

10. Pada ruas berkecepatan u, minimalkan J = d² memakai r baru = r − d/(V − u). Batasi pada ruas yang sah dan 0–8 s. Pilih kandidat dengan J terkecil.

## 4. Rencana pengujian dan percobaan

Kasus utama di Teluk Pagi memakai laju 10 m/s, tinggi 16 m, waktu lepas 2,625 s dan angin nominal 0 m/s. Tekan D saat persiapan untuk mengulang waktu pelepasan ini secara otomatis.

| Topik | Kasus dan acuan | Ukuran | Kriteria |
| --- | --- | --- | --- |
| Biseksi | Akar Newton untuk H = 16 m | Galat T | ≤ ε |
| Euler / RK4 | Jarak analitik pada T sama | Galat jarak | Turun saat h dibagi dua |
| Interpolasi | S(2) = 43 m pada rute kedua | Posisi kapal | Tepat 43 m |
| Monte Carlo | Peluang dari interval angin | Galat peluang | < 0,08 untuk seed 42 |
| Newton | Cari r saat d = 0 | \|d\| optimal | < 10⁻⁶ m |

Ubah hanya parameter pada kolom pertama. Pertahankan Euler, h = 0,02 s dan ε = 0,001 s kecuali jika sedang diuji. Uji interpolasi memakai Karang Barat dan X = 42 m. Uji angin memakai seed 42 dan amplitudo 2 m/s.

| Parameter | A | B | Catatan |
| --- | --- | --- | --- |
| Toleransi ε | 0,001 s | 0,25 s | T dan prediksi |
| Langkah h | 0,02 s | 0,5 s | Galat posisi |
| Waktu tiba | 2 s | 6 s | Posisi dan status |
| Jumlah sampel | 64 | 256 | Peluang masuk |
| Tinggi H | 16 m | 20 m | Waktu optimal |

### 4.1 Dugaan hasil

Prediksi Euler dengan langkah besar dapat melebihkan jarak. Kontak terperinci harus konsisten untuk pelepasan identik. Perubahan tinggi atau parasut mengubah gerak fisik. Sampel lebih banyak diharapkan menurunkan varians prakiraan angin.

### 4.2 Rencana pembagian pekerjaan

Roufiel Hadi menangani model, implementasi, animasi, pengujian dan dokumentasi.

## 5. Landasan ilmiah dan rancangan simulasi

### 5.1 Konteks dan batas model

MPA Singapura mendokumentasikan pengiriman drone ke kapal Kota Nasrat [4]. Permainan mengambil konteks tersebut dan memakai rute fiktif. Nilai angin, gelombang dan konsumsi daya adalah parameter simulasi pendidikan.

Kasus dasar mengikuti hambatan linear [1] dan batas biseksi [2]. Di Adventure, waktu kontak memenuhi y(T) = z(r + T), dengan gerak naik turun dek z(t) = A sin(1,9t + φ). Normal memakai A = 0,45 m dan Hard 0,95 m. Hard menambahkan angin sinusoidal. Posisi awal kapal berubah antarlintasan.

Uji konvergensi mengadaptasi Yang dkk. [3]. Selain model linear, bandingkan hambatan kuadratik per sumbu. Untuk kecepatan relatif udara b, percepatan hambatan adalah kb atau cb|b|. Parasut menaikkan k dari 0,2 ke 0,85 s⁻¹ dan c dari 0,02 ke 0,085 m⁻¹.

### 5.2 Bukti yang akan disertakan

Pisahkan prediksi dari skor. Gunakan biseksi dengan toleransi 10⁻⁹ s dan RK4 dengan langkah 0,005 s untuk kontak. Verifikasi 6.552 kombinasi setelan dasar, bandingkan parasut dan hukum hambatan, lalu simpan hasil CSV, log tes, cuplikan dan grafik. Sediakan kode, petunjuk, lisensi MIT dan aplikasi Windows.

### 5.3 Kriteria keberhasilan permainan

Uji pendaratan pada dek bergerak, mode jeda, skor, rekor, baterai dan perubahan laju. Kriteria numerik mencakup residu ketinggian kurang dari 10⁻⁶ m di kasus dasar serta konsistensi skor untuk waktu pelepasan identik. Rentang uji mencakup tiga rute, tujuh laju, 13 tinggi, dua integrator, empat langkah dan tiga toleransi.

### 5.4 Daftar pustaka

[1] Morales, D. A. (2011). A generalization on projectile motion with linear resistance. Canadian Journal of Physics, 89(12), 1233–1250.  [Sumber](https://doi.org/10.1139/p11-121)

[2] Sikorski, K. (1982). Bisection is optimal. Numerische Mathematik, 40, 111–117.  [Sumber](https://doi.org/10.1007/BF01459080)

[3] Yang, Y., Qiu, X., & Jia, W. (2026). Numerical investigation of projectile motion with quadratic drag: a computational approach for undergraduate physics teaching. European Journal of Physics, 47, 045010.  [Sumber](https://doi.org/10.1088/1361-6404/ae8c8d)

[4] Maritime and Port Authority of Singapore. (25 Juni 2020). Approved Cases of Crew Change Cross 13,000 as Singapore Observes Day of The Seafarer. Siaran pers MPA, paragraf 4 [Sumber](https://www.mpa.gov.sg/media-centre/details/approved-cases-of-crew-change-cross-13-000-as-singapore-observes-day-of-the-seafarer)
