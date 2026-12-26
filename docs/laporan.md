# Lintas Selat 5.1 • Laporan

Versi publik tanpa lembar identitas. [Petunjuk dan demo](../README.md)

## 1. Masalah dan sasaran permainan

Dapatkah perubahan ketelitian metode mengubah skor untuk paket yang dilepas pada waktu yang sama? Pada langkah 0,5 s, Euler memprediksi selisih 1,778 m dan RK4 memprediksi 1,109 m. Pendaratan terperinci memberi 1,112 m. Dengan batas 1,5 m, paket masuk meskipun Euler memprediksi meleset.

### Posisi kapal pada waktu 0, 4, 8 dan 14 s

| Rute | Posisi pusat dek (m) | Angin dan amplitudo (m/s) |
| --- | --- | --- |
| Teluk Pagi | 32, 40, 48, 60 | 0 ± 2 |
| Karang Barat | 45, 41, 35, 29 | −5 ± 4 |
| Pulau Angin | 36, 48, 56, 74 | +4 ± 6 |
| Muara Kabut | 46, 38, 34, 22 | +3 ± 3 |
| Tanjung Hujan | 34, 42, 46, 58 | −6 ± 5 |
| Selat Badai | 42, 46, 38, 26 | −3 ± 7 |

MPA Singapura mencatat pengiriman drone ke kapal Kota Nasrat [4]. Permainan menggunakan konteks pengiriman itu dan menyederhanakan pelepasan menjadi gerak jatuh bebas dengan hambatan linear [1]. Data rute dan angin dibuat untuk simulasi. Model belum dikalibrasi untuk operasi nyata.

Tabel menunjukkan lintasan nominal. Simulation mengulang kondisi awal dan menyediakan hembusan berbenih tetap melalui G. Adventure Klasik menggeser posisi awal hingga ±3 m. Medium dan Hard menambahkan gelombang, sementara Hard juga mengubah angin selama penerbangan. Besaran tabel memakai arah positif ke kanan.

## 2. Cara bermain dan implementasi

### 2.1 Tujuan dan alur permainan

Pilih Main, tingkat dan pelabuhan. V membuka Flight Computer di dermaga. Muat dengan Enter, pilih alat dengan C dan kapal dengan T. Tekan Spasi untuk melepas, V setelah kontak untuk replay, lalu X bila gagal dan kesempatan masih tersisa.

### 2.2 Peran komputasi numerik

Di Simulation, L memilih wilayah, D mengulang kasus Teluk Pagi, A memakai saran Newton dan V mengaktifkan profil UAV [5]. Untuk Adventure Klasik tekan K saat menyorot kesulitan. Dua mode ini memakai tiga kiriman, tenggat 8 s dan radius 1,5 m. Kampanye memakai batas lepas 8,1–10 s, radius 0,9–1,5 m serta batas energi benturan.

### 2.3 Lingkungan pengembangan

Python 3.13 dan Pygame 2.6.1. Gambar piksel dan audio dibuat melalui kode. GitHub Actions menguji kode, membuat aplikasi Windows dan menjalankan demo otomatis.

## 3. Hubungan metode dengan permainan

Lima topik dari lima modul. Euler dan RK4 merupakan satu topik persamaan diferensial biasa.

| Modul | Metode | Perhitungan dan dampak | Penanggung jawab |
| --- | --- | --- | --- |
| 3 | Biseksi | Durasi jatuh menentukan saat paket tiba. | Roufiel Hadi |
| 7 | Euler dan RK4 | Integrasi kecepatan menentukan jarak paket. | Roufiel Hadi |
| 8 | Interpolasi linear | Posisi dek saat tiba menentukan status kiriman. | Roufiel Hadi |
| 9 | Monte Carlo | Proporsi paket masuk memperkirakan risiko angin. | Roufiel Hadi |
| 10 | Optimasi Newton | Waktu lepas yang meminimalkan selisih menjadi panduan. | Roufiel Hadi |

### 3.1 Model dan satuan

Pada Simulation dasar, drone melaju V (m/s) pada tinggi H (m). Paket lepas pada r dan jatuh selama T sekon. Angin w positif ke kanan. Gunakan g = 9,81 m/s² dan k = 0,2 s⁻¹.

3. Biseksi mencari y(t) = H − (g/k)[t − (1 − exp(−kt))/k] = 0 pada [0, 6] s [1, 2].

7. Integrasikan x′ = v dan v′ = k(w − v) dari (0, V) sampai T dengan Euler atau RK4 [3].

8. Interpolasikan posisi kapal S(r + T). Selisih d = Vr + x(T) − S(r + T) dalam meter.

9. Estimasi peluang dari proporsi N sampel angin dengan |d| ≤ 1,5.

10. Pada ruas berkecepatan u, minimalkan J = d² memakai r baru = r − d/(V − u). Batasi pada ruas yang sah dan 0–8 s. Pilih kandidat dengan J terkecil.

## 4. Pengujian terkontrol

Di Main pilih Simulation. Kasus utama di Teluk Pagi memakai V = 10 m/s, H = 16 m, r = 2,625 s, angin nol, hambatan linear dan tanpa parasut. D mengulang pelepasan pada waktu yang sama.

| Verifikasi | Acuan | Program | Hasil |
| --- | --- | --- | --- |
| Biseksi A | 1,921695 s | 1,921143 s | Lulus |
| Euler, langkah 1 | 5 m | 5 m | Lulus |
| RK4, langkah 1 | 4,758125 m | 4,758125 m | Lulus |

Tekan R sebelum setiap kasus. Jalankan A dengan D, B dengan B lalu D, C dengan E lalu D dan D dengan E, M lalu D. Kolom terakhir menyatakan prediksi metode, sedangkan skor dihitung terpisah.

| Kasus | ε dan h (s) | T (s) dan d (m) | Prediksi |
| --- | --- | --- | --- |
| A. Euler | 0,001 dan 0,02 | 1,92114 dan +1,135 | Masuk |
| B. Euler | 0,25 dan 0,02 | 2,06250 dan +1,803 | Meleset |
| C. Euler | 0,001 dan 0,5 | 1,92114 dan +1,778 | Meleset |
| D. RK4 | 0,001 dan 0,5 | 1,92114 dan +1,109 | Masuk |

### 4.1 Mengapa dua prediksi meleset?

A–B. Toleransi longgar menambah perkiraan durasi jatuh 0,141 s. Selisih prediksi berubah dari 1,135 menjadi 1,803 m.

A–C. Euler menggunakan kecepatan awal selama satu langkah. Pada gerak yang melambat, memperbesar langkah menjadi 0,5 s menambah perkiraan jarak sebesar 0,643 m.

C–D. Dalam empat langkah, RK4 memakai 16 evaluasi turunan dan Euler memakai 4. RK4 memprediksi masuk. Keempat kasus memakai kontak yang sama pada T = 1,921695 s dan menghasilkan 63 poin.

### 4.2 Kontribusi

Roufiel Hadi mengerjakan model, antarmuka, ilustrasi, pengujian serta dokumentasi. Kode ada di lintas/model.py, lintas/gameplay.py dan lintas/art.py. Data tersedia di bukti/data.

## 5. Hitung manual dan verifikasi

### 5.1 Modul 3 • Waktu mencapai dek

Dari vᵧ′ = −g − kvᵧ dan vᵧ(0) = 0 diperoleh fungsi tinggi pada bagian 3.1. Untuk H = 16 m, y(0) = 16 dan y(6) = −106,918 m. Fungsi menurun untuk t > 0. Pada m = 3, y(3) = 16 − 49,05[3 − (1 − exp(−0,6))/0,2] = −20,496 m. Pertahankan bagian selang yang mengapit nol.

| Iterasi | Tengah (s) | Tinggi (m) | Selang baru (s) |
| --- | --- | --- | --- |
| 1 | 3 | −20,496 | 0 hingga 3 |
| 2 | 1,5 | 5,989 | 1,5 hingga 3 |
| 3 | 2,25 | −5,491 | 1,5 hingga 2,25 |
| 4 | 1,875 | 0,724 | 1,875 hingga 2,25 |

Setengah lebar setelah empat pembagian adalah 0,1875 s, memenuhi ε = 0,25 s. T = (1,875 + 2,25)/2 = 2,0625 s. Untuk ε = 0,001 s, 12 pembagian memberi T = 1,921143 s. Selisih terhadap akar Newton 1,921695 s sebesar 0,000552 s, di bawah batas 3/2¹² s [2].

### 5.2 Modul 7 • Euler dan RK4

Untuk z = (x, v), F(z) = (v, k(w − v)). Dengan h = 0,5 s, w = 0 dan z₀ = (0, 10), Euler memberi z₁ = z₀ + hF(z₀) = (5 m, 9 m/s). Gunakan Δ = min(h, T − t) agar langkah terakhir berhenti tepat pada T.

### Empat tahap Runge–Kutta

K₁ = F(z), K₂ = F(z + ΔK₁/2), K₃ = F(z + ΔK₂/2) dan K₄ = F(z + ΔK₃). Tambahkan Δ(K₁ + 2K₂ + 2K₃ + K₄)/6 ke z. Pada angin nol setiap tahap berbentuk (s, −0,2s). Nilai s berturut-turut 10, 9,5, 9,525 dan 9,0475. Maka x₁ = 0,5(10 + 19 + 19,05 + 9,0475)/6 = 4,758125 m dan v₁ = 10 − 0,2x₁ = 9,048375 m/s.

### 5.3 Posisi dunia dan skor

Posisi lepas 10 × 2,625 = 26,25 m. Saat kontak, tambahan jarak 15,954971 m memberi X = 42,204971 m. Dek berada di 41,093390 m. Selisih 1,111581 m memberi 100 − round(50|d|/1,5) = 63 poin. Prediksi Euler A sebesar 1,135135 m hanya memengaruhi panduan. Paket yang meleset atau terlambat dilepas tidak mendapat poin.

## 6. Mode permainan dan penerbangan

![pilih](../bukti/gambar/pilih.png)

Simulation untuk praktikum. Sorot tingkat lalu tekan K untuk membuka Adventure Klasik.

![adventure3](../bukti/gambar/adventure3.png)

Adventure Klasik Hard dengan parasut. Data gerak dan daya tampil selama penerbangan.

## 7. Bukti pengiriman dan perbandingan

![banding](../bukti/gambar/banding.png)

Panel Tab menampilkan selisih terhadap pusat dek. Warna merah menandai prediksi di luar zona.

![menang](../bukti/gambar/menang.png)

Rekap kemenangan dengan tiga paket. Rekor disimpan terpisah untuk tiap mode pada aplikasi.

Pada setelan dasar dan angin nominal, panduan kontak menyarankan pelepasan sekitar 2,49 s, 2,59 s dan 3,32 s. Hard meniadakan bantuan. Statistik dapat dibuka atau ditutup dengan F.

## 8. Validasi dan konvergensi

### 8.1 Acuan independen

Uji waktu memakai Newton dari t = 3 s dengan t baru = t − y(t)/y′(t), y′(t) = (g/k)(exp(−kt) − 1). Dua belas iterasi memberi residu di bawah 10⁻¹⁰ m untuk tinggi 12–24 m. Newton di sini berfungsi sebagai pembanding akar. Optimasi waktu pelepasan dibahas di bagian 9.

Untuk mengisolasi galat integrasi, gunakan xₐ(T) = wT + (V − w)(1 − exp(−kT))/k pada T numerik yang sama. E(h) = |x(T) − xₐ(T)|. Panel Tab membedakan E dari selisih d terhadap kapal. Nilai E yang kecil tetap dapat menghasilkan kiriman meleset jika waktu pelepasannya keliru.

### 8.2 Pembagian langkah

Rancangan pengujian mengikuti perbandingan Euler dan RK4 pada Yang dkk. [3]. Penelitian itu memakai hambatan kuadratik, sementara hambatan linear di sini menyediakan acuan analitik. Untuk T = 1,921142578125 s, hitung p = log₂(E(h)/E(h/2)).

| h (s) | E Euler (m) | E RK4 (m) | p Euler / RK4 |
| --- | --- | --- | --- |
| 0,5 | 0,66892 | 1,0543 × 10⁻⁵ | — |
| 0,25 | 0,32708 | 6,6082 × 10⁻⁷ | 1,03 / 4,00 |
| 0,125 | 0,16338 | 4,2458 × 10⁻⁸ | 1,00 / 3,96 |
| 0,0625 | 0,08183 | 2,6441 × 10⁻⁹ | 1,00 / 4,01 |

Pada kasus ini, membagi h menjadi dua menurunkan galat Euler sekitar dua kali dan RK4 sekitar 16 kali. Sisa langkah dipotong pada T. Perbedaan panjang langkah terakhir menjelaskan mengapa orde terukur sedikit berubah.

### 8.3 Cara mengulang

Jalankan python uji.py. Seluruh 66 tes lulus. Data dan log tersedia di bukti/data.

## 9. Navigasi, risiko dan waktu pelepasan

### 9.1 Modul 8 • Interpolasi posisi kapal

Pada ruas [a, b], S(t) = S(a) + (t − a)(S(b) − S(a))/(b − a). Di Karang Barat, S(2) = 45 + (2/4)(41 − 45) = 43 m. Pada t = 6 s, S(6) = 41 + (2/4)(35 − 41) = 38 m. Untuk mengisolasi pengaruh waktu tiba, tahan posisi paket di 42 m. Selisih berubah dari −1 m (masuk) menjadi +4 m (meleset). Ini merupakan uji fungsi dek dengan data tetap.

### 9.2 Modul 9 • Risiko hembusan

Untuk setiap sampel, tambahkan angin seragam antara −2 dan +2 m/s di Teluk Pagi. Dengan seed 42, empat hembusan pertama sekitar 0,558, −1,900, −0,900 dan −1,107 m/s. Di kasus A, d = 1,135135 + 0,323401 × hembusan. Keempatnya memenuhi |d| ≤ 1,5 sehingga estimasi awal 4/4 = 100%. Sampel kecil ini terlalu optimistis.

Koefisien 0,323401 diperoleh dari selisih jarak dua simulasi dengan angin 1 dan 0 m/s. Model afin memberi batas atas hembusan 1,1282 m/s. Batas bawah efektif −2 m/s. Peluang acuan adalah (1,1282 + 2)/4 ≈ 78,21%. Hanya jumlah sampel yang diubah.

| N | Masuk | Estimasi | Galat (poin %) |
| --- | --- | --- | --- |
| 64 | 53 | 82,81% | 4,61 |
| 256 | 199 | 77,73% | 0,47 |

Pada seed ini, 256 sampel lebih dekat ke acuan. Galat satu percobaan tidak selalu turun ketika N naik. Indikator mengukur risiko menurut prediksi pemain. G memberi satu realisasi hembusan untuk lintasan kontak.

### 9.3 Modul 10 • Newton untuk waktu pelepasan

Minimalkan J(r) = d(r)². Pada ruas berkecepatan u, J′ = 2d(V − u) dan J″ = 2(V − u)². Di Teluk Pagi, u = 2 m/s. Mulai dari r = 2,625 s pada kasus A. Langkah Newton memberi 2,625 − 1,135135/(10 − 2) = 2,483108 s. Program membatasi kandidat ke tiap ruas yang sah dan memilih J terkecil. Untuk V = u, selisih konstan sehingga ujung kiri cukup.

| Tinggi | Durasi jatuh | Saran lepas | d pada 2,625 s |
| --- | --- | --- | --- |
| 16 m | 1,92114 s | 2,48311 s | +1,135 m |
| 20 m | 2,16431 s | 2,34163 s | +2,267 m |

Untuk prediksi Euler, kenaikan tinggi memajukan waktu optimal 0,141 s. Kedua saran memberi |d| < 10⁻⁶ m menurut prediktornya. Panduan presisi tinggi pada H = 16 m memberi 2,486052 s.

## 10. Pendaratan dan eksperimen klasik

### 10.1 Memeriksa kontak pada 13.104 konfigurasi

Paket tiba ketika y(T) − z(r + T) = 0. Kontak menggunakan biseksi dengan toleransi 10⁻⁹ s dan RK4 dengan h = 0,005 s. Animasi mengikuti lintasan ini sampai ketinggian dek. Langkah dan toleransi pemain tetap menentukan prediksi, peluang, dan pembanding pada grafik.

Dari 13.104 kombinasi (6 rute × 7 laju × 13 tinggi × 2 metode × 4 langkah × 3 toleransi), 270 saran meleset. Sebanyak 268 memakai ε = 0,25 s. Dua lainnya terjadi di Tanjung Hujan pada Euler h = 0,5 s, V = 14 m/s dan H = 24 m. Memperkecil ε saja tidak mengatasi galat integrasi. Panduan kontak memberi |d| < 10⁻⁷ m dan residu tinggi < 10⁻⁶ m pada seluruh kasus nominal.

### 10.2 Hambatan dan parasut

Untuk selisih kecepatan udara dan paket b pada setiap sumbu, percepatan hambatan linear adalah kb dan kuadratik cb|b|. Tanpa parasut k = 0,2 s⁻¹ dan c = 0,02 m⁻¹. Dengan parasut k = 0,85 s⁻¹ dan c = 0,085 m⁻¹. Pada jatuh kuadratik dari diam, y(t) = H − ln(cosh(√(gc)t))/c. Uji berikut mempertahankan kondisi awal kasus A.

| Hambatan | Parasut | T (s) dan d (m) | Status |
| --- | --- | --- | --- |
| Linear | Tidak | 1,9217 dan +1,112 | Masuk |
| Linear | Ya | 2,4113 dan −5,573 | Meleset |
| Kuadratik | Tidak | 1,9038 dan +1,324 | Masuk |
| Kuadratik | Ya | 2,2299 dan −2,952 | Meleset |

Bandingkan baris pertama dan kedua untuk pengaruh parasut, kemudian baris pertama dan ketiga untuk hukum hambatan. Pada model linear, parasut memperpanjang jatuh 0,490 s dan memperpendek jarak mendatar 5,705 m. Selisih menjadi negatif karena kapal sudah lebih jauh. Data tersedia dalam bukti/data/fisika.csv.

### 10.3 Kontrol, gelombang dan baterai

Panah mendatar memberi percepatan hingga 4 m/s² dengan laju 6–18 m/s. Panah vertikal menghasilkan laju hingga ±3 m/s pada tinggi 10–24 m. Paket mewarisi kedua komponen laju. Posisi lepas merupakan hasil integrasi gerak drone selama manuver.

Tinggi sasaran z = A sin(1,9t + φ) + 1,5 sin θ + 0,8 sin ρ dalam meter. Pitch θ = 0,105A sin(1,45t + φ) dan roll ρ = 0,14A sin(2,1t + φ + 0,8) dalam radian. A bernilai 0,45 m di Medium dan 0,95 m di Hard. Hard menambah angin 0,55a sin(2,4t + φ) untuk amplitudo hembusan a.

Laju konsumsi daya sebelum pelepasan dalam persen per detik adalah 2 + 0,013V² + 0,6|vᵧ| + 0,5|input mendatar|. Pada 10 m/s tanpa manuver, konsumsi 3,3% per detik. Jeda membekukan posisi dan baterai. Nilai daya tidak mewakili kapasitas baterai drone fisik.

## 11. Pengujian misi dan data penerbangan

### 11.1 Dampak metode pada skor

Di Simulation Utara tekan E lalu A. Ulangi dengan R, E, M, A. Hanya integrator yang berubah. Dengan h = 0,5 s, Euler melepas pada 2,40277 s dan menghasilkan −0,666 m (78 poin). RK4 melepas pada 2,48639 s dan menghasilkan +0,003 m (100 poin). Euler memperkirakan jarak terlalu jauh sehingga melepas lebih awal. Pada demo D waktu lepas tetap dan kedua skor sama. Lihat auto.csv.

### 11.2 Uji setiap tingkat Adventure Klasik

Utara mencakup tiga rute pertama pada tabel bagian 1. Selatan menambahkan kabut dan hujan visual. Pilot uji memeriksa prakiraan RK4 setiap 1/30 s dan melepas saat d ≥ −0,15 m. Dua wilayah × tiga tingkat × tiga seed (19, 42, 2026) menghasilkan 18 kemenangan dalam 54 kiriman. Data kampanye.csv merekam waktu, selisih, skor dan daya. Pilot mengetahui angin aktual sehingga hasil ini hanya menguji alur misi.

### 11.3 Pembanding eksperimen UAV

Dalkıran dan Kırteke [5, hlm. 200–203, Gambar 12–13] merancang parasut untuk 4,5 m/s. Dalam uji UAV sayap tetap, parasut diaktifkan sekitar 47 m dan terbuka dalam 1,42 s. Waktu turun 11 s dan laju vertikal rata-rata 4,27 m/s. Kami memakai laju desain untuk menentukan cᵧ = g/4,5² = 0,48444 m⁻¹. Waktu terukur tidak dipakai untuk menyetel koefisien.

Profil V memakai y(t) = H − ln(cosh(√(gcᵧ)t))/cᵧ dari keadaan diam. Biseksi pada [0, 12] s untuk H = 47 m menghasilkan 10,7624 s. Galat relatif = |10,7624 − 11|/11 × 100% = 2,16%. Laju rata-rata 47/10,7624 = 4,367 m/s berasal dari lintasan yang sama. Lihat uav.csv.

Uji 47 m dijalankan di luar layar. Di game tinggi awal tetap 12–24 m. V mengubah hambatan vertikal dan mengaktifkan parasut. Q mengatur sumbu horizontal. Asumsi parasut langsung efektif dan perbedaan bentuk muatan membatasi penerapan hasil pada paket drone dan kapal nyata.

## 12. Kampanye dan keputusan pemain

![peta1](../bukti/gambar/peta1.png)

Peta interaktif. Lokasi mengacu pada nama pelabuhan Pelindo [6]. Jalur dan cuaca bersifat fiktif.

![dermaga](../bukti/gambar/dermaga.png)

Tujuh peti memiliki tanda dan massa berbeda. Pemain memeriksa pesanan sebelum mengunci peti.

### 12.1 Progres dan pengelolaan energi

Selesaikan 36 level untuk membuka seluruh rute. Tiap tingkat dimulai dari Tanjung Priok. Easy, Medium dan Hard memberi 5, 4 dan 3 percobaan tambahan per level. B mengganti baterai di dermaga. Koin membeli peningkatan permanen. Bintang dan titik simpan dicatat secara lokal.

## 13. Pengaruh alat terhadap benturan

### 13.1 Perhitungan terkontrol

Uji memakai peti obat 0,8 kg di Tanjung Priok, ketinggian 16 m, kecepatan 9 m/s dan tiga detik kendali netral. RK4 memakai h = 0,005 s. Hanya alat yang berubah. Sasaran perbandingan adalah saat lintasan melewati tinggi pusat dek. Percobaan ini tidak mensyaratkan peti tepat di atas kapal.

Untuk parasut, k = (0,2 + 1,02s)/m dengan s = 3u² − 2u³ dan u = (t − 0,32)/0,48 dibatasi ke [0, 1]. Pada t = 0,56 s, u = 0,5 sehingga k = 0,8875 s⁻¹. Winch mengulur kabel L = 1 + 4,5t m. Dua sudut mengikuti persamaan θ″ = (F − 9,81 sin θ)/L − (2L′/L + 0,65)θ′ dengan F berupa percepatan akibat angin relatif dan gerak gantungan.

| Alat | Durasi / jarak | Energi relatif |
| --- | --- | --- |
| Jatuh bebas | 1,953 s / 13,917 m | 102,39 J |
| Parasut | 2,947 s / 9,621 m | 16,40 J |
| Winch | 3,583 s / 8,665 m | 9,55 J |

Energi memakai laju relatif tiga sumbu. Ayunan winch menghasilkan E ≈ 9,55 J, di atas perkiraan 8,10 J jika hanya menghitung laju ulur kabel. Batas peti rapuh adalah 89m = 71,2 J. Jatuh bebas melampaui batas tersebut. Parasut dan winch memperpanjang waktu turun dan mengurangi energi. Data ada di metode4.csv.

![alat1](../bukti/gambar/alat1.png)

Kanopi mengembang bertahap. Dalam permainan, biseksi juga memeriksa dek, kabin, kontainer dan laut.

## 14. Pengujian tambahan dan ketuntasan

### 14.1 Integrasi trapesium untuk pemakaian daya

Hitung Σ Δt(Pᵢ + Pᵢ₊₁)/2. Laju daya dasar per detik P = 1,48 + 0,013v² + 0,5m + 0,6|vᵧ| + 0,5|input laju| + 0,08 max(0, −w). Pada level 9 faktor pengali 1,27. Pada 9 m/s tanpa manuver selama 3 s, massa 0,8 dan 1,2 kg menghabiskan 8,804 dan 9,404 unit. Selisih manual 3 × 0,5 × (1,2 − 0,8) = 0,6 unit. Data ada di daya.csv. Angka ini hanya untuk pengelolaan sumber daya permainan.

### 14.2 Regresi untuk memeriksa hambatan

Pada v(t) = v₀ exp(−kt), kemiringan regresi ln v terhadap t adalah −k. Untuk k = 0,2 s⁻¹, estimasi dari Euler pada h = 0,5 s adalah 0,210420. Pada 0,02 s hasilnya 0,200401. Langkah kecil mengurangi bias integrator (regresi.csv).

Eksperimen terpisah memakai tabel 6.2 Serway dan Jewett [7]. Untuk F ≈ bvⁿ, b = Σ(Fvⁿ)/Σ(v²ⁿ). Tujuh pasangan pertama melatih model dan tiga terakhir mengujinya. Pangkat 1 dan 2 memberi galat absolut rata-rata 0,03660 N dan 0,00782 N. Contoh kuadratik pada 2,80 m/s memberi 0,016665 × 2,80² = 0,13065 N terhadap 0,129 N. Koefisien filter tidak dipindahkan ke drone. Lihat hambatan.csv.

### 14.3 Bukti ketuntasan dan batas uji

Dua pilot menguji 36 kiriman Easy, 36 Medium dan 45 Hard. Pilot pertama mengikuti pusat sasaran pada 30 pembaruan per detik. Pilot kedua menunggu 0,25 s sejak penanda masuk zona hijau pada 20 pembaruan per detik. Keduanya menyelesaikan 117 kiriman pada seed awal. Data ada di nusantara.csv dan reaksi.csv.

Uji terpisah memeriksa salah kapal, kegagalan, animasi, bantuan pelepasan, bengkel, jeda dan pemulihan progres. Pengujian tidak membuktikan semua kombinasi seed dan peningkatan bisa diselesaikan atau bahwa tingkat kesulitan nyaman bagi semua pemain.

### 14.4 Flight Computer dan kontrak

Di dermaga, V membuka Flight Computer. Pemain memilih kontrak sebelum lepas landas pertama. Economy memberi 100 koin. Express memperpendek tenggat 0,5 s untuk 175 koin. Medical membatasi energi hingga 70 J/kg untuk 250 koin. Storm menggunakan cuaca badai untuk 300 koin. Precision memperkecil radius menjadi 0,90 m untuk 350 koin. Imbalan diberikan setelah level selesai.

![Komputer](../bukti/gambar/komputer5.png)

Pada penerbangan datar, Newton mencari waktu lepas r dengan d(r) = 0. Turunan d diperkirakan dengan beda pusat ±0,005 s. Biseksi mempersempit batas zona ketika √(d² + Δz²) − R berganti tanda. Simulasi Monte Carlo memakai sampel gangguan angin yang sama untuk setiap alat pada waktu lepas yang disarankan bagi alat itu.

Di Sorong, Easy, kiriman pertama, benih 41, tinggi 16 m dan laju 9 m/s, parasut berhasil pada 5 dari 32 sampel (15,63%). Winch berhasil pada 25 dari 32 (78,13%), tetapi kebutuhan daya naik dari 13,72 ke 23,44 unit. Ketika hanya N dinaikkan ke 64, hasilnya 13/64 dan 53/64. Persentase ini mengukur skenario angin sintetis, tanpa mengukur keterampilan pemain menghindari rintangan.

### 14.5 Replay dan tantangan akurasi

Tekan V setelah kontak untuk memutar ulang tiga lintasan. Galat Euler dan RK4 pada h = 0,05 s dibandingkan dengan RK4 pada 0,005 s untuk tinggi pusat dek. Kontak aktual memperhitungkan kemiringan dan permukaan yang tersentuh. Koreksi waktu memakai laju lokal tetap dan perlu disesuaikan jika pemain bermanuver.

![Replay](../bukti/gambar/replay5.png)

Di Belawan dan Jayapura pada Hard, pilot menunggu 0,45 s setelah indikator menyala. Seluruh tujuh kiriman berhasil pada benih awal setelah penyesuaian laju waktu saat membidik. Data terdapat di reaksi5.csv. Pengujian ini belum mengukur kenyamanan pemain manusia.

Sesudah misi, V menampilkan lintasan atau alasan gagal sebelum pelepasan. P menjeda, panah menggeser waktu dan mengubah laju. L mengulang bagian akhir penerbangan tanpa mengubah progres. Kesalahan kapal memicu petunjuk T. Grafik Tab memeriksa sasaran, radius dua sumbu, permukaan, energi dan daya.

### 14.6 Pengujian kontrak dan prakiraan

Pilot 20 Hz pada benih 41 menuntaskan 180 pasangan level dan kontrak (585 kiriman) tanpa peningkatan. Medical memakai winch. Di Ambon Easy, sisa 48,15 unit sempat menyebabkan kegagalan kiriman kedua. Batas muat 60 unit memicu servis sebelum kiriman kedua. Pilot memakai laju 9 m/s dan alat bawaan untuk kontrak lain. Pulang otomatis memotong enam unit sekali, termasuk saat memilih X atau kembali lewat peta. Pulang manual mengganti biaya ini dengan dua unit per detik selama 4,5 detik.

Pada 36 kasus Easy (12 pelabuhan × 3 alat), prakiraan 32 sampel dikelompokkan per 20 poin persentase. Untuk lima kasus di rentang 60–<80%, rata-rata 69,38% menjadi 72,97% pada 128 sampel dengan benih terpisah. Ini menguji konsistensi simulasi angin sintetis. Lihat [hasil per kelompok](../bukti/data/kalibrasi51.csv) dan [uji kontrak](../bukti/data/kontrak51.csv). Jalankan `python uji_kontrak.py` terpisah.

## 15. Kesimpulan dan referensi

Membedakan prediksi dan kontak memisahkan galat numerik dari keputusan skor. Dua prediksi meleset pada waktu lepas yang tetap, tetapi kontak selalu menghasilkan 63 poin. Mengganti parasut mengubah gerak yang disimulasikan sehingga hasil pengiriman juga berubah.

Kampanye menggunakan tiga koordinat paket. Angin, rotor dan kontak merupakan model pendidikan. Data UAV [5] dan filter [7] tidak memvalidasi operasi laut.

### Bukti dan berkas pendukung

Jalankan game.py atau dist/LintasSelat.exe dari paket lokal. Repositori https://github.com/RoufielHadi/lintas-selat memuat kode MIT, hasil uji dan rekaman bukti/gambar/nusantara.gif. Foto profil pribadi hanya disertakan secara lokal.

### Daftar pustaka

[1] Morales, D. A. (2011). A generalization on projectile motion with linear resistance. Canadian Journal of Physics, 89(12), 1233–1250.  [Sumber](https://doi.org/10.1139/p11-121)

[2] Sikorski, K. (1982). Bisection is optimal. Numerische Mathematik, 40, 111–117.  [Sumber](https://doi.org/10.1007/BF01459080)

[3] Yang, Y., Qiu, X., & Jia, W. (2026). Numerical investigation of projectile motion with quadratic drag: a computational approach for undergraduate physics teaching. European Journal of Physics, 47, 045010.  [Sumber](https://doi.org/10.1088/1361-6404/ae8c8d)

[4] Maritime and Port Authority of Singapore. (25 Juni 2020). Approved Cases of Crew Change Cross 13,000 as Singapore Observes Day of The Seafarer. Siaran pers MPA, paragraf 4 [Sumber](https://www.mpa.gov.sg/media-centre/details/approved-cases-of-crew-change-cross-13-000-as-singapore-observes-day-of-the-seafarer)

[5] Dalkıran, F. Y., & Kırteke, E. (2024). Design and Implementation of A Low-Cost Parachute Landing System for Fixed-Wing Mini Unmanned Aerial Vehicles. Journal of Aviation, 8(3), 198–205.  [Sumber](https://doi.org/10.30518/jav.1479457)

[6] Pelindo. Laporan Tahunan 2024. Daftar cabang pelabuhan.  [Sumber](https://pelindo.co.id/download/id-laporan-tahunan-tahun-2024#page=840)

[7] Serway, R. A., & Jewett, J. W. Physics for Scientists and Engineers, edisi 6, hlm. 166, tabel 6.2 dan gambar 6.18. Data kecepatan terminal filter.  [Sumber](https://www.thatonemathguy.com/uploads/7/0/1/3/70134499/physics_for_scientists_and_engineers_6e_by_serway_and_jewett_3.pdf#page=166)
