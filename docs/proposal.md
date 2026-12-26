# Lintas Selat 5.1 • Proposal

Versi publik tanpa lembar identitas. [Petunjuk dan demo](../README.md)

## 1. Tujuan proyek

Proyek individu menguji bagaimana pilihan metode memengaruhi prediksi, keputusan pelepasan dan kualitas kiriman. Modul 3 dan 7 menjadi topik utama. Modul 8, 9 dan 10 menjadi pengayaan.

## 2. Rancangan Game

### 2.1 Tujuan dan alur permainan

Pilih Main, tingkat dan pelabuhan. V membuka Flight Computer di dermaga. Muat dengan Enter, pilih alat dengan C dan kapal dengan T. Tekan Spasi untuk melepas, V setelah kontak untuk replay, lalu X bila gagal dan kesempatan masih tersisa.

Pilih kontrak di V, muat peti, hindari rintangan dan lepas dengan Spasi. Menang jika semua peti tiba di dek tujuan dalam radius, energi di bawah batas dan daya tersisa. Kalah jika kesempatan kurang dari sisa peti.

### 2.2 Peran komputasi numerik

Di Simulation, L memilih wilayah, D mengulang kasus Teluk Pagi, A memakai saran Newton dan V mengaktifkan profil UAV [5]. Untuk Adventure Klasik tekan K saat menyorot kesulitan. Dua mode ini memakai tiga kiriman, tenggat 8 s dan radius 1,5 m. Kampanye memakai batas lepas 8,1–10 s, radius 0,9–1,5 m serta batas energi benturan.

### 2.3 Lingkungan pengembangan

Python 3.13 dan Pygame 2.6.1. Gambar piksel dan audio dibuat melalui kode. GitHub Actions menguji kode, membuat aplikasi Windows dan menjalankan demo otomatis.

## 3. Pemetaan topik ke mekanik Game

Lima topik dari lima modul. Euler dan RK4 merupakan satu topik persamaan diferensial biasa.

| Modul | Metode | Perhitungan dan dampak | Penanggung jawab |
| --- | --- | --- | --- |
| 3 | Biseksi | Durasi jatuh menentukan saat paket tiba. | Roufiel Hadi |
| 7 | Euler dan RK4 | Integrasi kecepatan menentukan jarak paket. | Roufiel Hadi |

**Pengayaan**

| Modul | Metode | Perhitungan dan dampak | Penanggung jawab |
| --- | --- | --- | --- |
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

Tinggi sasaran z = A sin(1,9t + φ) + 1,5 sin θ + 0,8 sin ρ dalam meter. Pitch θ = 0,105A sin(1,45t + φ) dan roll ρ = 0,14A sin(2,1t + φ + 0,8) dalam radian. A bernilai 0,45 m di Medium dan 0,95 m di Hard. Hard menambah angin 0,55a sin(2,4t + φ) untuk amplitudo hembusan a.

Uji konvergensi mengadaptasi Yang dkk. [3]. Selain model linear, bandingkan hambatan kuadratik per sumbu. Untuk kecepatan relatif udara b, percepatan hambatan adalah kb atau cb|b|. Parasut menaikkan k dari 0,2 ke 0,85 s⁻¹ dan c dari 0,02 ke 0,085 m⁻¹.

### 5.2 Bukti yang akan disertakan

Uji 13.104 konfigurasi, 18 kampanye klasik, dua pola kendali pada 117 kiriman Nusantara dan pengaruh alat pada energi. Simpan log, CSV dan bukti visual. Uji penggantian baterai dan pemulihan progres.

### 5.3 Kriteria keberhasilan permainan

Targetkan residu tinggi < 10⁻⁶ m dan skor konsisten pada pelepasan identik. Untuk profil V, tetapkan cᵧ = g/4,5² dari laju desain UAV [5]. Bandingkan waktu turun model dari 47 m dengan 11 s terukur. Catat pengaruh asumsi parasut langsung efektif.

## 6. Rancangan kampanye Nusantara

### 6.1 Variasi tugas dan umpan balik

Nama pelabuhan mengacu pada Pelindo [6]. Tata letak, rintangan dan cuaca disusun untuk permainan. Pemain memulai latihan di Tanjung Priok. Level berikutnya mencakup obat darurat, muatan rapuh, konvoi, pencarian dan pertolongan, malam, badai dan navigasi presisi. Pada akhir tingkat, pemain menghadapi beberapa kendala sekaligus.

Tujuh jenis peti memakai massa 0,65–1,20 kg. Pemain mendapat bonus untuk ketelitian dan keberhasilan beruntun. Koin digunakan di bengkel. Setiap pengiriman selesai menjadi titik simpan kampanye. Endless memakai skor lintas pelabuhan.

### 6.2 Keputusan pemain dan model

Pada penerbangan datar, Newton mencari waktu lepas r dengan d(r) = 0. Turunan d diperkirakan dengan beda pusat ±0,005 s. Biseksi mempersempit batas zona ketika √(d² + Δz²) − R berganti tanda. Simulasi Monte Carlo memakai sampel gangguan angin yang sama untuk setiap alat pada waktu lepas yang disarankan bagi alat itu.

Analisis jatuh bebas, parasut dan winch. Model winch menggunakan kabel dengan laju ulur 4,5 m/s serta dua sudut ayunan. Gunakan energi relatif tiga sumbu sebagai dasar evaluasi kondisi muatan.

### 6.3 Rancangan pengujian

Pertahankan kondisi awal saat mengganti alat. Ubah massa saja pada uji daya. Bandingkan galat gaya pada tiga observasi yang dipisahkan dari tujuh data pelatihan. Uji ketuntasan level dengan pilot berkecepatan tetap dan dengan jeda 0,25 s setelah zona hijau muncul. Keberhasilan pilot otomatis perlu dilengkapi uji manusia untuk menilai kenyamanan.

### 6.4 Kontrak dan ketepatan waktu

Di dermaga, V membuka Flight Computer. Pemain memilih kontrak sebelum lepas landas pertama. Economy memberi 100 koin. Express memperpendek tenggat 0,5 s untuk 175 koin. Medical membatasi energi hingga 70 J/kg untuk 250 koin. Storm menggunakan cuaca badai untuk 300 koin. Precision memperkecil radius menjadi 0,90 m untuk 350 koin. Imbalan diberikan setelah level selesai.

Uji 36 level × 5 kontrak (585 kiriman), jeda 0,45 s dan prakiraan N = 32 serta 64. Bandingkan dengan 128 sampel independen. Periksa biaya pulang, replay dan latihan tanpa perubahan progres.

### 6.5 Daftar pustaka

[1] Morales, D. A. (2011). A generalization on projectile motion with linear resistance. Canadian Journal of Physics, 89(12), 1233–1250.  [Sumber](https://doi.org/10.1139/p11-121)

[2] Sikorski, K. (1982). Bisection is optimal. Numerische Mathematik, 40, 111–117.  [Sumber](https://doi.org/10.1007/BF01459080)

[3] Yang, Y., Qiu, X., & Jia, W. (2026). Numerical investigation of projectile motion with quadratic drag: a computational approach for undergraduate physics teaching. European Journal of Physics, 47, 045010.  [Sumber](https://doi.org/10.1088/1361-6404/ae8c8d)

[4] Maritime and Port Authority of Singapore. (25 Juni 2020). Approved Cases of Crew Change Cross 13,000 as Singapore Observes Day of The Seafarer. Siaran pers MPA, paragraf 4 [Sumber](https://www.mpa.gov.sg/media-centre/details/approved-cases-of-crew-change-cross-13-000-as-singapore-observes-day-of-the-seafarer)

[5] Dalkıran, F. Y., & Kırteke, E. (2024). Design and Implementation of A Low-Cost Parachute Landing System for Fixed-Wing Mini Unmanned Aerial Vehicles. Journal of Aviation, 8(3), 198–205.  [Sumber](https://doi.org/10.30518/jav.1479457)

[6] Pelindo. Laporan Tahunan 2024. Daftar cabang pelabuhan.  [Sumber](https://pelindo.co.id/download/id-laporan-tahunan-tahun-2024#page=840)

[7] Serway, R. A., & Jewett, J. W. Physics for Scientists and Engineers, edisi 6, hlm. 166, tabel 6.2 dan gambar 6.18. Data kecepatan terminal filter.  [Sumber](https://www.thatonemathguy.com/uploads/7/0/1/3/70134499/physics_for_scientists_and_engineers_6e_by_serway_and_jewett_3.pdf#page=166)
