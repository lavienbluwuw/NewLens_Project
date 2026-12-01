# Bukti uji penerimaan NewsLens

Pengujian lokal pada Windows dengan Python 3.11, 29–30 November 2026. Suite proyek menghasilkan **15 passed**. Uji koleksi memakai tombol demo melalui Streamlit AppTest, model MiniLM dari cache berkas lokal, batas 3 kalimat, k otomatis, dan tanpa pengambilan URL. [Revisi kode yang diuji](https://github.com/lavienbluwuw/NewLens_Project/commit/d631c7e1db89265e6aa3ad794c8c3fd1a230f015)

| Kriteria | Masukan dan harapan | Hasil teramati | Penilaian |
|---|---|---|---|
| AC1 · Skala dan waktu | 30 artikel, semua diproses. Target waktu CPU di bawah 60 detik tanpa fetch URL. | 30/30 valid dengan MiniLM. Durasi dinding dari klik hingga hasil lokal 98,09 detik pada sesi awal. Ulangan sesi baru 92,86 detik, lalu 7,53 detik pada pemrosesan berikutnya dalam sesi yang sama. | Skala lulus. Target waktu tercapai setelah model termuat, terlewat pada kedua pemuatan awal. |
| AC2 · Panjang dan urutan | Gunakan 12 kalimat pertama artikel BPS. Ubah maksimum menjadi 1, 2, 3. | Jumlah keluaran 1, 2, 3. Posisi asli [7], [1, 7], [1, 4, 7], sesuai urutan. | Lulus pada contoh uji. |
| AC3 · Kelompok dan label | Proses 30 artikel dengan tiga topik acuan. Periksa jumlah kelompok dan kesesuaian judul. | Empat kelompok, silhouette 0,0879. Dua kelompok murni bertopik ekonomi atau olahraga, satu kelompok olahraga beranggota tunggal dan satu kelompok campuran. | Jumlah kelompok lulus. Label perlu dibaca bersama isi, khususnya pada kelompok campuran. |
| AC4 · Isolasi kegagalan | Proses URL artikel BPS di VOA Indonesia dan URL uji 404 dalam satu batch. | VOA valid dan menghasilkan tiga kalimat. URL lainnya mendapat HTTP 404. Aplikasi menampilkan panel “1 artikel gagal — lihat alasan” dan tidak mencatat exception UI. | Lulus pada URL publik yang diuji. |

## Interpretasi untuk presentasi

Pada petikan 12 kalimat artikel BPS, kalimat 1 menyampaikan pertumbuhan tahunan sebesar 5,03%. Kalimat 4 membandingkannya dengan tahun sebelumnya dan target pemerintah. Kalimat 7 memakai kata “ini” yang merujuk pembahasan triwulan pada kalimat 6. Ringkasan tiga kalimat mempertahankan angka utama, tetapi rujukan pada kalimat 7 menjadi kurang jelas saat kalimat 6 dilewati. Perlihatkan keduanya lewat teks asli. [Artikel BPS di VOA Indonesia](https://www.voaindonesia.com/a/bps-pertumbuhan-ekonomi-indonesia-2024-capai-5-03-persen/7965346.html)

| Label kelompok aktual | Ekonomi | Kesehatan | Olahraga |
|---|---:|---:|---:|
| silat · indonesia · pencak | 0 | 0 | 8 |
| bolivia · pertandingan · es | 0 | 0 | 1 |
| kesehatan · imunisasi · tidak | 3 | 10 | 1 |
| persen · ekonomi · pertumbuhan | 7 | 0 | 0 |

Kelompok keempat mencakup dua berita pertumbuhan ekonomi BPS dan berita tentang IHSG serta rupiah. Labelnya sesuai untuk berita BPS, tetapi kurang spesifik untuk artikel pertanian dan perdagangan yang juga masuk. Kelompok pertama memuat delapan berita olahraga, sementara kata “pencak” dan “silat” hanya mewakili sebagian anggotanya. Skor silhouette yang rendah konsisten dengan pemisahan yang lemah.

## Mengulang uji

1. Jalankan `python -m pytest tests -v`. Pada proses Streamlit baru klik **Coba 30 berita contoh**, catat waktu hingga hasil dan baca nama embedding. Klik **Proses** lagi dalam sesi yang sama untuk mengukur kondisi model termuat.
2. Gunakan **Artikel sendiri → Teks**. Salin judul dan 12 kalimat pertama petikan BPS dari dataset. Jalankan tiga kali dengan slider 1, 2, dan 3. Buka teks asli dan periksa posisi kalimat.
3. Ulangi demo koleksi dalam mode otomatis. Cocokkan judul per kelompok dengan tabel **Evaluasi topik**. Perbandingan model harus memakai metode embedding dan dataset yang sama.
4. Di **Masukkan URL berita**, tempel URL VOA di atas dan `https://example.com/newslens-missing-2026` pada dua baris. Periksa ringkasan artikel valid dan pesan artikel gagal. Situs pihak ketiga dapat berubah.
