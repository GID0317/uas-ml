# Kontribusi Anggota & Keterbukaan Penggunaan AI

> *Catatan:* Jika tugas ini dikerjakan bersama rekan kelompok (2–3 orang sesuai ketentuan UAS), setiap anggota wajib bekerja melalui *fork* + *Pull Request* yang di-merge ke repositori ini, lalu memperbarui tautan PR di tabel berikut dan meninjau berkas ini bersama-sama.

## Daftar Kontribusi

| Nama | NIM | Kelas | Kontribusi yang Diselesaikan | Tautan PR / Commit |
|---|---|---|---|---|
| Muammar Yaldi Fadhil | 101032300019 | TK-47-03 | Perancangan pipeline & eksekusi Task 1 (Fraud Detection), Task 2 (Retail Forecasting), Task 3 (Customer Segmentation), pembuatan `laporan.pdf`, validasi CSV, dan dokumentasi `code/README.md` | Repositori `main` |

## Keterbukaan Penggunaan Alat AI

| Alat AI | Kegunaan | Cara Verifikasi Hasil |
|---|---|---|
| Antigravity (Gemini) | Perancangan arsitektur pipeline hemat memori (DuckDB/Polars + GBDT), penulisan skrip Python modular, pembuatan visualisasi Matplotlib dan template laporan PDF ReportLab | Seluruh kode dieksekusi langsung pada dataset lengkap (`5 jt` transaksi fraud, `4,99 jt` baris ritel, `500 rb` pelanggan / `10 jt` pesanan / `15 jt` interaksi), diaudit secara kuantitatif (rekonsiliasi `paid_rp` int64 & jumlah baris, uji anti-kebocoran waktu, serta validasi ketat ID & rentang nilai ketiga CSV melalui `code/validate_submissions.py`) |
