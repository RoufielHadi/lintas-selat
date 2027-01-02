# Laporan • Lintas Selat 17.0 — Laboratorium dan Mode Presentasi Dosen

## Ekspedisi 3D

### Pembaruan kampanye dan pengujian

Pemain memilih tingkat kesulitan, memeriksa muatan, menyiapkan alat, mengendalikan drone, melepas peti, lalu meninjau hasil kontak. Modul campaign.py mengekspor parameter dari Python. Titik simpan dicatat per kiriman. Urutan pelabuhan mengikuti aturan pembukaan regional. Laju dari Python menjadi parameter frekuensi gerakan sinusoidal kapal, sehingga lintasan kapal 3D berbeda dari lintasan 2D.

Uji kendali otomatis menjalankan 89 kiriman Mudah, 89 Sedang dan 111 Sulit. Semua 289 kiriman berhasil dengan alat standar. Pengendali uji mengatur arah melalui masukan terbatas dan memilih saat pelepasan dari prediksi. Angka tersebut tidak mengukur tingkat keberhasilan pemain manusia. Uji terpisah di Tanjung Priok memeriksa menu, dua kiriman, pemuatan ulang, kegagalan dan pembukaan Benoa.

![Evaluasi pengiriman](../archipelago/bukti/visual/10_misi_berhasil.png)

Laboratorium membandingkan integrator pada lintasan yang sama, termasuk RKF45 adaptif. Perbedaan posisi akhir dan waktu dihitung terhadap RK4 dengan langkah 0,001 s. Hasil akhir lintasan lab mengukur perpotongan bidang dek tanpa menguji seluruh batas kapal. Mode dosen menampilkan tahapan RK4. Implementasi ini belum menggantikan seluruh sepuluh topik versi 17.0.

Dalam [benchmark](../archipelago/benchmark/README.md) Forward+ pada RTX 2050, rata-rata meningkat dari 363,2 menjadi 401,9 FPS tanpa pembatas pada 1280 × 720. EXE Windows x64 berhasil membuka adegan utama pada Forward+ dan Compatibility. Bukti penerbangan lengkap diambil dari proyek Godot. Lihat [paritas dan batas](../archipelago/docs/PARITAS_2D_3D.md).

### Latar belakang versi awal 88967f6

Prototipe [Archipelago Expedition](../archipelago/README_3D.md) menggunakan Godot 4.8 dengan renderer Forward+. Tujuan percobaan adalah menguji apakah medan pesisir berbasis data geografis dapat digunakan untuk latihan pengiriman paket ke kapal bergerak. Versi Python tetap menjadi acuan laboratorium dan kampanye 17.0.

### Data geografis

Peninjauan Google Earth mencakup 30 kawasan dalam enam wilayah. Elevasi Mapzen dan klasifikasi tutupan lahan ESA WorldCover 2021 membentuk kisi 193 × 193 dengan jarak sampel sekitar 19–38 m. Algoritma memilih area air di sekitar pusat acuan dan mengutamakan pantai di belakang drone. [Atlas](../archipelago/ATLAS.md) mencatat jarak dan tautan kedua titik. [Berkas KML](../archipelago/pelabuhan.kml) memuat 60 penanda. Bangunan dan dermaga merupakan model prosedural. Resolusi kisi membatasi representasi dermaga kecil dan perubahan garis pantai. [Sumber dan atribusi](../archipelago/ASSET_LICENSES.md)

![Medan Labuan Bajo dalam Godot](../archipelago/preview4.png)

### Metode dan hasil pengujian awal

RK4 menghitung posisi dan kecepatan setiap 1/120 detik. Setelah pelepasan, paket mewarisi kecepatan drone. Biseksi memperkirakan saat dasar paket melintasi bidang dek miring hingga lebar selang waktu paling besar 1 µs. Keberhasilan ditentukan oleh jarak terhadap pusat sasaran berjari-jari 3 m. Toleransi biseksi hanya mengukur lebar selang pencarian.

| Pengujian | Hasil | Batas interpretasi |
|---|---|---|
| Regresi Python 17.0 | 172 tes lulus | Dijalankan pada salinan terisolasi versi lama |
| Integrator Python dan Godot | Selisih absolut maksimum 4,45 × 10⁻¹⁴ atau kurang | Satu kasus linier, 100 langkah, empat metode |
| Pelepasan terkendali | 30 dari 30 paket diterima | Kondisi awal ditetapkan langsung saat jatuh |
| Penerbangan Tanjung Priok | Paket diterima setelah 940 langkah kendali dan pelepasan | Satu skenario dari titik awal |

Hasil ini mendukung penggunaan prototipe untuk demonstrasi pengiriman. Kesetaraan simulasi tiga dimensi secara umum, performa lintas perangkat dan migrasi seluruh laboratorium masih perlu diuji. Lihat [parameter, hasil terperinci dan cara reproduksi](../archipelago/VALIDASI_PYTHON_GODOT.md).

## Laporan versi Python

[Laporan praktikum 17.0](laboratorium17.md) menjadi acuan untuk versi ini. Lihat [pengaruh toleransi](../bukti/data/lab17/biseksi_B.md), [pengaruh langkah waktu](../bukti/data/lab17/langkah_B.md) dan [hasil regresi](../bukti/data/pengujian170.txt). Pada 17.0, misi Risiko memakai sampel acuan. Untuk mengulang perhitungan jalankan `python uji_lab17.py`. Bagian berikut mendokumentasikan versi sebelumnya.

[Laporan eksperimen 16.0](laboratorium16.md) mencakup tahapan 15.2 hingga 16.0, lima tampilan laboratorium, hasil uji model Teluk Pagi dan cara mereproduksi eksperimen. Angka kampanye pada bagian terdahulu tetap diberi konteks versi masing-masing.

[Verifikasi numerik 15.1](verifikasi151.md) memuat hasil terbaru untuk enam modul dan merupakan bagian dari laporan ini. [Data eksperimen](../bukti/data/numerik) dapat dibuat ulang dengan `python uji_numerik.py`. Gunakan bagian tersebut untuk menilai kode 15.1.

[Adendum versi 15.0](ekspedisi15.md) memuat perubahan kampanye, algoritma dan hasil uji terbaru. Bagian berikut mempertahankan eksperimen versi 13.0 sebagai pembanding untuk mode Pengiriman.

Proyek individu. [Panduan dan demo](../README.md)

## 1. Ringkasan game

### 1.1 Tujuan dan alur permainan

Pemain mengirim 2–4 peti ke kapal per level di 30 pelabuhan. Ada 90 level dan 30 operasi tambahan. Semua peti harus tiba di dek tujuan, di dalam radius, dengan energi di bawah batas dan daya tersisa. Pemain kalah jika kesempatan tersisa lebih sedikit daripada jumlah peti yang belum diterima.

Batas energi obat 0,8 kg di Tanjung Priok adalah 71,2 J. Dalam uji alat, jatuh bebas menghasilkan 102,39 J, parasut 16,40 J dan winch 9,55 J. Memilih alat yang tepat sama pentingnya dengan membidik pusat dek.

### 1.2 Cara menjalankan game

Buka dist/LintasSelat.exe pada paket Windows. Untuk kode sumber, jalankan python -m pip install -r requirements.txt lalu python game.py dari folder Tubes. Tekan T untuk Level 00 atau pilih Main → Easy → Tanjung Priok. V membuka komputer, C memilih alat, T memilih kapal dan Enter memuat lalu menerbangkan drone. Tekan Spasi untuk melepas dan H saat terbang untuk mengatur petunjuk.

### 1.3 Operasi khusus

Latihan membandingkan angin 0 dan +2 m/s tanpa mengubah progres. Di Priok, naik ke 19 m atau perlambat drone sebelum melintasi kapal tunda. U menukar dua pesanan konvoi sebelum lepas landas. W mengatur winch. F mengaktifkan titipan bernilai 35 poin.

Di dermaga tekan V, kemudian G untuk membandingkan biaya Euler dan RK4. Gunakan M untuk metode, H untuk langkah, N di komputer untuk 32 atau 64 sampel. Tekan G lalu Enter untuk menerapkan pilihan.

W membuka Atlas Dunia. Pilih pelabuhan lalu R untuk operasi. Panah atau klik untuk kemudi, Spasi untuk turun dan X untuk batal. Ikuti laju dek. Enam sertifikat membuka tiga tahap Global Rescue di Labuan Bajo, Cape Town dan Sydney.

Pilot memperoleh bonus pada 117 dari 117 skenario Indonesia terpisah dengan mencoba laju 9–14 m/s dan memilih alat sesuai titipan. Hasil ini menunjukkan ada strategi yang berhasil untuk tiap kiriman. Peluang pemain pemula belum diukur.

## 2. Pemetaan implementasi numerik

Enam topik dari enam modul diterapkan dalam satu proyek individu. Biseksi serta Euler dan RK4 menjadi dua topik utama. Empat topik lainnya memperluas analisis dan mekanik permainan.

| Modul | Topik dan metode | Berkas atau fungsi | Dampak pada Game |
| --- | --- | --- | --- |
| 3 | Biseksi | flight_time() | Waktu tiba menentukan posisi dek saat kontak. |
| 7 | Euler dan RK4 | step() | Jarak mendatar menentukan titik jatuh. |
| 8 | Interpolasi linear | Route.ship() | Pusat sasaran mengikuti waktu tiba. |
| 9 | Monte Carlo | probability() | Peluang masuk membantu menilai risiko angin. |
| 10 | Optimasi Newton | optimal_release() | Saran waktu lepas membantu membidik. |
| 5 | Trapesium majemuk | Game.pilot() | Pemakaian daya menentukan kebutuhan servis. |

### Urutan perhitungan

Simulation menghitung durasi jatuh, mengintegrasikan laju mendatar, lalu membandingkan posisi paket dengan posisi kapal pada waktu tiba. Peluang angin dan saran waktu lepas membantu pemain memilih kapan bertindak.

Kampanye menghitung lintasan tiga koordinat, ayunan kabel, energi benturan dan daya. Kontak fisik memakai RK4 dengan langkah 0,005 s. Metode dan langkah tantangan menentukan penanda emas, medali serta bonus. Kontak dinilai terpisah.

### Rancangan pengujian

Setiap pasangan A dan B mengubah satu parameter. Galat mutlak dihitung dari nilai sebelum pembulatan. Akar, solusi analitik, hitungan manual dan residu dipakai sesuai jenis persoalan.

Pilot otomatis menggunakan benih 41. Pengujian ini mengukur ketercapaian misi. Tingkat kesulitan bagi manusia perlu diuji secara terpisah.

### Model, implementasi, dan verifikasi per topik

Potongan kode berikut berasal dari kode versi 13.0. Berkas bukti/data menyimpan hasil uji bawaan. Uji tambahan tersedia di tests/test_nine.py dan uji_kontrak.py.

### 2.1   Ports of the World

A membuka Akademi. Tab mengganti wilayah, Z memperbesar peta, H memilih drone dan L membuka hanggar. Pada armada yang sudah dibeli, Enter di komputer menyimpan setelan untuk rute dan muatan itu.

Di komputer, I mengubah tampilan pilot menjadi teknis. Pilihan metode dan langkah mengubah perkiraan lepas. Kontak fisik tetap memakai RK4 dengan h = 0,005 s. Pada Easy 01, Euler dengan parasut memberi 6,245 s untuk h = 0,20 s dan 6,330 s untuk h = 0,025 s.

F3 memperbesar panel. O menyaring 12 pasangan tinggi dan laju. Setiap rute bebas konflik diuji pada 32 sampel yang sama. Seimbang memberi bobot 45% pada risiko, 25% daya, 20% waktu dan 10% lebar jendela.

Sebelum berangkat, tekan N di dermaga untuk mendahulukan obat atau elektronik. Hembusan muncul pada detik 2–8. G mengisi hingga 80% dalam 0,8 s tanpa perbaikan. B memulihkan rotor dan daya dalam 1,6 s.

## 3   /   Modul 3   ·   Biseksi

Topik 1 dari 6     /     flight_time()     /     Waktu tiba menentukan posisi dek saat kontak.

### 3.1 Masalah, rumus, dan variabel

Cari akar y(t) = H − (g/k)[t − (1 − exp(−kt))/k]. H adalah tinggi lepas, g = 9,81 m/s² dan k = 0,2 s⁻¹. Tanda positif menyatakan peti masih di atas dek. Mulai dari [0, 6] s dan berhenti saat setengah lebar selang ≤ ε.

### 3.2 Implementasi dalam Game

Simulation menggunakan T untuk menghitung jarak paket dan posisi kapal pada r + T. Prediksi boleh berbeda dari kontak yang dihitung lebih teliti.

lintas/model.py   /   baris 125–131

```python
while (b - a) / 2 > tol:
    m = (a + b) / 2
    n += 1
    if gap(m) > 0:
        a = m
    else:
        b = m
```

### 3.3 Contoh hitung manual

Untuk H = 16 m, y(3) = −20,496 m dan y(1,5) = 5,989 m. Berikutnya y(2,25) = −5,491 m dan y(1,875) = 0,724 m. Setelah empat langkah, tengah [1,875 s – 2,25 s] adalah 2,0625 s.

### 3.4 Verifikasi hasil

Akar pembanding Newton adalah 1,921694823 s. Periksa |T − T acuan| ≤ ε untuk setiap konfigurasi.

Kondisi tetap     Teluk Pagi, H = 16 m, V = 10 m/s, w = 0, r = 2,625 s, Euler h = 0,02 s.

| Kasus dan masukan | Acuan (s) | Program (s) | Galat mutlak |
| --- | --- | --- | --- |
| A   ε = 0,25 s | 1,921695 | 2,062500 | 0,140805 |
| B   ε = 0,001 s | 1,921695 | 1,921143 | 0,000552 |

### Bukti pengujian

M3   /   hasil.csv   /   ε = 0,25 s → 0,001 s

A = 2,062500   B = 1,921143   Acuan B = 1,921695   Galat B = 0,000552

Kriteria terpenuhi. Galat absolut ≤ ε. Periksa pula jumlah iterasi dan prediksi masuk pada hasil.csv.

## 3   /   Modul 7   ·   Euler dan RK4

Topik 2 dari 6     /     step()     /     Jarak mendatar menentukan titik jatuh.

### 3.1 Masalah, rumus, dan variabel

Gunakan x′ = v dan v′ = k(w − v). Euler memberi x₁ = x₀ + hv₀ dan v₁ = v₀ + hk(w − v₀). Untuk Y = (x, v), RK4 memakai Y₁ = Y₀ + h(K₁ + 2K₂ + 2K₃ + K₄)/6 dengan kemiringan awal, dua titik tengah dan akhir.

### 3.2 Implementasi dalam Game

Pada Simulation, M mengganti metode dan E mengubah h. Langkah terakhir dipotong agar perbandingan berhenti pada T yang sama.

lintas/model.py   /   baris 150–158

```python
a, b = slope(v, 0)
if method == "Euler":
    return x + dt * a, v + dt * b
if method != "RK4":
    raise ValueError("Metode tidak dikenal")
c, d = slope(v + dt * b / 2, dt / 2)
e, f = slope(v + dt * d / 2, dt / 2)
g, j = slope(v + dt * f, dt)
return x + dt * (a + 2 * c + 2 * e + g) / 6, v + dt * (b + 2 * d + 2 * f + j) / 6
```

### 3.3 Contoh hitung manual

Dari x₀ = 0 dan v₀ = 10 m/s, ambil h = 0,5 s dan w = 0. Euler memberi x₁ = 5 m dan v₁ = 9 m/s. RK4 memberi x₁ = (0,5/6)(10 + 2×9,5 + 2×9,525 + 9,0475) = 4,758125 m.

### 3.4 Verifikasi hasil

Acuan x(T) = 50[1 − exp(−0,2T)] m. Untuk h = 0,5 s, RK4 memberi 15,951200 m dengan galat 0,00001054 m. Kedua baris berikut menguji Euler saja.

Kondisi tetap     Euler, T = 1,921142578 s, V = 10 m/s, w = 0, k = 0,2 s⁻¹, r = 2,625 s.

| Kasus dan masukan | Acuan (m) | Program (m) | Galat mutlak |
| --- | --- | --- | --- |
| A   h = 0,5 s | 15,951210 | 16,620129 | 0,668919 |
| B   h = 0,25 s | 15,951210 | 16,278288 | 0,327077 |

### Bukti pengujian

M7   /   konvergensi.csv   /   h = 0,5 s → 0,25 s

A = 16,620129   B = 16,278288   Acuan B = 15,951210   Galat B = 0,327077

Kriteria terpenuhi. Galat B < A dan < 0,35 m. Galat Euler turun seiring penyempitan langkah. Galat RK4 diuji di waktu akhir yang sama.

## 3   /   Modul 8   ·   Interpolasi linear

Topik 3 dari 6     /     Route.ship()     /     Pusat sasaran mengikuti waktu tiba.

### 3.1 Masalah, rumus, dan variabel

Untuk waktu t di antara dua simpul, hitung α = (t − t₀)/(t₁ − t₀) lalu S(t) = (1 − α)S₀ + αS₁. Posisi kapal S dan paket X diukur dalam meter. Pada dek datar, paket masuk jika |X − S| ≤ 1,5 m.

### 3.2 Implementasi dalam Game

Route.ship memilih segmen yang memuat t. Uji ini menahan posisi peti tetap sehingga perbedaan hasil hanya berasal dari gerak kapal.

lintas/model.py   /   baris 24–27

```python
for i, end in enumerate(TIMES[1:]):
    if t <= end:
        f = (t - TIMES[i]) / (end - TIMES[i])
        return self.positions[i] * (1 - f) + self.positions[i + 1] * f
```

### 3.3 Contoh hitung manual

Karang Barat memiliki S(0) = 45, S(4) = 41 dan S(8) = 35 m. Pada t = 2 s, α = ½ sehingga S = (45 + 41)/2 = 43 m. Pada t = 6 s, S = (41 + 35)/2 = 38 m.

### 3.4 Verifikasi hasil

Bandingkan keluaran dengan titik tengah kedua ruas. Galat posisi terhadap interpolasi manual berbeda dari selisih peti terhadap dek.

Kondisi tetap     Karang Barat, X = 42 m, radius 1,5 m, simpul kapal dan arah gerak tetap.

| Kasus dan masukan | Acuan (m) | Program (m) | Galat mutlak |
| --- | --- | --- | --- |
| A   t = 2 s | 43 | 43 | 0 |
| B   t = 6 s | 38 | 38 | 0 |

### Bukti pengujian

M8   /   interpolasi.csv   /   t = 2 s → 6 s

A = 43   B = 38   Acuan B = 38   Galat B = 0

Kriteria terpenuhi. Galat ≤ 10⁻⁹ m. Untuk kedua waktu, uji juga memeriksa apakah paket tetap berada di dalam radius.

## 3   /   Modul 9   ·   Monte Carlo

Topik 4 dari 6     /     probability()     /     Peluang masuk membantu menilai risiko angin.

### 3.1 Masalah, rumus, dan variabel

Ambil N sampel angin seragam pada [−2, 2] m/s. Estimator p̂ = Σ I(|dᵢ| ≤ 1,5)/N. Indikator I bernilai satu untuk kiriman di dalam radius. Model linear memberi d(w) = d₀ + aw dengan a = x(1) − x(0) untuk dua nilai angin.

### 3.2 Implementasi dalam Game

wind_samples memakai benih 42 agar sampel awal sama. Di Flight Computer, simulasi terpisah juga menguji energi, daya dan permukaan. Nilainya berlaku untuk penerbangan datar sintetis.

lintas/model.py   /   baris 272–273

```python
def probability(offset, samples):
    return sum(abs(offset + dx) <= RADIUS for dx in samples) / len(samples)
```

### 3.3 Contoh hitung manual

Dari 64 sampel, 53 masuk. Jadi p̂ = 53/64 = 0,828125. Jika 199 dari 256 masuk, p̂ = 0,77734375. Selisih kedua taksiran sekitar 5,08 poin persentase.

### 3.4 Verifikasi hasil

Potong interval solusi |d₀ + aw| ≤ 1,5 dengan [−2, 2]. Panjang irisan dibagi 4 memberi peluang 0,782053 untuk model diskret yang sama.

Kondisi tetap     Teluk Pagi, Euler h = 0,02 s, H = 16 m, r = 2,625 s, V = 10 m/s, benih 42.

| Kasus dan masukan | Acuan (proporsi) | Program (proporsi) | Galat mutlak |
| --- | --- | --- | --- |
| A   N = 64 | 0,782053 | 0,828125 | 0,046072 |
| B   N = 256 | 0,782053 | 0,777344 | 0,004710 |

### Bukti pengujian

M9   /   risiko.csv   /   N = 64 → 256

A = 0,828125   B = 0,777344   Acuan B = 0,782053   Galat B = 0,004710

Kriteria terpenuhi. Galat < 0,08. Kedua proporsi cocok dengan perhitungan ulang per sampel menggunakan simulasi langsung.

## 3   /   Modul 10   ·   Optimasi Newton

Topik 5 dari 6     /     optimal_release()     /     Saran waktu lepas membantu membidik.

### 3.1 Masalah, rumus, dan variabel

Minimalkan J(r) = d(r)² dengan d = Vr + x(T) − S(r + T). Pada ruas berkecepatan u, J′ = 2d(V − u) dan J″ = 2(V − u)². Bila V ≠ u, gunakan r baru = r − d/(V − u).

### 3.2 Implementasi dalam Game

Simulation membatasi kandidat ke tiap ruas yang sah dan memilih nilai J terkecil. Tombol A memakai saran waktu lepas. Pada kampanye, komputer memperkirakan turunan dengan beda pusat.

lintas/model.py   /   baris 244–249

slope = flight.config.speed - u
delta = flight.offset(route, lo)
r = lo if abs(slope) < 1e-12 else min(hi, max(lo, lo - delta / slope))
value = flight.offset(route, r) ** 2
if value < loss:
    best, loss = r, value

### 3.3 Contoh hitung manual

Pada H = 16 m, d(2,625) = 1,135135 m, V = 10 dan u = 2 m/s. Maka r baru = 2,625 − 1,135135/8 = 2,483108 s. Sisa selisih mendekati nol.

### 3.4 Verifikasi hasil

Acuan independen pada ruas Teluk Pagi berasal dari r = [32 + 2T − x(T)]/8 untuk model Euler yang sama. Uji residu posisi |d| < 10⁻⁶ m.

Kondisi tetap     Teluk Pagi, V = 10 m/s, w = 0, Euler h = 0,02 s, ε = 0,001 s, r dalam [0, 8] s.

| Kasus dan masukan | Acuan (s) | Program (s) | Galat mutlak |
| --- | --- | --- | --- |
| A   H = 16 m | 2,483108 | 2,483108 | < 10⁻⁶ |
| B   H = 20 m | 2,341630 | 2,341630 | < 10⁻⁶ |

### Bukti pengujian

M10   /   optimasi.csv   /   H = 16 m → 20 m

A = 2,483108   B = 2,341630   Acuan B = 2,341630   Galat B = < 10⁻⁶

Kriteria terpenuhi. Residu < 10⁻⁶ m. Residu di kedua kasus bernilai nol pada presisi keluaran program.

## 3   /   Modul 5   ·   Trapesium majemuk

Topik 6 dari 6     /     Game.pilot()     /     Pemakaian daya menentukan kebutuhan servis.

### 3.1 Masalah, rumus, dan variabel

Untuk terbang datar konstan, laju konsumsi P = 1,48 + 0,010v² + 0,00032|v|³ + 0,5m unit/s. v adalah laju relatif terhadap angin dalam m/s dan m massa peti dalam kg. Hitung E ≈ Σ Δt(Pᵢ + Pᵢ₊₁)/2.

### 3.2 Implementasi dalam Game

Setiap sublangkah Game.pilot memakai dua laju mendatar. Pada penerbangan biasa, tanjakan, kendali, hembusan dan kerusakan juga memengaruhi beban. Uji terkontrol ini menonaktifkan hembusan.

Implementasi 15.1 pada lintas/gameplay.py, Game.pilot

```python
begin = self.elapsed - dt
p0 = power(v, initial_climb, begin)
p1 = power(u, climb, begin + d)
draw = d * (p0 + p1) / 2 * (1 + 0.3 * wear)
if self.mission.index == 8:
    draw *= 1.27
from .ports import thermal_step
```

### 3.3 Contoh hitung manual

Untuk v = 9 m/s dan m = 0,8 kg, P = 1,48 + 0,010 × 81 + 0,00032 × 729 + 0,4 = 2,92328 unit/s. Satu selang tiga detik memberi 3(2,92328 + 2,92328)/2 = 8,76984 unit. Dengan massa 1,2 kg, P naik 0,2 unit/s.

### 3.4 Verifikasi hasil

Pada daya konstan, integral eksak sama dengan 3P. Jalankan 90 pembaruan pada 30 Hz, lalu baca spent. Uji ini memeriksa akumulasi dan pengaruh massa pada gerak datar.

Kondisi tetap     Easy Tanjung Priok, 3 s, v = 9 m/s, Weather() tanpa hembusan, kondisi drone 100%.

| Kasus dan masukan | Acuan (unit) | Program (unit) | Galat mutlak |
| --- | --- | --- | --- |
| A   m = 0,8 kg | 8,76984 | 8,76984 | < 10⁻¹² |
| B   m = 1,2 kg | 9,36984 | 9,36984 | < 10⁻¹² |

### Bukti pengujian

M5   /   trapesium.csv   /   m = 0,8 kg → 1,2 kg

A = 8,76984   B = 9,36984   Acuan B = 9,36984   Galat B = < 10⁻¹²

Kriteria terpenuhi. Galat < 10⁻⁹ unit. Selisih di bawah 10⁻¹² unit konsisten dengan pembulatan bilangan titik mengambang.

## 4. Percobaan parameter dan pembahasan

Kolom terakhir menjelaskan pengaruh hasil hitung pada permainan. Semua parameter selain yang ditampilkan pada kolom kedua dipertahankan.

### 4.1   Parameter tetap   /   M3 · Biseksi

Teluk Pagi, H = 16 m, V = 10 m/s, w = 0, r = 2,625 s, Euler h = 0,02 s.

| Percobaan | Parameter dan nilai | Hasil numerik | Dampak yang terlihat |
| --- | --- | --- | --- |
| A | ε = 0,25 s | 2,062500 s | d = +1,803 m, meleset |
| B | ε = 0,001 s | 1,921143 s | d = +1,135 m, masuk |

### 4.2   Analisis hasil   /   M3

Dua belas pembelahan memberi keputusan bidik yang lebih akurat daripada empat pembelahan. Kontak pada waktu lepas yang sama tetap masuk dengan selisih +1,112 m.

### 4.1   Parameter tetap   /   M7 · Euler dan RK4

Euler, T = 1,921142578 s, V = 10 m/s, w = 0, k = 0,2 s⁻¹, r = 2,625 s.

| Percobaan | Parameter dan nilai | Hasil numerik | Dampak yang terlihat |
| --- | --- | --- | --- |
| A | h = 0,5 s | 16,620129 m | d = +1,778 m, meleset |
| B | h = 0,25 s | 16,278288 m | d = +1,436 m, masuk |

### 4.2   Analisis hasil   /   M7

Pembagian h menjadi dua menurunkan galat sekitar 51%. Pada h yang sama, RK4 memerlukan empat evaluasi per langkah. Dengan h = 0,5 s, prediksinya sudah berada dalam radius 1,5 m.

### 4.2.1   Biaya evaluasi dalam kampanye

Tanjung Priok, Economy, obat dengan parasut, pilot 20 Hz. Pada h = 0,20 s, Euler memakai 15 evaluasi dan galat 0,841872 m. RK4 memakai 60 evaluasi dan galat 0,005573 m. Untuk Euler, h = 0,05 s mencapai galat 0,210493 m dengan 59 evaluasi. Sumber data adalah solver60.csv.

Pada level ini batas latihan Euler 0,26 m dan RK4 0,012 m. Keduanya memakai anggaran 480 evaluasi. Batas latihan berbeda menurut metode. Untuk membandingkan akurasi, gunakan galat mentah pada h yang sama. Medali dan 15 poin diberikan jika langkah terbesar yang lolos dipilih dan peti diterima.

### 4.2.2   Pengaruh frekuensi pembacaan indikator

Indikator menyisakan margin 0,10 m dari batas dek. Pilot melepas pada sinyal pertama. Pada 20 Hz, penerimaan naik dari 114 ke 117 dari 117 kiriman. Pada 20, 30, 60 dan 120 Hz seluruh 468 percobaan berhasil dengan benih 41 dan baterai awal penuh.

## 4. Percobaan parameter dan pembahasan (lanjutan)

Kolom terakhir menjelaskan pengaruh hasil hitung pada permainan. Semua parameter selain yang ditampilkan pada kolom kedua dipertahankan.

### 4.1   Parameter tetap   /   M8 · Interpolasi linear

Karang Barat, X = 42 m, radius 1,5 m, simpul kapal dan arah gerak tetap.

| Percobaan | Parameter dan nilai | Hasil numerik | Dampak yang terlihat |
| --- | --- | --- | --- |
| A | t = 2 s | 43 m | d = −1 m, masuk |
| B | t = 6 s | 38 m | d = +4 m, meleset |

### 4.2   Analisis hasil   /   M8

Kapal bergeser lima meter ke kiri. Peti yang tadinya satu meter di belakang pusat dek sekarang empat meter di depannya. Keduanya tepat menurut model gerak linear per ruas.

### 4.1   Parameter tetap   /   M9 · Monte Carlo

Teluk Pagi, Euler h = 0,02 s, H = 16 m, r = 2,625 s, V = 10 m/s, benih 42.

| Percobaan | Parameter dan nilai | Hasil numerik | Dampak yang terlihat |
| --- | --- | --- | --- |
| A | N = 64 | 0,828125 proporsi | Risiko gagal 17,19% |
| B | N = 256 | 0,777344 proporsi | Risiko gagal 22,27% |

### 4.2   Analisis hasil   /   M9

Pada benih ini B lebih dekat ke acuan. Memperbesar N menekan varians, tetapi satu realisasi dapat menyimpang. Sampel tambahan tidak mengubah fisika peti yang sedang jatuh.

Di lab, RK45 adaptif menguji gerak mendatar 2 s tanpa kanopi. Untuk 30 muatan pertama Easy, galat maksimum terhadap solusi eksak 8,17 × 10⁻⁹ m. Ini menguji integrator pada hambatan linear saja.

Pada operasi, RK45 mengintegrasikan posisi dan laju v dalam piksel per detik. Untuk input u dan angin w, dv/dt = Tu − 1,4v − 0,006(v − 5w)|v − 5w|. Dengan T = 145, u = 1, v = w = 0, percepatan awal 145 piksel/s². Pada Hard, Spasi saja gagal 30/30. Klik prediksi dek dan Spasi menuntaskan 30 operasi dan final. Pada 20, 30, 60 dan 120 Hz, 360/360 percobaan tiga tingkat berhasil (frekuensi120.csv).

### 4.2.3   Konvergensi dan ekstrapolasi Richardson

Untuk gerak horizontal selama 2 s dengan kecepatan awal 10 m/s dan angin 2 m/s, solusi eksak hambatan linear memberi 17,187198 m. Euler pada h = 0,05 s memberi 17,241130 m. Separuh langkah menghasilkan 17,214087 m. Galat turun dari 0,053931 ke 0,026889 m dengan biaya 40 menjadi 80 evaluasi.

R = x(h/2) + [x(h/2) − x(h)] / (2ᵖ − 1). Dengan p = 1 diperoleh 17,187045 m dan galat 0,000153 m. Untuk RK4 gunakan p = 4. Uji ini berlaku pada gerak mulus tanpa peristiwa kontak. Lihat konvergensi90.csv untuk 16 konfigurasi linear dan kuadratik.

Pada 36 kasus nominal, tiga alat di 12 pelabuhan Easy, selisih jarak maksimum RK4 antara langkah 0,005 dan 0,0025 s sebesar 0,00000953 m. Selisih energi maksimum 0,000146 J. Perbandingan ini menguji kestabilan angka terhadap langkah. Akurasi di lapangan belum diukur.

Suhu motor mengikuti trapesium eksplisit. Pada rotor sehat, laju suhu = 0,83P − 0,075(T − Tₐ). Dari T = Tₐ, P = 4 dan Δt = 0,1 s, kenaikan 0,330755 °C. Di atas 62 °C laju dibatasi. Koefisien ini asumsi permainan.

## 4. Percobaan parameter dan pembahasan (lanjutan)

Kolom terakhir menjelaskan pengaruh hasil hitung pada permainan. Semua parameter selain yang ditampilkan pada kolom kedua dipertahankan.

### 4.1   Parameter tetap   /   M10 · Optimasi Newton

Teluk Pagi, V = 10 m/s, w = 0, Euler h = 0,02 s, ε = 0,001 s, r dalam [0, 8] s.

| Percobaan | Parameter dan nilai | Hasil numerik | Dampak yang terlihat |
| --- | --- | --- | --- |
| A | H = 16 m | 2,483108 s | Pada 2,625 s masih masuk |
| B | H = 20 m | 2,341630 s | Pada 2,625 s meleset |

### 4.2   Analisis hasil   /   M10

Kenaikan tinggi memperpanjang waktu jatuh. Saran lepas maju 0,14148 s. Jika waktu lepas tetap 2,625 s, selisih naik dari 1,135 menjadi 2,267 m.

### 4.1   Parameter tetap   /   M5 · Trapesium majemuk

Easy Tanjung Priok, 3 s, v = 9 m/s, Weather() tanpa hembusan, kondisi drone 100%.

| Percobaan | Parameter dan nilai | Hasil numerik | Dampak yang terlihat |
| --- | --- | --- | --- |
| A | m = 0,8 kg | 8,76984 unit | Sisa 91,23016 unit |
| B | m = 1,2 kg | 9,36984 unit | Sisa 90,63016 unit |

### 4.2   Analisis hasil   /   M5

Tambahan 0,4 kg menghabiskan 0,6 unit lagi dalam tiga detik. Dengan hembusan bawaan, daya.csv memberi 8,804 dan 9,404 unit. Perbedaan kecil itu berasal dari angin depan.

Dari 30 kiriman pembuka Easy, 29 memiliki konflik awal. Dalam 26 kasus ada pilihan datar. Empat lainnya perlu manuver atau setelan lain. Bandingkan empat tujuan di strategi130.csv.

Precision, Priok Easy, benih 41. Parasut 12 m, 13 m/s. Pada 32 sampel angin identik, Euler 0,20 s memberi 31/32 tetapi kontak RK4 0,005 s hanya 9/32. Untuk Euler 0,025 s hasilnya 27/32 dan 25/32. Waktu lepas tiap model dipertahankan saat validasi. Lihat validasi110.csv.

### 4.2.4   Ketidakpastian peluang saat badai

Di Tanjung Priok, pilih Storm, parasut, tinggi 16 m, kecepatan 9 m/s dan RK4 dengan h = 0,05 s. Pertahankan waktu lepas nominal. Sampel angin seragam di sekitar nilai dasar dengan rentang ±3,5 m/s. Gunakan benih 41, 73 dan 109 secara terpisah.

Benih 41 memberi 23/128 atau 17,97% dengan interval Wilson 95% sebesar 12,28–25,52%. Pada 1.024 sampel, 219 berhasil atau 21,39% dengan interval 18,98–24,00%. Lebar interval menyusut dari 13,24 menjadi 5,02 poin persentase. Sampel tambahan memperbaiki ketelitian estimasi, tanpa mengubah kemampuan drone.

Dengan z = 1,96 dan a = z²/n, batas interval adalah [p + a/2 ± z√(p(1 − p)/n + a/(4n))]/(1 + a). Simulasi memakai lintasan datar dan angin sintetis. Pemain masih perlu menghindari rintangan. Jalankan python uji_nusantara.py untuk menghasilkan angin90.csv, kontak90.csv dan konvergensi90.csv.

## 4.3 Bukti simulasi   /   Persiapan di dermaga

![Simulasi](../bukti/gambar/prioritas13.png)

Gambar 1. Priok. N mendahulukan obat. G mengisi 80% dan B memulihkan rotor.

![Simulasi](../bukti/gambar/pilot12.png)

Gambar 2. Precision. Prediksi Euler 31/32 turun ke 9/32 saat kontak diperiksa dengan RK4.

Pada 32 sukses dari 32 uji, batas bawah Wilson 95% sekitar 89%. Keberhasilan berikutnya masih belum pasti.

## 4.3 Bukti simulasi   /   Laboratorium dan misi SAR

![Simulasi](../bukti/gambar/lab10.png)

Gambar 3. G membuka grafik biaya. Skala galat 0–1 m. Garis hijau menandai toleransi.

![Simulasi](../bukti/gambar/sar6.png)

Gambar 4. Labuan Bajo. Pindai sekoci dengan Q pada posisi 9–35 m dan kirim kit SAR untuk tambahan 30 poin.

## 4.3 Bukti simulasi   /   Umpan balik dan latihan

![Simulasi](../bukti/gambar/replay5.png)

Gambar 5. Replay membedakan prediksi Euler, RK4 dan kontak. Peti diterima.

![Simulasi](../bukti/gambar/titipan8.png)

Gambar 6. Titipan Presisi. Pemain dapat mengaktifkan syarat tambahan dengan F.

## 4.3 Bukti simulasi   /   Diagnosis kegagalan

![Simulasi](../bukti/gambar/kapal51.png)

Gambar 7. Peti mengenai kapal yang keliru. Tombol T memilih Bima.

![Simulasi](../bukti/gambar/analisis51.png)

Gambar 8. Analisis mencatat jendela bidik ketika waktu habis tanpa pelepasan.

## 4.3 Bukti simulasi   /   Final dan akhir kampanye

![Simulasi](../bukti/gambar/final6.png)

Gambar 9. Konvoi Tanjung Perak berpindah formasi setelah detik ketiga. Pilih kapal dengan T.

![Simulasi](../bukti/gambar/tamat3.png)

Gambar 10. Layar kemenangan setelah pilot menyelesaikan final Indonesia Hard.

## 4.3 Hasil simulasi   /   Dua kondisi akhir

### Tanjung Priok   ·   Kiriman diterima

Easy, benih 41, pilot 30 Hz. Peti pertama dilepas pada 6,327 s dengan parasut. Selisih memanjang −0,135 m dan skor kumulatif 106. Setelah kiriman kedua, skor mencapai 237. Level berakhir ketika kedua peti telah diterima.

### Makassar   ·   Salah kapal

Pada kiriman pertama, pilot beralih dari Bima ke Aruna setelah lepas landas. Paket mencapai dek dengan selisih kecil terhadap Aruna, tetapi pesanan ditujukan kepada Bima. Satu kesempatan terpakai dan jumlah kiriman berhasil tetap nol.

| Kontrak | Level selesai | Peti diterima | Simpangan radial maksimum |
| --- | --- | --- | --- |
| Economy | 90/90 | 289/289 | 0,5962 m |
| Express | 90/90 | 289/289 | 0,5106 m |
| Medical | 90/90 | 289/289 | 0,1514 m |
| Storm | 90/90 | 289/289 | 0,6274 m |
| Precision | 90/90 | 289/289 | 0,6331 m |

Pengujian tabel memakai pilot 20 Hz, laju awal 9 m/s dan benih 41. Pilot memilih kapal pesanan, memakai winch untuk Medical dan alat bawaan untuk kontrak lain. Setiap kontrak mencakup 90 level di enam wilayah.

### Keluaran simulasi dari kontrak_global100.csv

450/450 kombinasi selesai     1.445/1.445 kiriman diterima     142/142 tes lulus

Untuk 117 pasangan Indonesia, waktu lepas Express dan Precision berbeda dari Economy. Pada kiriman pertama Tanjung Priok, Express menggeser titik temu 3 m. Waktu lepas berubah dari 6,336 ke 5,986 s. Hasil pilot otomatis belum mengukur kesulitan bagi manusia.

## 5. Kesimpulan dan berkas pengumpulan

### 5.1 Kesimpulan

Di Teluk Pagi, Euler dengan h = 0,5 s memprediksi peti meleset sedangkan RK4 pada h yang sama memprediksi masuk. Kontak terperinci menghasilkan selisih 1,112 m. Perubahan prediksi memengaruhi keputusan pemain meskipun waktu lepas yang identik menghasilkan kontak yang sama.

Pada 1.445 pengiriman, langkah RK4 terbesar yang memenuhi kedua syarat adalah 0,20 s pada 113 kasus, 0,10 s pada 890 kasus, 0,05 s pada 401 kasus dan 0,025 s pada 41 kasus. Pemain perlu mempertimbangkan galat dan jumlah evaluasi.

Peta memakai Natural Earth 1:50m. Pada 30 rute sintetis, Kalman adaptif 5 Hz menurunkan rerata galat laju GPS dari 0,174 ke 0,093 m/s. Galat radial rata-rata turun dari 1,751 ke 1,448 m (sensor130.csv).

### Eksperimen tambahan   /   Laju kabel

Easy 01, obat 0,8 kg, tinggi 16 m dan laju drone 9 m/s. Pada keadaan lepas yang sama, RK4 dengan h = 0,005 s memberi durasi 4,572 s dan energi 5,162 J pada 3,5 m/s. Pada 5,5 m/s durasi turun menjadi 2,984 s dan energi naik menjadi 13,809 J. Kabel cepat menghemat 1,588 s tetapi memperbesar benturan. Uji ini memakai permukaan nominal, bukan pengukuran lapangan. Lihat winch70.csv.

Pilot menuntaskan 180 dari 180 misi prioritas. Pada 36 pelepasan, posisi kamera saat menekan Spasi tetap sama. Lonjakan winch sebelumnya 60,23 piksel. Pada 2.124 sampel aman, gambar drone beserta peti tidak menimpa rintangan. Uji ini terbatas pada pose yang diperiksa.

### 5.2 Kontribusi anggota

Proyek dikerjakan secara individu.

| Nama | Modul | Kontribusi |
| --- | --- | --- |
| Roufiel Hadi | 3, 7, 8, 9, 10 dan 5 | Pemodelan, implementasi game, animasi, pengujian dan dokumentasi. |

### 5.3 Berkas dan cara mengulang percobaan

Paket game memuat game.py, lintas/, tests/, requirements.txt, README.md, aset dan bukti/. Di Windows jalankan dist/LintasSelat.exe atau gunakan Python 3.13 dan Pygame 2.6.1. Sumber versi ini tersedia di github.com/RoufielHadi/lintas-selat untuk versi 13.0.

Jalankan python uji.py, python uji_visual.py, python uji_prioritas.py, python uji_operasi.py dan python uji_kontrak.py --global. Cocokkan hasil dengan bukti/data/pengujian.txt dan kontrak_global100.csv. Bandingkan solver60.csv dengan trapesium.csv untuk melihat biaya evaluasi dan konsumsi daya.

Rujukan model dan pengujian   /   Morales (2011), doi.org/10.1139/p11-121. Sikorski (1982), doi.org/10.1007/BF01459080. Yang dkk. (2026), doi.org/10.1088/1361-6404/ae8c8d.
