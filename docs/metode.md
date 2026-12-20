# Model pengiriman

Drone terbang mendatar pada laju V dan tinggi H relatif terhadap dek. Paket dilepas pada waktu r, sehingga posisi awalnya Vr dan kecepatan vertikalnya nol. T menyatakan durasi jatuh. Semua besaran memakai satuan SI. Dek bergerak sepanjang satu sumbu, tanpa oleng atau perubahan tinggi.

## Metode

1. **Biseksi (Modul 3).** Tinggi paket y(t) = H − (g/k)[t − (1 − exp(−kt))/k], dengan g = 9,81 dan k = 0,2. Cari y(T) = 0 pada [0, 6] s. Berhenti saat setengah lebar selang tidak melebihi toleransi.
2. **Euler dan RK4 (Modul 7).** Integrasikan x′ = v dan v′ = k(w − v) dari x = 0, v = V. Potong langkah terakhir pada T. Solusi pembanding x(t) = wt + (V − w)(1 − exp(−kt))/k. Galat pada panel Tab membandingkan jarak sejak pelepasan pada waktu T yang sama.
3. **Interpolasi linear (Modul 8).** Hitung posisi kapal S(r+T) dari dua titik rute yang mengapit waktu tiba. Titik waktu 0, 4, 8, 14 s. Posisi Teluk Pagi 32, 40, 48, 60 m. Karang Barat 45, 41, 35, 29 m. Pulau Angin 36, 48, 56, 74 m.
4. **Monte Carlo (Modul 9).** Peluang masuk adalah proporsi 256 sampel angin yang menghasilkan |d| ≤ 1,5 dengan d = Vr + x(T) − S(r+T). Hembusan seragam di sekitar angin nominal 0, −5 dan +4 m/s dengan amplitudo 2, 4 dan 6 m/s. Seed prakiraan 42. Untuk mempercepat perhitungan, manfaatkan hubungan afin x terhadap w. Uji membandingkan hasilnya dengan simulasi langsung. Mode G memakai seed 700 ditambah paket tersisa setelah pelepasan agar percobaan dapat diulang.
5. **Newton untuk optimasi (Modul 10).** Minimalkan J(r) = d² pada setiap ruas kapal. Jika kecepatan kapal u, pembaruan r baru = r − d/(V − u). Batasi pada ruas yang sah dan rentang 0–8 s. Pilih hasil dengan J terkecil. Waktu ini memandu pemain saat angin nominal.

## Hasil

Dengan V = 10 m/s, H = 16 m dan r = 2,625 s di Teluk Pagi, Euler pada langkah 0,5 s meleset. RK4 pada langkah sama masuk. Pada h = 0,02 s dan toleransi 0,001 s, saran Newton adalah 2,4831 s. Untuk pelepasan 2,625 s dengan hembusan, 199 dari 256 simulasi masuk. Angka ini merupakan estimasi model dan tidak menyatakan tingkat keberhasilan pengiriman nyata.

## Rujukan

- [Morales, 2011](https://doi.org/10.1139/p11-121) membahas proyektil dengan hambatan linear.
- [Sikorski, 1982](https://doi.org/10.1007/BF01459080) mendasari batas galat biseksi.
- [Yang, Qiu dan Jia, 2026](https://doi.org/10.1088/1361-6404/ae8c8d) membandingkan integrator pada hambatan kuadratik. Game mengadaptasi desain pengujiannya dengan hambatan linear.
- [Maritime and Port Authority of Singapore, 2020](https://www.mpa.gov.sg/media-centre/details/approved-cases-of-crew-change-cross-13-000-as-singapore-observes-day-of-the-seafarer) mendokumentasikan pengiriman drone ke kapal Kota Nasrat. Mekanisme jatuh bebas dan rute bergerak adalah rancangan permainan.
