# Lintas Selat 17.0 · Laboratorium dan Mode Presentasi Dosen

Roufiel Hadi · 25TI3101 Komputasi Numerik Praktikum · POLBAN

## 1. Cara demonstrasi

Pilih **L** pada menu utama. Buka halaman 7 dan tekan **D** untuk menguraikan satu langkah RK4. Gunakan panah kanan untuk melihat nilai tahap berikutnya. Tekan **T** untuk mengganti rumus dengan tabel. Semua angka berasal dari percobaan yang sedang aktif.

![Mode presentasi RK4](../bukti/gambar/lab17_d6.png)

| Kontrol | Fungsi |
| --- | --- |
| 1–9, 0 atau Tab | Pilih salah satu dari sepuluh topik |
| ↑ ↓ lalu ← → | Pilih parameter dan ubah nilai dalam laboratorium |
| D dan T | Buka presentasi lalu beralih antara tabel dan rumus |
| ← →, Home, End | Dalam presentasi, telusuri langkah atau lompat ke ujung |
| ↑ ↓ lalu − atau + | Dalam presentasi, ubah parameter langsung |
| Spasi | Ganti metode pada presentasi 1, 3, 6 dan 0. Di lab, jeda animasi 1 atau 2 |
| P, H, N | Di lab, lihat galat total pada 1, histogram dan Newton pada 5 |
| M dan R | Tampilkan misi atau pulihkan parameter awal |
| A, B dan E | Simpan konfigurasi, bandingkan riwayat, ekspor CSV dan laporan |
| Esc | Tutup tampilan aktif atau pulang ke menu |

Gunakan **F11** untuk layar penuh dan **F2** untuk membisukan suara. Tekan R sebelum setiap eksperimen independen karena parameter antarhalaman saling terhubung. Skenario laboratorium tidak menggunakan baterai atau checkpoint kampanye.

## 2. Modul 3 · Biseksi dan pencarian akar

Hipotesis utama adalah memperkecil toleransi memperketat batas galat waktu. Halaman 2 memakai tinggi H dalam meter, k = 0,2 s⁻¹ dan g = 9,81 m/s². Fungsi f(t) = H + 49,05[5(1 − exp(−0,2t)) − t] menyatakan tinggi terhadap dek. Waktu t diukur dalam sekon.

![Tabel biseksi](../bukti/gambar/lab17_table.png)

Untuk H = 16 m, f(0) positif dan f(3) sekitar −20,50 m. Langkah pertama menyisakan [0, 3] s. Setelah 12 pembelahan, batas tengah selang adalah 3/2¹² = 0,000732422 s. Hasil 1,921142578 s dibandingkan dengan Newton independen 1,921694823 s. Selisih 0,000552245 s memenuhi toleransi 0,001 s.

Halaman 6 membandingkan metode dengan syarat berhenti yang sama, yaitu |f| ≤ 0,001 m. Kriteria ini berbeda dari toleransi waktu halaman 2. Gunakan Spasi dalam presentasi untuk memilih metode. Newton dimulai pada 2 s. Secant memakai dua titik awal 0 dan 6 s. Biseksi dan Regula Falsi menjaga selang yang mengapit akar.

| Metode | Langkah | T (s) | Residu mutlak (m) |
| --- | --- | --- | --- |
| Biseksi | 15 | 1,9216919 | 4,58 × 10⁻⁵ |
| Newton | 2 | 1,9216952 | 5,92 × 10⁻⁶ |
| Secant | 6 | 1,9217002 | 8,40 × 10⁻⁵ |
| Regula Falsi | 13 | 1,9216640 | 4,86 × 10⁻⁴ |

Jumlah iterasi bergantung pada tebakan awal, fungsi dan kriteria berhenti. Seluruh 48 kombinasi tinggi dan toleransi waktu diuji dengan skrip uji_lab17.py.

## 3. Modul 7 · Integrasi dan stabilitas

Hipotesisnya, pada interval mulus dengan h dibagi dua, galat global Euler mendekati separuh dan RK4 mendekati seperenam belas. Untuk perbandingan pada waktu tetap, halaman 3 dan 7 mengukur x setelah 2 s dengan v₀ = 10 m/s dan angin w = 0 m/s. Gunakan x′ = v dan v′ = 0,2(w − v). Acuan x(t) = wt + 5(10 − w)(1 − exp(−0,2t)).

| Metode | Galat h = 0,5 s (m) | Galat h = 0,25 s (m) |
| --- | --- | --- |
| Euler | 0,711002 | 0,344981 |
| Heun | 0,024095 | 0,005800 |
| RK2 titik tengah | 0,024095 | 0,005800 |
| RK4 | 1,2144 × 10⁻⁵ | 7,2798 × 10⁻⁷ |

Contoh manual pada h = 0,5 s memberi Euler x₁ = 5 m dan v₁ = 9 m/s. RK4 memberi x₁ = 0,5(10 + 2×9,5 + 2×9,525 + 9,0475)/6 = 4,758125 m. Heun dan titik tengah berimpit karena persamaan linear dengan koefisien tetap. Hitung p = log₂(E(2h)/E(h)) saat memperhalus langkah. Biaya per langkah masing-masing 1, 2, 2 dan 4 evaluasi turunan.

![Prediksi dan kontak acuan](../bukti/gambar/lab17_p.png)

Pada halaman 1, waktu akhir mengikuti biseksi. P menampilkan |ΔT|, residu vertikal, margin dan galat offset total. Garis bertitik putih dan lingkaran menunjukkan lintasan dan kontak acuan. Lingkaran kuning menandai Euler dan kotak hijau RK4. Pada konfigurasi awal, menurunkan h dari 0,5 ke 0,25 s mengubah prediksi Euler dari luar menjadi masuk.

Halaman 4 menguji redaman k yang terpisah. Untuk k = 5 s⁻¹, faktor Euler |1 − kh| turun dari 1,5 ke 0,25. RK45 memakai norma selisih posisi dan kecepatan yang dibagi skala masing-masing. Tiap skala adalah atolᵢ + rtol × max(|yᵢ lama|, |yᵢ baru|). Nilai atol diterapkan dalam m dan m/s sesuai komponen, sedangkan rtol = 0,1 × nilai angka atol. Langkah diterima jika norma q ≤ 1. CSV RK45 menyimpan estimasi q × atol. Galat posisi global dibandingkan terpisah dengan solusi analitik.

## 4. Risiko · Mengapa 100% bisa menyesatkan

Gunakan H = 10 m, h = 0,5 s, waktu lepas r = 3 s, angin dasar nol, 128 sampel, benih 42 dan gangguan seragam ±2 m/s. Ubah hanya toleransi biseksi. Pada halaman 5, gunakan M untuk melihat keputusan misi. Simpan A, ubah toleransi di halaman 2, kembali ke 5 dan tekan B.

![Penolakan keberhasilan semu](../bukti/gambar/lab17_r.png)

| Besaran | ε = 0,25 s | ε = 0,00001 s |
| --- | --- | --- |
| T numerik | 1,312500 s | 1,499159 s |
| Residu tinggi | +2,243634 m | +0,000022 m |
| Peluang prediksi | 100% | 0% |
| Peluang sampel acuan | 0% | 0% |
| Status misi | Belum lulus | Belum lulus |

Akar acuan T* = 1,499160600 s memberi d(w) = 1,954548815 + 0,203873598w meter. Untuk w paling menguntungkan, d minimum masih 1,546802 m. Karena radius hanya 1,5 m, peluang analitik tepat nol. Memperbanyak sampel pada waktu kontak yang bias tidak menyelesaikan masalah.

Penilaian memakai batas bawah Wilson 95% pada sampel acuan dengan N ≤ 128. Prediksi dan acuan memakai urutan gangguan sama. Tekan H untuk 24 kelas histogram, sebaran hingga 256 titik dan perbandingan benih. Sumbu vertikal sebaran hanya memisahkan titik agar mudah dilihat. Tekan N untuk waktu lepas dengan simpangan nominal terkecil menurut RK4. Peluang acuan sesudah Newton diperiksa terpisah.

## 5. Pengayaan · Energi, kapal dan optimasi

Halaman 8 menguji daya terbang datar dengan peti 0,8 kg dan laju relatif v = 9 + at − w selama 3 s. Fungsi P = 1,88 + 0,01v² + 0,00032v³ dalam unit baterai per sekon memakai komponen laju, angin dan massa dari model permainan. Skenario terkendali tidak memasukkan biaya throttle, kenaikan ketinggian atau kerusakan.

| Integrasi | n = 4, a = 2 m/s², w = 0 | Galat terhadap 11,81256 unit |
| --- | --- | --- |
| Persegi panjang kiri | 10,97925 | 0,83331 |
| Trapesium | 11,83677 | 0,02421 |
| Simpson 1/3 | 11,81256 | < 10⁻¹² |

Simpson mengintegralkan polinom kubik ini secara eksak hingga pembulatan. Saat n dinaikkan ke 8, galat trapesium menjadi 0,0060525 unit.

Halaman 9 mengambil sampel S(t) = 32 + 2t + 2,5 sin(1,4t) dari 0 hingga 6 s. Linear, Lagrange global dan spline kubik natural dibandingkan pada titik pilihan dan 121 waktu uji. Kondisi batas spline adalah turunan kedua nol di kedua ujung. Ukuran galat maksimum merupakan maksimum pada kisi uji.

![Optimasi waktu lepas](../bukti/gambar/lab17_9.png)

Halaman 0 memakai kapal yang sama. Angin saat rilis adalah w + 2 sin(2r) dan dianggap tetap selama jatuh. Untuk waktu r dalam [0,5] s, minimalkan J = d² + λ(r + E/10) dengan besaran diskalakan terhadap 1 m, 1 s dan 10 unit energi. E = (3 + 0,08w²)r adalah biaya sintetis sebelum rilis. Newton dan penurunan gradien memakai pengurangan langkah serta proyeksi ke domain. Bandingkan dengan minimum kisi 0,025 s. Coba H = 24 m, w = −6 m/s dan r awal 1 s. Newton berhenti saat kelengkungan tidak positif. Minimum kisi tidak menjamin optimum global kontinu.

## 6. Arsip, laporan dan batas interpretasi

Gunakan A untuk menyimpan konfigurasi dan status misi. B membandingkan arsip terpilih dengan keadaan saat ini. Pilih percobaan menggunakan ← →, gulir hasil dengan ↑ ↓, lalu tekan Enter untuk memuat. Saat menekan E dari Riwayat, laporan membandingkan A terpilih dengan B saat ini. Pilih hanya satu perubahan parameter untuk setiap hipotesis.

![Perbandingan A dan B](../bukti/gambar/lab17_b.png)

Berkas berada di **%USERPROFILE%/LintasSelat/Lab** pada Windows. JSON memuat konfigurasi arsip. CSV UTF-8 memakai pemisah koma, desimal titik dan kolom bagian, indeks, besaran serta nilai. Markdown merangkum konfigurasi dan hasil. Ekspor sebelum meninggalkan sesi untuk mempertahankan bukti mentah. Arsip memuat ulang parameter dan menghitung kembali hasil.

Kontak acuan adalah solusi model Teluk Pagi dengan hambatan linear dan dek datar. Ketepatan terhadap persamaan tidak membuktikan akurasi terhadap drone nyata. Sistem penilaian kampanye tetap terpisah dari eksperimen. Metode tambahan mendukung dua topik utama individu, Modul 3 dan Modul 7.

Untuk reproduksi dari direktori proyek, jalankan python uji_lab17.py untuk tabel dan contoh laporan, python game.py --check-lab untuk uji tampilan, dan python uji.py untuk regresi. Pengujian grafis otomatis tidak menggantikan uji keterbacaan dengan proyektor kelas.
