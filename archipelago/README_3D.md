# Lintas Selat 3D · Ekspedisi Maritim

**Paket Windows** — Ekstrak LintasSelat3D.zip ke satu folder. Jalankan Mainkan.cmd atau Mainkan_Laptop_Ringan.cmd. Biarkan LintasSelat3D.exe dan LintasSelat3D.pck berdampingan. Paket mandiri tidak memerlukan editor atau Python. Tombol G opsional memerlukan internet.

**Dari kode sumber** — Impor project.godot dengan Godot 4.8 lalu tekan F5. Mainkan.cmd di direktori sumber mencari Godot di ../build atau PATH.

## Kiriman pertama

Pilih Permainan baru → Mudah → Tanjung Priok → Siapkan drone → Mulai penerbangan. Biarkan alat standar. Tahan W dan D selama 1,7 detik, lalu terus tahan W. Lepas dengan Spasi ketika jarak maju tersisa sekitar 8 m. Pilih Lanjut untuk membawa peti kedua. Lanjutkan pada menu utama memuat checkpoint kiriman. Permainan baru memilih tingkat dan lokasi tanpa menghapus pencapaian. Lokasi pertama di setiap wilayah terbuka sejak awal.

![Penerbangan](bukti/visual/06_penerbangan.png)

## Kontrol

Panah dan Enter memilih menu. Esc kembali. Di atlas, panah kiri dan kanan mengganti pelabuhan, atas dan bawah mengatur zoom, A/D memutar kamera dan N menghadap utara. G membuka Google Earth.

Dalam penerbangan, WASD menggerakkan drone, Q/E menurunkan atau menaikkan ketinggian, C mengganti kamera, Tab membuka peta, H mengatur prediksi, P menjeda dan R mengulang. F1, F2 dan F3 menampilkan kontrol, keadaan numerik dan kinerja. Batas tinggi 5–80 m. Hindari derek di kiri. Lewati tiang dari samping atau atas, kabel dari bawah dan burung dari samping. Untuk SAR di Labuan Bajo dan akhir Ambon dalam ekspedisi, jemput di atas rakit pada ketinggian 5–10 m sebelum menuju kapal.

Pilih alat standar, baterai tambahan, parasut atau winch. Prioritas membatasi waktu hingga 24 detik dan titipan menambah massa 0,3 kg. Aturan ini adaptasi 3D. Latihan bebas membuka semua lokasi tanpa menulis progres.

## Laboratorium

Atur parameter dengan panah. Spasi memutar atau menjeda, koma dan titik mundur atau maju satu langkah. Tekan A untuk merekam ringkasan pembanding dan E untuk menyimpan eksperimen.csv serta eksperimen.md di user://. Mode presentasi memakai Enter untuk berpindah penjelasan. Acuan menggunakan RK4 h = 0,001 s. Grafik dan tabel tersedia pada laboratorium. Lintasan yang sangat berdekatan dapat saling menutupi.

## Reproduksi

Dari folder archipelago, jalankan python campaign.py untuk mengekspor parameter Python dan python validate.py dengan path Godot konsol untuk menguji solver. Jalankan godot --headless --script campaign_test.gd -- 0 dengan indeks 0, 1 atau 2. Untuk render bukti gunakan godot --script journey_test.gd. Pengukuran kinerja memakai godot --script benchmark/run.gd. Build dengan ./build.ps1 -Godot diikuti path Godot konsol 4.8 setelah memasang template Windows. Paket berada di ../dist.

[Atlas](ATLAS.md) · [KML](pelabuhan.kml) · [Paritas](docs/PARITAS_2D_3D.md) · [Kredit](ASSET_LICENSES.md) · [Validasi](VALIDASI_PYTHON_GODOT.md)

## Geografi dan batas representasi

Setiap kawasan memiliki 193 × 193 sampel. Jarak sampel sekitar 19–38 m bergantung lintang. Arah awal kamera mengikuti perkiraan arah ke air. N menempatkan utara di atas. Pin kuning menunjukkan pusat misi. KML memisahkan pusat acuan dan titik misi yang dipilih otomatis di air. Jarak antarpin dicatat di atlas. Peta adalah pendekatan untuk permainan dan tidak sesuai untuk navigasi nyata.

Garis pantai mengikuti kelas air WorldCover tahun 2021. Bentuk dermaga kecil dan reklamasi baru bisa berbeda dari tampilan Google Earth. Relief menggabungkan sumber dari beberapa tahun. Elevasi darat minimum 2 m, dasar laut digambar pada −4 m. Bangunan diperkirakan secara prosedural dalam kelas 50. Derek, kapal dan dermaga misi memakai model bersama. Nama tengara memberi konteks, belum semuanya dimodelkan.

Data siap pakai di ports.json. Untuk membangun ulang, instal numpy, Pillow dan rasterio lalu jalankan python terrain.py. Skrip membaca sites.txt serta daftar di ../lintas/voyage.py dan memerlukan internet saat cache kosong. Kontrol G adalah satu-satunya fitur permainan yang memerlukan internet.
