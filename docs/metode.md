# Model pengiriman dan arsitektur

## Aliran data

- game.py menangani jam, input, transisi serta jendela. lintas/gameplay.py menyimpan keadaan misi dan mengendalikan pelepasan.
- lintas/model.py menghitung prediksi dan kontak terperinci dari kondisi pelepasan yang sama. lintas/view.py menyajikan keduanya. lintas/art.py menggambar lingkungan dan sprite.
- lintas/runtime.py membuat audio PCM saat mulai dan menyimpan rekor lokal per mode. uji.py menjalankan tests/test_game.py dengan driver video dan audio dummy.

## Lima topik utama

1. **Biseksi (Modul 3).** Pada konfigurasi dasar, tinggi paket y(t) = H − (g/k)[t − (1 − exp(−kt))/k], dengan g = 9,81 m/s² dan k = 0,2 per detik. Cari y(T) − z(r+T) = 0 pada [0, 6] s untuk waktu pelepasan r dan tinggi dek z. Berhenti saat setengah lebar selang tidak melebihi toleransi. Kontak menggunakan 10⁻⁹ s.
2. **Euler dan RK4 (Modul 7).** Integrasikan x′ = v dan v′ = k(w − v) dari x = 0, v = V. Potong langkah terakhir pada T. Acuan angin tetap adalah x(t) = wt + (V − w)(1 − exp(−kt))/k. Panel Tab membandingkan galat jarak pada T prediksi. Kontak memakai RK4 dengan h = 0,005 s. Acuan galat saat angin berosilasi adalah RK4 dengan h = 0,001 s.
3. **Interpolasi linear (Modul 8).** Hitung posisi kapal S(r+T) dari dua titik rute yang mengapit waktu tiba. Pada 0, 4, 8 dan 14 s, posisi nominal Teluk Pagi 32, 40, 48, 60 m. Karang Barat 45, 41, 35, 29 m. Pulau Angin 36, 48, 56, 74 m. Adventure menggeser seluruh rute secara acak hingga ±3 m.
4. **Monte Carlo (Modul 9).** Dalam Simulation, peluang masuk adalah proporsi 256 sampel angin yang menghasilkan |d| ≤ 1,5 dengan d = Vr + x(T) − S(r+T). Hembusan seragam di sekitar angin 0, −5 dan +4 m/s dengan amplitudo 2, 4 dan 6 m/s. Seed prakiraan 42. Model linear memakai sensitivitas jarak terhadap angin. Model kuadratik menyimulasikan setiap sampel. Mode G memakai seed 700 ditambah sisa paket setelah pelepasan. Peluang menyatakan risiko jika ada hembusan, termasuk saat G mati.
5. **Newton (Modul 10).** Minimalkan J(r) = d² pada setiap ruas kapal. Jika laju kapal u, pembaruan r baru = r − d/(V − u). Batasi pada ruas yang sah dan rentang 0–8 s. Pilih J terkecil. Simulation menampilkan saran nominal presisi tinggi dan prediksi dengan parameter pilihan. Kondisi ini mengasumsikan angin nominal dan dek rata. Adventure menghitung ulang prediksi dari posisi serta kecepatan saat ini di Easy dan Normal.

## Kontak dan cuaca

Posisi mendatar dunia adalah posisi drone pada saat lepas ditambah jarak paket. Adventure mewariskan kecepatan vertikal drone. Persamaan hambatan dihitung terpisah per sumbu. Untuk kecepatan relatif udara u, percepatan hambatan linear adalah ku dan percepatan kuadratik adalah cu|u|. Nilai k = 0,2 atau 0,85 per detik dengan parasut. Nilai c = 0,02 atau 0,085 per meter dengan parasut. Parasut dianggap efektif sejak pelepasan.

Untuk jatuh kuadratik dari keadaan diam, y(t) = H − ln(cosh(√(gc)t))/c. Model juga memisahkan fase naik dan turun saat paket dilepas sambil menanjak. Normal dan Hard memakai z(t) = A sin(1,9t + φ). Hard menambah angin sinusoidal 0,55 kali amplitudo hembusan dengan frekuensi sudut 2,4 rad/s. Baterai adalah mekanik permainan dalam persen. Konsumsi per detik saat drone membawa paket adalah 2 + 0,013V² + 0,6|kecepatan vertikal| + 0,5|input laju|.

## Validasi

Dari 6.552 konfigurasi dasar, 67 saran kasar akan meleset jika diuji pada gerak presisi tinggi. Semua menggunakan toleransi 0,25 s. Panduan presisi tinggi mengenai sasaran pada seluruh kombinasi nominal yang diuji. Perhitungan ini memeriksa konsistensi model dan tidak menyatakan tingkat keberhasilan pengiriman nyata.

## Referensi

- [Morales, 2011](https://doi.org/10.1139/p11-121) membahas proyektil dengan hambatan linear.
- [Sikorski, 1982](https://doi.org/10.1007/BF01459080) mendasari batas galat biseksi.
- [Yang, Qiu dan Jia, 2026](https://doi.org/10.1088/1361-6404/ae8c8d) membandingkan integrator pada hambatan kuadratik. Game mengadaptasi rancangan uji konvergensi.
- [Maritime and Port Authority of Singapore, 2020](https://www.mpa.gov.sg/media-centre/details/approved-cases-of-crew-change-cross-13-000-as-singapore-observes-day-of-the-seafarer) mendokumentasikan pengiriman drone ke kapal Kota Nasrat. Mekanisme pelepasan dan rute permainan adalah penyederhanaan.
