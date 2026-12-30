# Model pengiriman dan arsitektur

## Versi 17.0

[Laporan metode dan eksperimen](laboratorium17.md) membedakan waktu biseksi dari acuan Newton independen. RK45 laboratorium memakai toleransi komponen. RK45 operasi kampanye tetap memakai pengaturan 16.0. Lihat [perhitungan](../lintas/practicum.py), [validasi](../lintas/experiment.py), [presentasi](../lintas/lecture.py) dan [arsip](../lintas/notebook.py).

## Laboratorium 16.0

[Lima eksperimen interaktif](laboratorium16.md) menggunakan fungsi simulasi dan RK45 yang sama dengan game. Pencatatan selang biseksi dan percobaan RK45 bersifat opsional. Kampanye tetap memakai aturan penyelesaian kontak 15.1.

## Perubahan 15.1

[Verifikasi numerik 15.1](verifikasi151.md) membahas tujuh tabel percobaan. Dalam `delivery.trace`, deteksi fisik memeriksa kedua sisi batas longitudinal dan lateral sebelum biseksi waktu. Dalam `model.Flight.error`, angin front atau swing mengaktifkan pembanding RK4 dengan h = 0,001 s. Dalam `Game.pilot`, kedua ujung trapesium mengevaluasi angin dan laju vertikal sesuai waktu masing-masing.

## Perubahan 15.0

Lihat [uji konvergensi, interpolasi Hermite, ayunan dan energi](ekspedisi15.md#model-dan-pengujian). Eksperimen lama dipertahankan sebagai acuan.

## Navigasi Ports of the World 13.0

Uji dek menghitung keberhasilan bersyarat setelah melewati rintangan. Z menambah galat posisi normal σ=0,16 m, gangguan angin normal σ=0,15 m/s serta selisih waktu tombol seragam ±0,065 s. Sampel memakai benih sama antaralat. Indikator jalur memeriksa rintangan pada 60 Hz. Sisa pulang = daya awal − prediksi konsumsi − 6 unit. Konsumsi adalah perkiraan terbang datar.

O memeriksa 12 kombinasi tinggi (12, 16, 19, 21 m) dan laju (9, 11, 13 m/s). Tiap kandidat datar bebas konflik memakai RK4 0,05 s, validasi kontak 0,005 s dan 32 sampel berpasangan. Kandidat harus aman pada keadaan nominal, menyisakan lebih dari 6 unit daya dan berhasil setidaknya sekali. Aman memaksimalkan batas bawah Wilson L, Hemat meminimalkan konsumsi D, Cepat meminimalkan durasi t. Seimbang meminimalkan 0,45(1−L) + 0,25D/50 + 0,20t/12 + 0,10(1−min(w/0,5, 1)) dengan lebar waktu w dalam sekon. Empat dari 30 rute awal perlu manuver atau perubahan alat.

### Suhu dan kontak

Suhu mengikuti dT/dt = 0,83P(1+0,004(100−r)) − 0,075(T−Tₐ) dengan r kesehatan rotor terendah dalam persen dan P konsumsi per detik. Trapesium eksplisit merata-ratakan laju awal dan laju di prediksi Euler. Pada rotor sehat, P=4 dan T=Tₐ, langkah 0,1 s memberi kenaikan 0,330755 °C. Batas panas 62 °C dan koefisien adalah asumsi desain. Tabrakan diuji di sepanjang segmen gerak relatif per langkah untuk mengurangi kemungkinan melompati rintangan.

Pada pelabuhan 19–30, spline kubik alami menambah simpangan 0, +0,28, 0, −0,28, 0 m setiap empat detik, dikalikan skala per pelabuhan dan arah jalur. Turunan spline mengubah kecepatan dek. Di luar interval 0–16 s simpangan dinolkan. Sensor buatan memakai regresi y = ax + b pada lima titik angin dan filter Kalman skalar dengan Q=0,0004 dan R=0,04 pada 12 bacaan laju kapal. Sesudah inisialisasi, instrumen memperbarui filter 5 Hz dengan Q=0,004 + min(0,08, 0,28 max(0, |inovasi|−0,25)²) dan R=0,04. Laju kapal sasaran berasal dari model ditambah derau sintetis. Pada instrumen, waktu tunggu lokal memakai angin terfilter serta jarak dek saat ini dan laju Kalman yang dianggap tetap. Pada [30 rute](../bukti/data/sensor130.csv), di t = 2 s, rata-rata galat absolut laju turun dari 0,174 ke 0,093 m/s dan galat radial rata-rata dari 1,751 ke 1,448 m dibanding GPS mentah. Percobaan mengisolasi laju dengan penerbangan datar tanpa rintangan. Kontak memakai model gerak.

Lab menyertakan Dormand–Prince 5(4) pada dx/dt = v dan dv/dt = k(w−v). Terima langkah bila norma selisih dua orde ≤ 10⁻⁷. Untuk kecepatan tetap angin w, bandingkan x(2) dengan 2w + (v₀−w)(1−exp(−2k))/k. [Data](../bukti/data/navigasi100.csv) berasal dari python uji_global.py.

## Validasi independen dan operasi

Di komputer, waktu lepas diperoleh dari solver pilihan. Untuk setiap sampel, dua lintasan memakai posisi, angin dan waktu yang sama. Validasi memakai RK4 0,005 s dan kontak fisik. Hitung proporsi penerimaan dek dengan kapal, radius, energi, waktu dan daya sesuai syarat. Keputusan nominal juga memakai kontak ini. Interval Wilson tetap mengukur ketidakpastian sampel pada model game, bukan ketepatan terhadap data penerbangan nyata.

Operasi memakai koordinat piksel dan detik. Pasangan Dormand–Prince 5(4) mengintegrasikan dx/dt = v dan dv/dt = Tu − 1,4v − 0,006r|r| dengan r = v − 5w. T bernilai 145 atau 92 untuk motor lemah, u dibatasi ±1. Toleransi lokal 10⁻⁵. Toleransi posisi 24 piksel di Sulit manual dan 31 piksel pada mode lain. Laju relatif harus di bawah 32 piksel/s untuk kabel. Saat menyentuh dek, batasnya 20 piksel/s, kemiringan 10° dan laju turun 36% tinggi pendekatan per detik. Indikator tegangan adalah rasio empiris, tanpa satuan gaya. Ini mini-game terpisah dari model paket SI.

## Mekanik sejak versi 9.0

Dalam model winch, panjang tali L = 1 + vt. Pilihan v memengaruhi redaman 2v/L, proyeksi posisi, kecepatan dan energi benturan. [Eksperimen](../bukti/data/winch70.csv) membandingkan tiga laju pada keadaan lepas yang sama. Jarak dihitung terhadap posisi awal peti. Permukaan nominal mengikuti pusat dek. Untuk benturan fisik, alas peti harus berada seluruhnya di atas dek. Setengah lebarnya 0,14–0,26 m sesuai jenis muatan. Kabin dan kontainer menggunakan margin yang sama. Ukuran ini asumsi desain.

Haluan mengikuti arah rute dasar, sedangkan kecepatan sesaat dapat berbalik. Gelombang buritan mengikuti kecepatan. Pilot yang menekan M di Survival memerlukan 9 unit untuk pulang manual dibanding 6 otomatis. Tanpa servis tersisa, pilihan manual hanya tersedia jika daya setelah pulang cukup untuk memuat lagi.

Grafik galat memakai skala tetap 0–1 m dan nilai cetak untuk galat di luar skala. Garis hijau menunjukkan toleransi metode. Pilihan medali diuji lagi saat lepas.


Di dermaga tekan **V**, kemudian **G** untuk membuka lab. Tekan **M** untuk memilih Euler atau RK4 dan **H** untuk mengubah langkah. G kembali ke komputer dan Enter menerapkan pilihan. Dengan bantuan lengkap, tekan Tab saat terbang. Penanda emas menunjukkan prediksi yang dipilih. Lintasan bantuan dan perhitungan kontak tetap terpisah. Medali memberi 15 poin untuk kiriman manual yang berhasil dengan langkah terbesar yang memenuhi toleransi dan anggaran evaluasi. Uji ulang bila manuver mengubah kondisi pelepasan.

Di lintas/ops.py batas dasar galat Euler menurut urutan Economy, Express, Medical, Storm dan Precision adalah 0,26 / 0,19 / 0,17 / 0,16 / 0,12 m. Untuk RK4 nilainya 0,012 / 0,006 / 0,004 / 0,003 / 0,002 m. Bagi dengan 1 + 0,5 × (tingkat − 1) + 0,15 × (indeks pelabuhan modulo 3), dengan tingkat mulai dari satu dan pelabuhan dari nol. Anggaran evaluasi berturut-turut 480, 320, 520, 900 dan 720. Evaluasi adalah panggilan fungsi turunan. Satu langkah Euler memakai satu evaluasi, RK4 memakai empat. Acuan jarak berasal dari RK4 0,005 s terhadap tinggi pusat dek. Untuk kontak aktual, permukaan dan kemiringan dek juga dihitung.

Prakiraan daya memakai 32 titik tengah profil hembusan. Penerbangan aktual mengintegrasikan daya dengan aturan trapesium pada laju awal dan akhir sublangkah, dengan angin serta laju vertikal lokal. Pada Precision, pergeseran tambahan x = 0,72 sin(1,7t + φ) m memberi kecepatan 1,224 cos(1,7t + φ) m/s. Konvoi dan SAR juga menambahkan A[1 − cos(0,88(t − 3))] setelah detik ketiga. Lihat [uji](../tests/test_six.py).

Pada penerbangan datar, Newton mencari waktu lepas r dengan d(r) = 0. Turunan d diperkirakan dengan beda pusat ±0,005 s. Biseksi mempersempit batas zona ketika √(d² + Δz²) − R berganti tanda. Simulasi Monte Carlo memakai sampel gangguan angin yang sama untuk setiap alat pada waktu lepas yang disarankan bagi alat itu.

Gunakan lintas/dispatch.py untuk memeriksa kontrak dan replay. Batas zona adalah batas geometris perkiraan, bukan jaminan kelayakan energi. Durasi simulasi bisa berbeda dari waktu nyata ketika bantuan memperlambat permainan.

## Arsip versi 4.0

Kampanye [Rute Nusantara](kampanye.md) memakai lintas/delivery.py untuk integrasi dan kontak, lintas/voyage.py untuk alur, lintas/career.py untuk progres serta lintas/visual.py dan lintas/harbor.py untuk animasi. Bagian selanjutnya menjelaskan laboratorium Simulation dan Adventure Klasik.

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

Untuk jatuh kuadratik dari keadaan diam, y(t) = H − ln(cosh(√(gc)t))/c. Model juga memisahkan fase naik dan turun saat paket dilepas sambil menanjak. Normal dan Hard memakai z(t) = A sin(1,9t + φ) + 1,5 sin θ + 0,8 sin ρ. Pitch θ dan roll ρ mengubah tinggi sasaran. Pitch juga memutar gambar kapal di sekitar sasaran. Hard menambah angin sinusoidal 0,55 kali amplitudo hembusan dengan frekuensi sudut 2,4 rad/s. Baterai adalah mekanik permainan dalam persen. Konsumsi per detik saat drone membawa paket adalah 2 + 0,013V² + 0,6|kecepatan vertikal| + 0,5|input laju|.

## Validasi

Pada 13.104 konfigurasi nominal, 270 saran prediktor meleset ketika diperiksa dengan model kontak. Dari jumlah itu 268 memakai toleransi 0,25 s dan dua memakai Euler dengan h = 0,5 s pada toleransi lebih kecil. [Rincian kegagalan](../bukti/data/prediksi_meleset.csv). Saran kontak presisi mengenai sasaran pada semua kombinasi nominal.

L memilih tiga rute Utara atau tiga rute Selatan. Mode A menggunakan waktu Newton dari integrator pemain dengan batas 7,999 s. D menjaga waktu lepas tetap di Teluk Pagi. Angin acak dapat membuat prediksi nominal menyimpang. Hujan dan kabut hanya efek visual.

Profil V menggunakan laju desain 4,5 m/s dari [Dalkıran dan Kırteke (2024)](https://doi.org/10.30518/jav.1479457). Hambatan vertikal kuadratik memakai cᵧ = g/4,5². Pada uji terpisah dari 47 m, model memerlukan 10,7624 s dibanding pengamatan 11 s. Pesawat bersayap tetap memiliki bentuk dan waktu pembukaan parasut yang berbeda dari asumsi paket. Angka ini hanya pembanding satu percobaan. Lihat [hasil uji](../bukti/data/uav.csv).

## Referensi

- [Morales, 2011](https://doi.org/10.1139/p11-121) membahas proyektil dengan hambatan linear.
- [Sikorski, 1982](https://doi.org/10.1007/BF01459080) mendasari batas galat biseksi.
- [Yang, Qiu dan Jia, 2026](https://doi.org/10.1088/1361-6404/ae8c8d) membandingkan integrator pada hambatan kuadratik. Game mengadaptasi rancangan uji konvergensi.
- [Maritime and Port Authority of Singapore, 2020](https://www.mpa.gov.sg/media-centre/details/approved-cases-of-crew-change-cross-13-000-as-singapore-observes-day-of-the-seafarer) mendokumentasikan pengiriman drone ke kapal Kota Nasrat. Mekanisme pelepasan dan rute permainan adalah penyederhanaan.

### Indikator dan waktu respons

Indikator menyisakan 0,10 m dari tepi sasaran. Setelah melewati pusat dalam zona Hard, waktu simulasi berjalan 0,21 detik per detik nyata agar pemain sempat merespons. Batas penerimaan fisik tetap sama. [Data uji](../bukti/data/indikator80.csv) mencatat waktu lepas dalam simulasi. Frekuensi input pilot berbeda dari langkah integrasi persamaan gerak.

## Memeriksa hasil 9.0

Jalankan `python uji_nusantara.py`. Uji konvergensi memakai kecepatan awal 10 m/s, angin 2 m/s dan durasi 2 s. Pada setiap model hambatan, galat dibandingkan dengan solusi analitik. Ekstrapolasi Richardson menggunakan x(h/2) + [x(h/2) − x(h)]/(2^p − 1) dengan p = 1 untuk Euler dan p = 4 untuk RK4. [Tabel galat](../bukti/data/konvergensi90.csv).

[Percobaan Monte Carlo](../bukti/data/angin90.csv) memvariasikan jumlah sampel di dalam tiap benih. Untuk peluang p dan a = 1,96²/n, batas Wilson adalah (p + a/2 ± 1,96√(p(1−p)/n + a/(4n)))/(1+a). Angin sintetis dan lintasan datar membatasi interpretasinya.

[Kontak fisik](../bukti/data/kontak90.csv) membandingkan RK4 pada 0,005 dan 0,0025 detik. Selisih mengukur sensitivitas terhadap langkah. Estimasi gaya puncak kabel memakai m‖Δv/Δt − g‖ sepanjang lintasan, mengabaikan hambatan pada estimasi gaya. Nilai ini hanya indikator simulasi.
