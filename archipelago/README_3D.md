# Lintas Selat 3D · Atlas dan misi pesisir

Jalankan **Mainkan.cmd** di Windows atau impor **project.godot** dengan Godot 4.8 dan tekan F5. Peluncur mencari Godot lokal di ../build lalu di PATH. Untuk laptop ringan, jalankan godot --path . --rendering-method gl_compatibility dari direktori ini. Pengujian visual memakai Forward+.

[Atlas 30 pelabuhan](ATLAS.md) · [KML untuk Google Earth](pelabuhan.kml) · [Audit](ARSITEKTUR.md) · [Sumber](ASSET_LICENSES.md) · [Validasi](VALIDASI_PYTHON_GODOT.md)

| Kontrol | Fungsi |
|---|---|
| ← / → | Ganti pelabuhan dan mulai ulang misi |
| ↑ / ↓, A / D, N | Zoom, orbit, arah utara dalam atlas |
| G | Buka titik awal misi di Google Earth, perlu internet |
| Tab | Beralih antara atlas dan penerbangan. Simulasi berhenti selama atlas terbuka |
| WASD, Q / E | Gerak horizontal, turun / naik |
| C, Spasi | Ganti kamera, lepaskan paket |
| P, R, Esc | Jeda, ulang, keluar |

**Latihan Tanjung Priok.** Tekan Tab. Tahan W dan D bersamaan selama sekitar 1,7 detik. Lepaskan D dan terus maju. Saat jarak maju tersisa sekitar 8 meter, tekan Spasi sambil masih bergerak. Bidik lingkaran kuning. Paket mewarisi kecepatan drone. R untuk mencoba lagi.

![Tanjung Priok](preview0.png)
![Labuan Bajo](preview4.png)
![Pengiriman](preview-1.png)

## Geografi dan batas representasi

Setiap kawasan memiliki 193 × 193 sampel. Jarak sampel sekitar 19–38 m bergantung lintang. Arah awal kamera mengikuti perkiraan arah ke air. N menempatkan utara di atas. Pin kuning menunjukkan pusat misi. KML memisahkan pusat acuan dan titik misi yang dipilih otomatis di air. Jarak antarpin dicatat di atlas. Peta adalah pendekatan untuk permainan dan tidak sesuai untuk navigasi nyata.

Garis pantai mengikuti kelas air WorldCover tahun 2021. Bentuk dermaga kecil dan reklamasi baru bisa berbeda dari tampilan Google Earth. Relief menggabungkan sumber dari beberapa tahun. Elevasi darat minimum 2 m, dasar laut digambar pada −4 m. Bangunan diperkirakan secara prosedural dalam kelas 50. Derek, kapal dan dermaga misi memakai model bersama. Nama tengara memberi konteks, belum semuanya dimodelkan.

Data siap pakai di ports.json. Untuk membangun ulang, instal numpy, Pillow dan rasterio lalu jalankan python terrain.py. Skrip membaca sites.txt serta daftar di ../lintas/voyage.py dan memerlukan internet saat cache kosong. Kontrol G adalah satu-satunya fitur permainan yang memerlukan internet.

Versi ini menyediakan satu jenis misi latihan dan penyimpanan tanda selesai per lokasi di user://ekspedisi.cfg. Kampanye lengkap dan laboratorium 17.0 tetap tersedia melalui python game.py dari direktori induk. Proyek ini belum memigrasikan semua fitur dalam brief.
