# Lintas Selat 16.0 · Laboratorium numerik

Buka **L · Laboratorium numerik** di menu utama. Laboratorium memakai rute Teluk Pagi di luar kampanye, sehingga percobaan tidak mengubah checkpoint, daya atau nilai pemain.

## Coba dalam satu menit

1. Pada **Lintasan**, amati titik kuning Euler dan hijau RK4. Garis biru adalah rentang pendaratan yang diizinkan. Tekan **M** untuk melihat misi.
2. Tekan **E** untuk menyimpan percobaan awal. Saat **Langkah h** dipilih, tekan **→** sekali. Euler kini memprediksi peti masuk dek. Tekan **E** lagi dan bandingkan kedua berkas.
3. Tekan **3**, lalu ubah langkah untuk melihat pengaruhnya terhadap galat dan biaya. Tekan **4** untuk menguji stabilitas pada persamaan dengan redaman lebih kuat.
4. Tekan **5**, lalu **N** untuk mencoba waktu lepas hasil optimasi. Kembali ke **1** untuk melihat perubahan posisi sasaran.

![Lintasan Euler dan RK4](../bukti/gambar/lab16_0.png)

| Kendali | Fungsi |
| --- | --- |
| 1–5 atau Tab | Buka halaman langsung atau siklus halaman |
| ↑ ↓ dan ← → | Pilih parameter dan ganti nilainya. Klik panah pada kartu untuk fungsi yang sama |
| Spasi | Jeda atau lanjutkan animasi pada Lintasan dan Biseksi |
| Koma dan titik | Mundur atau maju satu pembelahan |
| M | Ganti petunjuk dengan misi. Status LULUS mengikuti parameter saat ini |
| N | Terapkan waktu optimum pada halaman Risiko |
| E | Simpan semua hasil saat ini dalam satu CSV baru |
| R | Kembalikan parameter semua halaman ke nilai awal |
| Esc | Kembali ke menu dan tutup sesi |

Parameter dipakai bersama antarhalaman. Tinggi dan toleransi biseksi berlaku untuk Lintasan, Biseksi dan Risiko. Halaman Galat dan Adaptif memakai waktu tetap dua detik. Redaman dan toleransi RK45 hanya berlaku pada Adaptif. Awali percobaan independen dengan **R**.

## 15.2 · Galat yang diukur

Untuk uji lintasan, H = 16 m, v₀ = 10 m/s, k = 0,2 s⁻¹, angin w = 0 m/s, rilis r = 2,625 s dan toleransi waktu 0,001 s. Persamaan horizontal x′ = v dan v′ = k(w − v) memberi x(t) = wt + (v₀ − w)(1 − exp(−kt))/k. Galat absolut E = |x numerik − x analitik| dan galat relatif = 100 E / |x analitik| persen. Keduanya diukur pada T numerik yang sama untuk mengisolasi pengaruh integrator.

Pusat kapal S(r + T) bergerak menurut interpolasi rute. Kriteria masuk adalah |v₀r + x(T) − S(r + T)| ≤ 1,5 m. Keputusan ini hanya menguji ketepatan horizontal dalam model sederhana. Kampanye juga memeriksa permukaan, jalur lateral dan energi.

| h (s) | Jarak Euler (m) | E (m) | Posisi relatif (m) | Evaluasi | Hasil |
| --- | --- | --- | --- | --- | --- |
| 0,5 | 16,620129 | 0,668919 | +1,777844 | 4 | Luar |
| 0,25 | 16,278288 | 0,327077 | +1,436002 | 8 | Masuk |
| 0,125 | 16,114591 | 0,163380 | +1,272305 | 16 | Masuk |

## 15.3 · Biseksi dan konvergensi

![Pemutaran pembelahan interval](../bukti/gambar/lab16_1.png)

Dengan dek datar, f(t) adalah tinggi alas peti terhadap dek. Pada tiap langkah, selang emas mengapit akar berikutnya. Skala horizontal berubah mengikuti selang aktif. Titik hijau memakai acuan biseksi dengan toleransi 10⁻¹² s. Acuan ini mengukur konsistensi solver. Untuk pemeriksaan independen dengan Newton lihat [verifikasi 15.1](verifikasi151.md).

Setelah n pembelahan [0, 6], galat waktu titik tengah dibatasi 3/2ⁿ s. Residu f(T) dalam meter berbeda satuan dari batas waktu. Coba ε = 0,001 dan 0,0001 s tanpa mengubah tinggi. Catat n dan residu dari tiap CSV.

![Orde dan biaya evaluasi](../bukti/gambar/lab16_2.png)

Grafik Galat memakai logaritma basis 10 untuk sumbu vertikal. Untuk tiap h selain yang terbesar, p = log₂(E(2h)/E(h)). Enam nilai h membagi dua detik secara tepat. Euler memakai satu evaluasi turunan per langkah dan RK4 memakai empat. Bandingkan Euler h = 0,125 s dengan RK4 h = 0,5 s untuk biaya yang sama, yaitu 16 evaluasi.

## 15.4 · Stabilitas dan adaptasi

![Langkah RK45](../bukti/gambar/lab16_3.png)

Untuk u = v − w berlaku u′ = −ku. Dengan z = −kh, faktor Euler R = 1 + z dan RK4 R = 1 + z + z²/2 + z³/6 + z⁴/24. Gangguan meluruh jika |R| < 1. Pada k = 5 s⁻¹ dan h = 0,5 s, |R| Euler = 1,5. Saat h = 0,25 s nilainya menjadi 0,25. Stabilitas saja tidak menjamin galat kecil.

RK45 Dormand–Prince memulai dengan 0,2 s dan memilih langkah sendiri. Setiap batang menyatakan satu percobaan, termasuk yang ditolak. Tujuh evaluasi dihitung per percobaan. Estimator lokal memakai norma selisih pasangan posisi dan kecepatan dalam skala numerik game. Nilai toleransi ini bukan batas langsung galat global dalam meter. Ubah hanya toleransi RK45 dan bandingkan jumlah percobaan, biaya dan galat posisi pada t = 2 s.

## 15.5 · Risiko dan Newton

![Peluang keberhasilan](../bukti/gambar/lab16_4.png)

Model memakai RK4 serta gangguan angin seragam ±2 m/s. Setiap titik memakai sampel awal dari urutan benih yang sama. Batang menunjukkan interval Wilson 95%. Mengubah benih memberi pengulangan berbeda. Dengan pengaturan awal, 202 dari 256 simulasi masuk. Rentang Wilson sekitar 73,50–83,46%. Angka ini menggambarkan model gangguan yang dipilih.

Newton meminimalkan J(r) = d(r)², dengan d selisih posisi memanjang nominal. Di setiap ruas kecepatan kapal u tetap, r baru = r − d/(v₀ − u). Batasi ke ruas sah dan bandingkan semua kandidat. Jika kecepatan sama, pilih ujung kiri ruas tersebut. Saran awal sekitar 2,48639 s. Peluang sesudah koreksi memakai sampel yang sama. Minimum simpangan nominal tidak menjamin peluang maksimum pada kondisi umum.

## 16.0 · Ekspor, pelaporan dan pengujian

Setiap ekspor disimpan sebagai **LS16_tanggal_waktu_mikrodetik.csv** di **%USERPROFILE%/LintasSelat/Lab** pada Windows. Buka sebagai UTF-8 dengan pemisah koma dan titik desimal. Kolom bagian, indeks, besaran dan nilai membentuk tabel panjang. Filter hasil untuk membandingkan metode, biseksi untuk mengamati selang, konvergensi untuk orde, RK45 untuk langkah yang ditolak dan peluang untuk ketidakpastian. Nilai orde pertama sengaja kosong. Ekspor berisi hasil semua halaman termasuk konfigurasi dan benih.

Untuk laporan, tetapkan hipotesis, ubah satu parameter per percobaan, simpan CSV sebelum dan sesudah, lalu jelaskan dampak keputusan dan biaya komputasi. Sertakan bukti saat metode gagal. Grafik dan misi tidak memberikan nilai otomatis untuk mata kuliah.

Jalankan `python game.py --check-lab` untuk memeriksa navigasi kelima halaman dan Newton. Jalankan `python uji.py` untuk rangkaian regresi termasuk [tes laboratorium](../tests/test_lab.py). Kode perhitungan berada di [experiment.py](../lintas/experiment.py) dan tampilan di [lab.py](../lintas/lab.py).

### Bukti praktikum

- [CSV awal, h = 0,5 s](../bukti/data/lab16_awal.csv)
- [CSV pembanding, h = 0,25 s](../bukti/data/lab16_rapat.csv)
- [Log regresi 162 pengujian](../bukti/data/pengujian160.txt)
