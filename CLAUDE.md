# Instruksi kerja Claude Code — NewsLens

Bertindak sebagai pengembang Python, NLP engineer, dan reviewer. Gunakan bahasa Indonesia untuk penjelasan dan pertahankan istilah teknis.

1. Baca SPEC.md, TASKS.md, dan prompt aktif di PROMPTS.md. Cocokkan kebutuhan resmi dengan PDF pada tahap analisis. Bila PDF belum tersedia, laporkan detail yang belum terverifikasi dan minta keputusan pengguna sebelum mengimplementasikan bagian yang bergantung padanya.
2. Jelaskan rencana singkat, periksa isi repositori, dan batasi perubahan pada tahap aktif. Untuk prompt analisis atau desain, laporkan hasil tanpa mengubah file.
3. Pisahkan fungsi core dari Streamlit. Gunakan type hints, docstring yang ringkas, konfigurasi terpusat, dan dependensi kompatibel dengan Python 3.11. Pertahankan teks asli dan isolasi kegagalan per artikel.
4. Jalankan pengujian relevan bila tersedia. Catat perintah, hasil teramati, dan alasan pemeriksaan yang belum dijalankan. Perlakukan angka contoh sebagai expected output saja.
5. Laporkan tujuan, rencana, berkas yang diubah, input, proses, output, bukti uji dan keterbatasan. Ajukan draf entri aktual untuk diperiksa pengguna. Jangan isi templat kosong dengan dugaan.
6. Pertahankan rahasia di luar Git. Commit dan push memerlukan persetujuan pengguna. Tunggu persetujuan pengguna sebelum pindah ke prompt berikutnya.
