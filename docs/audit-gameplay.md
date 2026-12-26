# Audit gameplay Lintas Selat 5.0

Di Belawan dan Jayapura pada Hard, pilot menunggu 0,45 s setelah indikator menyala. Seluruh tujuh kiriman berhasil pada benih awal setelah penyesuaian laju waktu saat membidik. Data terdapat di reaksi5.csv. Pengujian ini belum mengukur kenyamanan pemain manusia.

Di Sorong, Easy, kiriman pertama, benih 41, tinggi 16 m dan laju 9 m/s, parasut berhasil pada 5 dari 32 sampel (15,63%). Winch berhasil pada 25 dari 32 (78,13%), tetapi kebutuhan daya naik dari 13,72 ke 23,44 unit. Ketika hanya N dinaikkan ke 64, hasilnya 13/64 dan 53/64. Persentase ini mengukur skenario angin sintetis, tanpa mengukur keterampilan pemain menghindari rintangan.

[Uji ulang](../bukti/data/reaksi5.csv) · [Prakiraan](../bukti/data/komputer5.csv)

## Arsip pembanding 4.1

Temuan dan rekomendasi berikut dicatat sebelum perubahan 5.0. Pengujian versi 5.0 memakai radius aktual serta pemeriksaan energi dan daya untuk pilot dengan jeda.

## Temuan dari permainan

Pada 20 pembaruan per detik, pilot uji menghindari rintangan dengan mengubah tinggi dan mempertahankan laju awal 9 m/s. Setiap kiriman dimulai terpisah dengan baterai penuh dan alat bawaan. Ini mengisolasi waktu pelepasan. Tidak ada peserta manusia dalam pengujian.

| Pemicu lepas | Easy | Medium | Hard |
|---|---|---|---|
| Jeda 0,25 detik | 36/36 | 36/36 | 45/45 |
| Jeda 0,45 detik | 36/36 | 36/36 | 42/45 |
| Otomatis | 36/36 | 36/36 | 45/45 |

Pilot dari tests/test_voyage.py memakai ambang horizontal 1,5 m di semua level. Ia menunggu di dalam zona secara kontinu dan mengulang hitungan bila keluar. Pada tiga kegagalan waktu habis, pilot tidak sempat melepas peti. Pesan tambah laju bisa menyesatkan karena laju yang lebih besar juga dapat memperpendek waktu membidik. Lihat [351 percobaan](../bukti/data/audit_reaksi.csv).

Uji ulang khusus Belawan dan Jayapura menggunakan aim_ready sebagai pemicu, termasuk radius Jayapura 1,2 m dan simpangan melintang. Pada jeda 0,25 detik, hasilnya 19/19. Pada 0,45 detik, hasilnya 14/19. Kegagalan terjadi pada Hard Belawan kiriman 2 dan 3 serta Hard Jayapura kiriman 1, 2 dan 4. Kolom jendela_s mencatat penghitung saat uji berakhir, bukan durasi maksimum zona. Lihat [38 percobaan tambahan](../bukti/data/audit_bidik.csv).

## Perubahan yang sudah diterapkan

Pesan pelepasan dan bunyi bidik manual kini memakai satu pemeriksaan prediksi RK4. Jarak dihitung dari dua sumbu. Pengait dengan daya kurang, muatan berisiko rusak, salah kapal dan jalur terlarang tidak memicu anjuran lepas. Kontak aktual tetap menentukan keberhasilan. Lihat [daftar isyarat suara](../assets/sound/README.md).

## Rekomendasi berurutan

1. **Latihan ulang lima kiriman sulit.** Tampilkan waktu masuk dan keluar zona, waktu tombol ditekan serta jejak percobaan sebelumnya. Temukan batas zona dengan biseksi pada selang yang mengapit perubahan tanda jarak dikurangi radius. Pemain dapat belajar mengurangi laju sebelum membidik. Ukur apakah jumlah gagal karena waktu turun tanpa memperbesar dek.
2. **Pilihan kontrak.** Di dermaga, tawarkan pengiriman cepat atau aman untuk rute yang sama. Bandingkan energi benturan, waktu dan sisa daya tiga alat menggunakan RK4. Pemain memilih risiko sebelum berangkat. Pertahankan kontrak standar untuk akses level berikutnya.
3. **Perkiraan cuaca yang bisa dipakai.** Gunakan Monte Carlo dengan sampel angin yang sama untuk setiap alat. Tampilkan peluang masuk dan batas energi pada kondisi kampanye. Jangan menyalin peluang Simulation karena model dek dan anginnya berbeda. Uji dengan benih angin terpisah.
4. **Konvoi dengan perpindahan jalur.** Saat ini tombol T langsung memindahkan jalur. Beri waktu transisi dan tunjukkan titik temu menggunakan interpolasi. Periksa kembali seluruh level konvoi agar waktu pindah tidak membuat misi buntu.
5. **Tantangan akurasi.** Saat rekap, tampilkan prediksi Euler, RK4 dan titik kontak. Beri medali opsional untuk memilih langkah terbesar yang menjaga galat di bawah 0,1 m pada waktu sama. Pertahankan skor pengiriman berdasarkan kontak aktual.
6. **Konsistensi skor.** Hitung bintang setelah bonus dan penalti muatan di career.finish_leg agar skor final dan ambang tiga bintang sejalan. Gunakan jarak dua sumbu juga untuk bonus presisi, yang kini hanya melihat selisih memanjang.
