# Lintas Selat 3.0 — Rute Nusantara

Tambahan untuk proposal dan laporan eksperimen 2.1. Pertanyaan permainan yang diuji adalah apakah perubahan angin, gerak kapal, jenis muatan dan rintangan masih memberi pemain waktu untuk melepaskan paket ke dek.

## Lokasi dan tantangan

Nama pelabuhan merujuk pada [Pelindo Tanjung Priok](https://pelindo.co.id/index.php/port/pelabuhan-tanjung-priok) dan [daftar cabang Pelindo dalam laporan tahunan 2024](https://pelindo.co.id/download/id-laporan-tahunan-tahun-2024#page=840). Gambar, rute kapal, jarak, cuaca dan rintangan adalah rancangan fiktif untuk permainan. Tanjung Priok dipilih sebagai latihan di air tenang. Skenario badai tidak dimaksudkan sebagai panduan penerbangan.

| Level | Pelabuhan | Kondisi dasar | Jalur pertama Easy | Peti Easy / Medium / Hard |
|---|---|---|---|---|
| 01 | Tanjung Priok | Cerah | Latihan waktu lepas | 2 / 2 / 3 |
| 02 | Benoa | Cerah | Burung | 2 / 2 / 3 |
| 03 | Belawan | Gerimis | Tiang | 2 / 2 / 3 |
| 04 | Makassar | Cerah | Kabel | 3 / 3 / 4 |
| 05 | Labuan Bajo | Gerimis | Burung, kapal mendekat | 3 / 3 / 4 |
| 06 | Balikpapan | Cerah | Tiang, senja | 3 / 3 / 4 |
| 07 | Bitung | Gerimis | Kabel lalu burung | 3 / 3 / 4 |
| 08 | Sorong | Badai | Burung, dek bergelombang | 3 / 3 / 4 |
| 09 | Ambon | Gerimis | Tiang lalu kabel | 3 / 3 / 4 |
| 10 | Jayapura | Badai | Burung lalu tiang | 4 / 4 / 4 |
| 11 | Kupang | Gerimis | Kabel lalu tiang | 4 / 4 / 4 |
| 12 | Tanjung Perak | Badai | Burung lalu kabel | 4 / 4 / 4 |

Urutan dua rintangan dibalik pada kiriman genap. Medium menambah burung di latihan pertama. Hard memasangkan rintangan pada setiap lintasan dan menaikkan satu tingkat cuaca di Belawan, Balikpapan, Ambon dan Kupang. Kecepatan dan arah kapal bervariasi per lokasi. Gerimis dan badai memberi amplitudo gelombang 0,4 dan 0,88 m serta tambahan angin sinusoidal.

![Ambon pada Hard](../bukti/gambar/kota8.png)

## Muatan dan metode

Drone membawa satu peti sekali jalan. Pemain mencocokkan manifest sebelum penguncian peti. Perjalanan pulang dan penggantian baterai diringkas menjadi animasi. Setiap percobaan dimulai dengan daya penuh.

Dengan ukuran peti sama, hambatan linear per massa memakai k = 0,2/m untuk m dalam kg. Obat 0,8 kg memberi k = 0,25 per detik, air 1,2 kg memberi 0,1667 dan suku cadang 1 kg memberi 0,2. Peti air mempertahankan laju lebih lama ketika angin nol. Angka massa dan hambatan merupakan asumsi permainan.

Biseksi menghitung saat ketinggian paket sama dengan tinggi sasaran. RK4 pada h = 0,05 s memperbarui prediksi posisi paket. Interpolasi memberi posisi kapal. Saat selisih mendekati nol, waktu simulasi per detik nyata turun menjadi 0,28 s di Easy, 0,42 s di Medium dan 0,54 s di Hard. Kontak akhir memakai RK4 pada h = 0,005 s dan biseksi dengan toleransi 10⁻⁹ s. Tekan Tab untuk membandingkan prediksi Euler dan RK4. Newton dan Monte Carlo tetap tersedia dalam Simulation.

## Skor dan pengujian

Setiap kiriman dengan |d| ≤ 1,5 m mendapat 100 − round(50|d|/1,5) poin. Kiriman beruntun ke-n menambah 10(n−1) poin. Setelah gagal, kombo kembali ke nol. Satu bintang menandai level selesai, dua untuk paling banyak satu kegagalan dan tiga untuk level tanpa gagal dengan rata-rata minimal 85 poin termasuk bonus.

Jalankan `python uji.py`. Pilot otomatis memakai tinggi dan indikator pada permainan dengan laju tetap 9 m/s. Pada uji pertama ia membidik pusat dek pada 30 pembaruan per detik. Pada uji kedua ia menunggu 0,25 detik sejak zona hijau terlihat pada 20 pembaruan per detik. Kedua skenario menyelesaikan 36 level atau 117 kiriman masing-masing. Pengujian lain memeriksa salah peti, tabrakan, percobaan ulang, jeda, kunci level dan pemulihan progres. Belum ada uji pengguna untuk menilai kenyamanan kontrol.

[Lintasan dan skor](../bukti/data/nusantara.csv) · [Jeda reaksi](../bukti/data/reaksi.csv) · [Rekaman Ambon](../bukti/gambar/nusantara.gif)
