# Lintas Selat 15.1 · Verifikasi komputasi numerik

Roufiel Hadi · 25TI3101 Komputasi Numerik Praktikum · POLBAN

## 1. Biseksi dan keputusan melepas peti

Modul 3 (CPMK 3) menguji apakah toleransi waktu mengubah keputusan bidik. Pada Simulasi Teluk Pagi, tetapkan tinggi H = 16 m, gravitasi g = 9,81 m/s², hambatan k = 0,2 s⁻¹, kecepatan 10 m/s, angin nol dan pelepasan pada 2,625 s. Gunakan Euler h = 0,02 s untuk semua prediksi horizontal.

Untuk dek datar, f(t) = H + g[(1 − exp(−kt))/k − t]/k. Karena f(3) < 0, pembelahan pertama mempersempit [0, 6] menjadi [0, 3] s. Setelah n pembelahan, galat titik tengah dibatasi 3/2ⁿ s. Newton pada persamaan yang sama memberi acuan 1,921694823 s.

| Toleransi (s) | Iterasi | Galat (s) | Residu (m) | Offset (m) | Prediksi |
| --- | --- | --- | --- | --- | --- |
| 0,25 | 4 | 0,140805 | 2,269456 | +1,80268 | Luar |
| 0,001 | 12 | 0,000552 | 0,008643 | +1,13514 | Masuk |
| 0,00001 | 19 | 0,00000279 | 0,0000437 | +1,13780 | Masuk |

Kelima toleransi memenuhi batas galat waktu. Pada radius 1,5 m, prediksi berubah ketika selang dipersempit. Tambahan tujuh iterasi terakhir tidak mengubah keputusan. Galat aktual tiap iterasi dapat berfluktuasi.

## 2. Euler dan RK4 pada lintasan kampanye

Modul 7 (CPMK 5) menguji posisi pada t = 1 s sebelum tumbukan di Ekspedisi Tanjung Priok. Peti 0,8 kg dilepas dari 16 m tanpa parasut, gelombang atau angin. Dengan v₀ = 9 m/s dan k = 0,25 s⁻¹, solusi x(t) = 36(1 − exp(−0,25t)) m. Langkah pertama Euler h = 0,25 s memberi x₁ = 2,25 m dan v₁ = 8,4375 m/s.

| h (s) | Galat Euler (m) | Galat RK4 (m) |
| --- | --- | --- |
| 0,25 | 0,227685 | 9,390 × 10⁻⁷ |
| 0,125 | 0,111633 | 5,717 × 10⁻⁸ |
| 0,0625 | 0,055282 | 3,527 × 10⁻⁹ |
| 0,03125 | 0,027510 | 2,190 × 10⁻¹⁰ |
| 0,015625 | 0,013722 | 1,364 × 10⁻¹¹ |

Dengan p = log₂(E(h)/E(h/2)), hasil terakhir 1,0034 dan 4,0047 sesuai orde 1 dan 4 dengan toleransi pengujian 0,05. Untuk 16 evaluasi turunan sampai t = 1 s, bandingkan Euler h = 0,0625 dengan RK4 h = 0,25. RK4 menghasilkan galat lebih kecil pada kasus mulus ini.

## 3. Kontak pertama dan angin

Pada uji batas sintetis, x awal = 45,138216435 m. Ketika peti mencapai tinggi atap 3 m, pusatnya masih 5 mm di dalam batas kabin. Versi 15.0 melewatkan atap dan mencatat dek pada 1,952869 s. Versi 15.1 mencari persilangan batas dek, kabin dan kontainer, lalu memeriksa kedua sisi batas secara kronologis sebelum memperhalus waktu kontak.

Ketujuh langkah dari 0,02 hingga 0,0003125 s mendeteksi kabin pada 1,746330 s dengan galat di bawah 0,0001 s. Uji terpisah memeriksa lintasan 5 mm di luar kabin serta benturan samping kontainer. Pencarian batas mengasumsikan koordinat relatif monoton dalam satu langkah. Gerak yang berbalik dua kali di dalam langkah masih memerlukan pengujian khusus.

Pada Simulasi dengan front = 2, swing = 0 dan pelepasan pada 4 s, acuan kini mengikuti angin berubah. Untuk RK4 h = 0,05 s, indikator galat berubah dari 0,423016 m menjadi 5,57 × 10⁻⁹ m. Acuan RK4 h = 0,001 s diperiksa silang dengan h = 0,002 s. Keduanya merupakan aproksimasi pada waktu sama.

## 4. Trapesium dan bukti konvergensi

Dalam Pengiriman, daya awal dan akhir memakai kecepatan, laju vertikal dan angin pada masing-masing ujung sublangkah. Untuk uji Modul 5 selama satu detik, tetapkan laju 9 m/s, massa 0,8 kg, angin −4 + 2 sin(2,4t) m/s dan terbang datar. Acuan titik tengah 200.000 selang memberi 3,714644705 unit baterai.

| Frekuensi | Galat baterai (unit) | Orde |
| --- | --- | --- |
| 120 Hz | 1,917 × 10⁻⁵ | Acuan awal |
| 240 Hz | 4,792 × 10⁻⁶ | 2,0000 |
| 480 Hz | 1,198 × 10⁻⁶ | 2,0000 |
| 960 Hz | 2,995 × 10⁻⁷ | 2,0000 |

Pada 20 Hz, galat turun dari 0,012564 menjadi 0,00001917 unit. Game membatasi sublangkah hingga 1/120 s. Karena itu, orde dihitung mulai 120 Hz. Frekuensi ini menyatakan pembaruan fisika. Grafik membandingkan implementasi game dengan trapesium tanpa pembagian internal.

![Konvergensi numerik](../bukti/data/numerik/konvergensi.png)

## 5. Interpolasi, peluang dan waktu optimal

Modul 8 memeriksa posisi tepat pada seluruh simpul rute Teluk Pagi. Di tengah selang [0, 4] s, posisi interpolasi adalah (32 + 40)/2 = 36 m.

Modul 9 memakai konfigurasi Teluk Pagi bagian 1 dengan toleransi 0,001 s. Gangguan angin seragam pada [−2, 2] m/s. Peluang model diskret 0,782053 berasal dari panjang irisan interval angin yang memenuhi radius dibagi 4. Berikut hasil benih 42.

| Sampel | Peluang | Interval Wilson 95% |
| --- | --- | --- |
| 64 | 0,8281 | 0,7179 – 0,9012 |
| 256 | 0,7773 | 0,7225 – 0,8240 |
| 1.024 | 0,7725 | 0,7458 – 0,7971 |
| 4.096 | 0,7849 | 0,7721 – 0,7972 |

Benih 73 dan 101 menguji variasi sampel. Pada benih 73 dan N = 4.096, batas bawah 0,78228 sedikit melampaui peluang model. Interval 95% tidak menjamin cakupan setiap percobaan. Sampel awal dipakai kembali saat N meningkat. Estimasi ini hanya berlaku untuk gangguan yang dimodelkan.

Pada Modul 10, minimalkan J(r) = d(r)² dengan d(r) = Vr + x(T) − S(r + T). Pada ruas berkecepatan u, J′ = 2d(V − u) dan J″ = 2(V − u)². Jika V = u, nilai konstan sehingga ujung kiri cukup. Jika berbeda, batasi r − d/(V − u) pada ruas yang sah dan bandingkan semua kandidat. Waktu optimal 2,483108092 s memberi residu di bawah 10⁻⁹ m pada model ini.

## 6. Reproduksi dan batas interpretasi

Jalankan python uji_numerik.py dari direktori game untuk menghasilkan tujuh CSV. Matplotlib diperlukan hanya untuk membuat ulang grafik. Jalankan python uji.py untuk regresi. Pada kampanye, tekan Tab sesudah pelepasan untuk membandingkan Δx relatif kapal, Δz lateral, Δt dan ΔE benturan dengan acuan nominal RK4 h = 0,005 s. Medali memakai galat jarak horizontal dan anggaran evaluasi. Skor memakai kontak fisik.

Hasil ini memverifikasi implementasi terhadap persamaan dan kasus batas. Validasi terhadap pengukuran drone nyata masih memerlukan data eksperimen lapangan.

### Berkas pendukung

- [Biseksi](../bukti/data/numerik/biseksi.csv) dan [keputusan bidik](../bukti/data/numerik/sasaran.csv)
- [Galat kedua sumbu dan orde](../bukti/data/numerik/orde.csv)
- [Deteksi permukaan](../bukti/data/numerik/kontak.csv) dan [acuan angin](../bukti/data/numerik/front.csv)
- [Konsumsi baterai](../bukti/data/numerik/energi.csv) dan [interval Wilson](../bukti/data/numerik/peluang.csv)
- [Skrip eksperimen](../uji_numerik.py) dan [uji regresi](../tests/test_numerik.py)
- [Log 154 pengujian yang lulus](../bukti/data/numerik/regresi151.txt)
