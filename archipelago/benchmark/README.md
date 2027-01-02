# Benchmark penerbangan Tanjung Priok

Godot 4.8, Vulkan Forward+, 1280 × 720, Ryzen 5 7535HS, NVIDIA RTX 2050. Jalankan godot --script benchmark/run.gd --resolution 1280x720. Untuk membandingkan dengan 88967f6, salin run.gd ke folder benchmark pada salinan versi tersebut. Skrip mengulang penerbangan 940 langkah dengan 200 langkah pertama serong kanan. Pemanasan 5 detik diikuti pengukuran sekitar 61 detik. VSync dan pembatas FPS dinonaktifkan. Versi pengembangan menggunakan preset sedang. Data diambil saat pengembangan sebelum penyesuaian akhir kamera hasil dan presentasi.

| Metrik | [88967f6](sebelum.json) | [Pengembangan](result.json) |
|---|---:|---:|
| Durasi sampel (s) | 60,999 | 61,000 |
| FPS rata-rata | 363,20 | 401,89 |
| 1% terendah (FPS) | 277,52 | 312,61 |
| Median (ms) | 2,850 | 2,403 |
| P95 (ms) | 3,070 | 2,911 |
| P99 (ms) | 3,245 | 2,970 |
| Panggilan gambar per frame | 183,65 | 437,45 |
| Primitif per frame | 1.494.741 | 853.018 |
| Loop simulasi (ms/frame) | 0,0320 | 0,0313 |
| Memori statis Godot akhir (MB) | 145,04 | 148,85 |

FPS 1% dihitung dari kebalikan waktu rata-rata 1% frame terlambat. Waktu simulasi mengukur loop kendali manual setelah render, termasuk pembaruan objek. Memori statis tidak mencakup seluruh VRAM atau RAM proses. Berkurangnya primitif konsisten dengan penurunan subdivisi laut dan pembatasan jarak bangunan. Detail objek menaikkan jumlah panggilan gambar. Pengukuran tunggal tidak memisahkan kontribusi setiap perubahan dan tidak memprediksi hasil di Intel UHD atau Iris Xe.
