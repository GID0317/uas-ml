# Kode Reproduksi — Machine Learning Final Exam (UAS)

Seluruh tiga tugas (Fraud Detection, Peramalan Stok Ritel, dan Segmentasi 500.000 Pelanggan) serta laporan PDF dan validasi ketat ketiga berkas CSV dapat direproduksi dengan **satu perintah**.

## Lingkungan & Versi Paket

- **Python:** 3.12.10
- **Random Seed Global:** `42`
- **Paket utama:**
  - `numpy==2.5.5`, `pandas==3.1.2`, `scipy==1.18.1`, `scikit-learn==1.10.0`
  - `polars==2.2.0`, `pyarrow==27.0.0`, `duckdb==2.0.1`
  - `lightgbm==4.7.0`, `xgboost==3.5.0`
  - `matplotlib`, `reportlab==5.2.0`, `joblib==1.6.0`

## Struktur Folder Data (Di Luar GitHub)

Letakkan ketiga dataset hasil ekstraksi di satu folder induk, misalnya `uas_ml_data/`:

```text
uas_ml_data/
├── fraud/Fraud_Mahasiswa/        # train/, validation/, test/, fitur.csv, sample_submission.csv
├── ritel/                        # train.csv, validation.csv, test.csv, stok.csv, sample_submission.csv
└── segmentasi/Segmentasi_Mahasiswa/  # customers.parquet, products.parquet, transactions/, browsing_history/, ...
```

## Perintah Reproduksi Tunggal

```bash
pip install -r code/requirements.txt
python code/run_all.py --data-root /path/ke/uas_ml_data
```

Perintah tersebut akan menjalankan secara berurutan:
1. `code/task1_fraud.py` → `prediksi_klasifikasi.csv`, `code/outputs/task1_*.png`, `code/outputs/task1_summary.json`, model di `code/models/`
2. `code/task2_ritel.py` → `prediksi_regresi.csv`, `code/outputs/task2_*.png`, `code/outputs/task2_summary.json`, model di `code/models/`
3. `code/task3_segmentasi.py` → `cluster.csv`, `code/outputs/task3_*.png`, `code/outputs/task3_summary.json`, model di `code/models/`
4. `code/generate_report.py` → `laporan.pdf`
5. `code/validate_submissions.py` → audit ketat header, jumlah baris, keunikan ID, rentang nilai, dan tidak ada nilai kosong/NaN/Inf pada ketiga CSV.

## Model Tersimpan

Model terlatih ringan (< 100 MB) disimpan di `code/models/` atau dapat dilatih ulang penuh dengan perintah di atas:
- `task1_lgb_top80.txt`, `task1_xgb_top80.json`
- `task2_lgb_tweedie.txt`, `task2_xgb_tweedie.json`
- `task3_segmentation_pipeline.joblib`
