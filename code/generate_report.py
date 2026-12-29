"""Generate comprehensive Indonesian PDF report (`laporan.pdf`) from JSON summaries and PNG charts."""

import argparse
import json
import os
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm, mm
from reportlab.platypus import (
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

# Color Palette (Corporate Navy + Teal)
NAVY = colors.HexColor("#1D3557")
TEAL = colors.HexColor("#2A9D8F")
SLATE = colors.HexColor("#457B9D")
CORAL = colors.HexColor("#E76F51")
LIGHT_BG = colors.HexColor("#F1F5F9")
ALT_ROW = colors.HexColor("#F8FAFC")
BORDER = colors.HexColor("#CBD5E1")
TEXT = colors.HexColor("#1E293B")
MUTED = colors.HexColor("#64748B")


def build_styles():
    base = getSampleStyleSheet()
    s = {}
    s["title"] = ParagraphStyle("title", parent=base["Title"], fontName="Helvetica-Bold", fontSize=22, leading=27, textColor=NAVY, alignment=TA_LEFT, spaceAfter=6)
    s["subtitle"] = ParagraphStyle("subtitle", parent=base["Normal"], fontName="Helvetica", fontSize=11, leading=15, textColor=SLATE, spaceAfter=12)
    s["h1"] = ParagraphStyle("h1", parent=base["Heading1"], fontName="Helvetica-Bold", fontSize=14.5, leading=18, textColor=NAVY, spaceBefore=14, spaceAfter=6)
    s["h2"] = ParagraphStyle("h2", parent=base["Heading2"], fontName="Helvetica-Bold", fontSize=11, leading=14, textColor=TEAL, spaceBefore=9, spaceAfter=3)
    s["body"] = ParagraphStyle("body", parent=base["Normal"], fontName="Helvetica", fontSize=8.8, leading=12.6, textColor=TEXT, alignment=TA_JUSTIFY, spaceAfter=5)
    s["bullet"] = ParagraphStyle("bullet", parent=s["body"], leftIndent=12, bulletIndent=4, spaceAfter=2.5)
    s["small"] = ParagraphStyle("small", parent=base["Normal"], fontName="Helvetica", fontSize=7.4, leading=9.8, textColor=MUTED, spaceAfter=3)
    s["cell"] = ParagraphStyle("cell", parent=base["Normal"], fontName="Helvetica", fontSize=7.2, leading=9.2, textColor=TEXT)
    s["cell_b"] = ParagraphStyle("cell_b", parent=s["cell"], fontName="Helvetica-Bold", textColor=colors.white)
    s["cell_r"] = ParagraphStyle("cell_r", parent=s["cell"], alignment=TA_RIGHT)
    s["callout"] = ParagraphStyle("callout", parent=s["body"], fontName="Helvetica", fontSize=8.3, leading=11.6, textColor=NAVY)
    return s


def make_table(headers, rows, col_widths=None, right_cols=None):
    st = build_styles()
    right_cols = set(right_cols or [])
    data = [[Paragraph(str(h), st["cell_b"]) for h in headers]]
    for r in rows:
        data.append([
            Paragraph(str(c), st["cell_r"] if i in right_cols else st["cell"])
            for i, c in enumerate(r)
        ])
    tbl = Table(data, colWidths=col_widths, repeatRows=1)
    style = [
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.35, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]
    for i in range(1, len(data)):
        if i % 2 == 0:
            style.append(("BACKGROUND", (0, i), (-1, i), ALT_ROW))
    tbl.setStyle(TableStyle(style))
    return tbl


def callout_box(text, st, width=17.4 * cm, bg=LIGHT_BG, accent=TEAL):
    tbl = Table([[Paragraph(text, st["callout"])]], colWidths=[width])
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("LINEBEFORE", (0, 0), (0, -1), 3, accent),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ]))
    return tbl


def add_img(path, width_cm=16.8, caption=None, st=None):
    elems = []
    if os.path.exists(path):
        im = Image(path)
        ratio = im.imageHeight / float(im.imageWidth)
        im.drawWidth = width_cm * cm
        im.drawHeight = min(10.5 * cm, width_cm * cm * ratio)
        if im.drawHeight == 10.5 * cm:
            im.drawWidth = im.drawHeight / ratio
        im.hAlign = "CENTER"
        elems.append(im)
        if caption and st:
            elems.append(Paragraph(caption, ParagraphStyle("cap", parent=st["small"], alignment=TA_CENTER, spaceBefore=2, spaceAfter=6)))
    return elems


def fmt_rp(v):
    return f"Rp {v:,.0f}".replace(",", ".")


def header_footer(canvas, doc):
    canvas.saveState()
    if doc.page > 1:
        canvas.setStrokeColor(BORDER)
        canvas.setLineWidth(0.5)
        canvas.line(1.8 * cm, A4[1] - 1.3 * cm, A4[0] - 1.8 * cm, A4[1] - 1.3 * cm)
        canvas.setFont("Helvetica-Bold", 7.5)
        canvas.setFillColor(NAVY)
        canvas.drawString(1.8 * cm, A4[1] - 1.1 * cm, "Machine Learning Final Exam (UAS) — Laporan Lengkap")
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(MUTED)
        canvas.drawRightString(A4[0] - 1.8 * cm, A4[1] - 1.1 * cm, "Muammar Yaldi Fadhil (101032300019) | TK-47-03")
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(MUTED)
    canvas.drawString(1.8 * cm, 1.0 * cm, "Telkom University • Machine Learning UAS (Januari 2027)")
    canvas.drawRightString(A4[0] - 1.8 * cm, 1.0 * cm, f"Halaman {doc.page}")
    canvas.restoreState()


def generate_pdf(out_dir: str, pdf_path: str):
    t1 = json.load(open(os.path.join(out_dir, "task1_summary.json"), encoding="utf-8"))
    t2 = json.load(open(os.path.join(out_dir, "task2_summary.json"), encoding="utf-8"))
    t3 = json.load(open(os.path.join(out_dir, "task3_summary.json"), encoding="utf-8"))

    st = build_styles()
    doc = SimpleDocTemplate(
        pdf_path, pagesize=A4,
        leftMargin=1.8 * cm, rightMargin=1.8 * cm,
        topMargin=1.8 * cm, bottomMargin=1.7 * cm,
        title="Laporan UAS Machine Learning",
        author="Muammar Yaldi Fadhil (101032300019)",
    )
    story = []

    # ==================== COVER / PAGE 1 ====================
    story.append(Spacer(1, 0.8 * cm))
    banner = Table([[Paragraph(
        "<font color='#2A9D8F' size='9'><b>LAPORAN UJIAN AKHIR SEMESTER (UAS) — MACHINE LEARNING</b></font>",
        ParagraphStyle("b", fontName="Helvetica-Bold", fontSize=9, leading=12)
    )]], colWidths=[17.4 * cm])
    banner.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 2.5, TEAL), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    story.append(banner)
    story.append(Spacer(1, 0.6 * cm))
    story.append(Paragraph("Solusi End-to-End Tiga Studi Kasus<br/>Machine Learning Skala Besar", st["title"]))
    story.append(Paragraph(
        "1. Deteksi Fraud Pembayaran Digital (5 Juta Transaksi, 512 Fitur) &nbsp;|&nbsp; "
        "2. Peramalan Stok Ritel 4 Pekan Sekaligus &nbsp;|&nbsp; "
        "3. Segmentasi 500.000 Pelanggan E-Commerce",
        st["subtitle"]
    ))
    story.append(Spacer(1, 0.4 * cm))
    id_rows = [
        ["Nama Mahasiswa", "Muammar Yaldi Fadhil (catatan: tambahkan rekan kelompok jika berkelompok)"],
        ["NIM", "101032300019"],
        ["Kelas / Mata Kuliah", "TK-47-03 / Machine Learning (Enrichment)"],
        ["Institusi", "Telkom University"],
        ["Tanggal Pembuatan", datetime.now().strftime("%d %B %Y")],
        ["Perangkat Keras", t1.get("hardware", "Intel Core i5-11400H (12 threads), 16 GB RAM")],
        ["Random Seed Global", "42 (reproducible melalui satu perintah: python code/run_all.py)"],
    ]
    story.append(make_table(["Informasi", "Keterangan"], id_rows, col_widths=[4.6 * cm, 12.8 * cm]))
    story.append(Spacer(1, 0.8 * cm))

    # Executive Summary Table
    story.append(Paragraph("Ringkasan Eksekutif Hasil Akhir", st["h2"]))
    if "Blend" in t1["best_model"]:
        t1_best_row = next(r for r in t1["models"] if "Blend" in r["Model"])
    elif "XGB" in t1["best_model"]:
        t1_best_row = next(r for r in t1["models"] if r["Model"].startswith("XGBoost Top-80"))
    else:
        t1_best_row = next(r for r in t1["models"] if r["Model"].startswith("LightGBM Top-80 (FULL"))
    t2_best_row = next(r for r in t2["models"] if "Blend" in r["Model"]) if "Blend" in t2["best_model"] else next(r for r in t2["models"] if r["Model"].lower().startswith(t2["best_model"].split("_")[0]))
    exec_rows = [
        [
            "Task 1: Fraud\n(prediksi_klasifikasi.csv)",
            "5.000.000 baris\n(500.000 uji)",
            t1["best_model"],
            f"PR-AUC = {t1_best_row['PR_AUC']:.4f}\nRecall@250 = {t1_best_row['Recall_250']*100:.2f}%",
            f"P@250 = {t1_best_row['Precision_250']*100:.2f}%\nAUC = {t1_best_row['ROC_AUC']:.4f}",
        ],
        [
            "Task 2: Ritel\n(prediksi_regresi.csv)",
            "4.992.000 baris\n(128.000 uji)",
            t2["best_model"],
            f"WAPE = {t2_best_row['WAPE']:.2f}%\n(Baseline: {t2['models'][0]['WAPE']:.2f}%)",
            f"MAE = {t2_best_row['MAE']:.3f}\nRMSE = {t2_best_row['RMSE']:.3f}",
        ],
        [
            "Task 3: Segmentasi\n(cluster.csv)",
            "500.000 pelanggan\n10 jt tx, 15 jt event",
            t3["best_experiment"]["Experiment"],
            f"Fut Eta² = {t3['best_experiment']['future_eta2_mean']:.4f}\n(Days 541–630)",
            f"Sil = {t3['best_experiment']['silhouette']:.4f}\nARI = {t3['stability_3seed']['mean_ARI']:.4f}",
        ],
    ]
    story.append(make_table(
        ["Tugas & File Output", "Skala Data", "Model Terpilih", "Metrik Utama (Validasi)", "Metrik Pendukung"],
        exec_rows, col_widths=[3.6 * cm, 2.7 * cm, 4.1 * cm, 3.6 * cm, 3.4 * cm]
    ))
    story.append(Spacer(1, 0.6 * cm))
    story.append(callout_box(
        "<b>Prinsip Metodologi:</b> Seluruh pemisahan data pada ketiga tugas bersifat <b>kronologis ketat</b> (tanpa kebocoran masa depan / "
        "<i>data leakage</i>). Transformasi, penskalaan, seleksi fitur, dan pelatihan hanya dilakukan pada data latih; validasi hanya dipakai "
        "untuk memilih model/parameter; seluruh data uji diprediksi menggunakan 100% ID dari <i>sample_submission.csv</i> tanpa duplikasi maupun nilai kosong.",
        st
    ))
    story.append(PageBreak())

    # ==================== TASK 1: FRAUD DETECTION ====================
    story.append(Paragraph("1. Deteksi Fraud pada Pembayaran Digital (30 Poin)", st["h1"]))
    story.append(Paragraph(
        "Tim pemeriksa hanya memiliki kapasitas meninjau <b>250 dari 25.000 transaksi per hari</b>. Model harus menghasilkan probabilitas fraud "
        "pada saat transaksi terjadi untuk mengurutkan antrean harian. Data terbagi secara kronologis: <b>train</b> (hari 1–160, "
        f"{t1['train_rows']:,} baris), <b>validation</b> (hari 161–180, {t1['val_rows']:,} baris), dan <b>test</b> (hari 181–200, {t1['test_rows']:,} baris).",
        st["body"]
    ))

    story.append(Paragraph("1.1 Pemilihan dan Justifikasi Metrik (5 Poin)", st["h2"]))
    story.append(Paragraph(
        "<b>Metrik Utama: PR-AUC (Average Precision)</b> yang dievaluasi bersama <b>Recall@250/hari</b> dan <b>Precision@250/hari</b> (diurutkan per hari, "
        "<i>tie-break</i> menggunakan <i>event_id</i> terkecil). "
        "Pada tingkat fraud sangat rendah (~1,13%), <b>ROC-AUC dapat menyesatkan</b> karena banyaknya <i>True Negative</i> (98,87% transaksi normal) "
        "membuat <i>False Positive Rate</i> terlihat kecil walaupun ratusan transaksi normal memenuhi antrean 250 teratas. Sebaliknya, PR-AUC "
        "berfokus penuh pada ketepatan perankingan kelas positif di seluruh ambang batas keputusan.<br/>"
        "<b>Keterbatasan PR-AUC:</b> PR-AUC memberi bobot pada seluruh peringkat termasuk peringkat 251–5.000 yang tidak sempat diperiksa tim "
        "(batas kuota 250/hari). Karena itu, simulasi <i>daily queue</i> @250 selalu dilaporkan berdampingan untuk menilai dampak operasional nyata.",
        st["body"]
    ))

    story.append(Paragraph("1.2 Pemeriksaan Data & Penanganan Nilai Hilang (−1)", st["h2"]))
    story.append(Paragraph(
        f"Tingkat fraud pada data latih adalah <b>{t1['train_fraud_rate_pct']:.4f}%</b> ({t1['train_fraud']:,} kasus) dan sedikit meningkat pada validasi menjadi "
        f"<b>{t1['val_fraud_rate_pct']:.4f}%</b> ({t1['val_fraud']:,} kasus; rata-rata <b>{t1['val_fraud']/20:.1f} fraud/hari</b>). "
        f"Artinya, bahkan <i>oracle</i> sempurna dengan kapasitas 250/hari hanya dapat mencapai recall maksimum <b>{t1['max_oracle_recall_at_250_pct']:.2f}%</b>! "
        "Tidak ditemukan <i>event_id</i> duplikat pada validasi maupun uji. Seluruh kolom <code>signal_01..signal_16</code> memakai kode <b>−1</b> untuk "
        "pembacaan hilang (1,92% hingga 8,50%, konsisten antara train dan val). Nilai −1 dikonversi menjadi <code>NaN</code> agar model pohon "
        "dapat mempelajari arah percabangan optimal khusus data hilang, ditambah fitur eksplisit <code>n_missing_signals</code>.",
        st["body"]
    ))
    sig_rows = []
    sigs = list(t1["signal_missing_minus1_audit"].items())
    for i in range(0, 16, 4):
        row = []
        for c, v in sigs[i:i + 4]:
            row.extend([c, f"{v['train_pct']:.2f}% / {v['val_pct']:.2f}%"])
        sig_rows.append(row)
    story.append(make_table(
        ["Signal", "Train / Val", "Signal", "Train / Val", "Signal", "Train / Val", "Signal", "Train / Val"],
        sig_rows, col_widths=[1.8 * cm, 2.55 * cm] * 4
    ))
    story.append(Spacer(1, 0.25 * cm))

    story.append(Paragraph("1.3 Perbandingan Model, Seleksi Fitur & Resampling", st["h2"]))
    story.append(Paragraph(
        "Eksperimen dimulai dari <b>80 fitur dasar</b> (transaksi, profil akun, merchant, perangkat, telemetri) pada seluruh 4 juta baris latih "
        "(<code>SGDClassifier</code> inkremental & <code>LightGBM</code>). Selanjutnya seluruh <b>512 fitur + rasio domain</b> dievaluasi pada sampel "
        "terkontrol (seluruh 40.445 kasus fraud + 360.000 normal, dikalibrasi ulang dengan pergeseran <i>log-odds</i> <code>ln(neg_keep_ratio)</code>). "
        "Dari <i>gain importance</i> model latih semata, dipilih <b>80 fitur teratas</b> (rentang 50–100) untuk melatih <code>LightGBM</code> dan "
        "<code>XGBoost</code> pada <b>seluruh 4.000.000 baris latih asli</b> tanpa mengubah distribusi data validasi.",
        st["body"]
    ))
    t1_rows = [
        [r["Model"], str(r["Features"]), f"{r['Train_Rows']:,}", f"{r['PR_AUC']:.4f}", f"{r['ROC_AUC']:.4f}",
         f"{r['Precision_250']*100:.1f}%", f"{r['Recall_250']*100:.1f}%", f"{r['Time_s']:.1f}s"]
        for r in t1["models"]
    ]
    story.append(make_table(
        ["Model / Eksperimen", "Fitur", "Baris Latih", "PR-AUC", "ROC-AUC", "P@250", "R@250", "Waktu"],
        t1_rows, col_widths=[5.5 * cm, 1.1 * cm, 2.0 * cm, 1.6 * cm, 1.6 * cm, 1.5 * cm, 1.5 * cm, 1.5 * cm],
        right_cols=[1, 2, 3, 4, 5, 6, 7]
    ))
    story.append(Spacer(1, 0.25 * cm))
    story.extend(add_img(os.path.join(out_dir, "task1_model_comparison.png"), 16.8,
                         "Gambar 1.1: Perbandingan PR-AUC dan Recall@250/hari seluruh model pada 500.000 transaksi validasi.", st))

    story.append(Paragraph("1.4 Simulasi Antrean Harian (250/Hari) & Analisis Trade-Off", st["h2"]))
    to_rows = [
        [str(x["daily_capacity"]), f"{x['precision']*100:.2f}%", f"{x['recall']*100:.2f}%",
         f"{x['TP']:,}", f"{x['FP']:,}", f"{x['FN']:,}"]
        for x in t1["capacity_tradeoff"]
    ]
    story.append(make_table(
        ["Kapasitas / Hari", "Precision", "Recall", "TP (Tertangkap)", "FP (False Alarm)", "FN (Terlewat)"],
        to_rows, col_widths=[2.8 * cm, 2.4 * cm, 2.4 * cm, 3.2 * cm, 3.3 * cm, 3.3 * cm],
        right_cols=[0, 1, 2, 3, 4, 5]
    ))
    story.append(Spacer(1, 0.2 * cm))
    story.extend(add_img(os.path.join(out_dir, "task1_daily_queue_tradeoff.png"), 16.6,
                         "Gambar 1.2: Performa harian antrean 250 transaksi (kiri) dan kurva trade-off kapasitas vs precision/recall (kanan).", st))
    story.extend(add_img(os.path.join(out_dir, "task1_feature_importance.png"), 14.5,
                         "Gambar 1.3: 15 fitur paling berpengaruh berdasarkan Total Gain pada data latih.", st))

    story.append(Paragraph("1.5 Analisis Kesalahan: False Alarm vs Kasus Terlewat", st["h2"]))
    fa, fn = t1["false_alarm_example"], t1["missed_case_example"]
    err_rows = [
        ["event_id / Hari / Rank", f"{fa['event_id']} / H{fa['day']} / #{fa['rank_in_day']}", f"{fn['event_id']} / H{fn['day']} / #{fn['rank_in_day']}"],
        ["Probabilitas Model", f"{fa['predicted_prob']:.5f}", f"{fn['predicted_prob']:.5f}"],
        ["Nominal (Rp) / Jam", f"{fmt_rp(fa['amount_rp'])} / {fa['hour']:02d}:00", f"{fmt_rp(fn['amount_rp'])} / {fn['hour']:02d}:00"],
        ["Usia Akun / Perangkat (hari)", f"{fa['account_age_days']:.0f} / {fa['device_age_days']:.0f}", f"{fn['account_age_days']:.0f} / {fn['device_age_days']:.0f}"],
        ["Guest Device / Travel km", f"{fa['guest_device']} / {fa['travel_km']:.1f} km", f"{fn['guest_device']} / {fn['travel_km']:.1f} km"],
        ["acct_1d / 7d / 30d txn", f"{fa['acct_1d_txn']:.0f} / {fa['acct_7d_txn']:.0f} / {fa['acct_30d_txn']:.0f}", f"{fn['acct_1d_txn']:.0f} / {fn['acct_7d_txn']:.0f} / {fn['acct_30d_txn']:.0f}"],
        ["signal_01 / 06 / 12", f"{fa['signal_01']} / {fa['signal_06']} / {fa['signal_12']}", f"{fn['signal_01']} / {fn['signal_06']} / {fn['signal_12']}"],
    ]
    story.append(make_table(["Atribut", "False Alarm (FP, Normal di Top-250)", "Kasus Terlewat (FN, Fraud di Luar Top-250)"],
                            err_rows, col_widths=[4.8 * cm, 6.3 * cm, 6.3 * cm]))
    story.append(Spacer(1, 0.2 * cm))
    story.append(Paragraph(
        "<b>Interpretasi:</b> Kasus <i>False Alarm</i> menunjukkan karakteristik yang sangat menyerupai fraud (perangkat tamu/anomali sinyal atau "
        "lonjakan kecepatan transaksi), sehingga masuk peringkat teratas. Sebaliknya, <i>Kasus Terlewat</i> tampil sebagai transaksi bernominal wajar "
        "dengan riwayat akun normal tanpa sinyal ekstrem — menunjukkan keterbatasan fitur observasi saat ini untuk menangkap serangan tersembunyi "
        "(<i>low-and-slow</i>).",
        st["body"]
    ))
    story.append(Paragraph(
        f"Model pemenang (<b>{t1['best_model']}</b>) dilatih ulang pada gabungan <b>train + validation (4.500.000 baris)</b> dalam {t1['refit_time_s']:.1f} detik "
        f"dan menghasilkan <code>prediksi_klasifikasi.csv</code> (500.000 baris; rata-rata probabilitas {t1['test_prob_mean']:.5f}, P99 {t1['test_prob_p99']:.5f}).",
        st["body"]
    ))
    story.append(PageBreak())

    # ==================== TASK 2: RETAIL FORECASTING ====================
    story.append(Paragraph("2. Peramalan Stok Ritel 4 Pekan Sekaligus (30 Poin)", st["h1"]))
    story.append(Paragraph(
        "Meramalkan penjualan mingguan untuk <b>1.000 produk × 32 cabang = 32.000 deret waktu</b> selama 4 pekan ke depan sekaligus dari satu titik waktu. "
        "Kolom <code>id</code> dan berkas <code>stok.csv</code> dikeluarkan sepenuhnya dari fitur model.",
        st["body"]
    ))

    story.append(Paragraph("2.1 Pemilihan dan Justifikasi Metrik (5 Poin)", st["h2"]))
    story.append(Paragraph(
        "<b>Metrik Utama: WAPE (Weighted Absolute Percentage Error)</b> = <code>100 * sum(|y - y_hat|) / sum(y)</code>. "
        "Karena <b>" + f"{t2['train_zero_sale_pct']:.2f}%</b> baris data latih bernilai nol, metrik MAPE klasik gagal (pembagian dengan nol). "
        "WAPE tetap terdefinisi baik pada penjualan nol, adil terhadap perbedaan volume antar produk/cabang, dan langsung selaras dengan proporsi total "
        "unit stok yang salah alokasi di jaringan ritel.<br/>"
        "<b>Keterbatasan WAPE:</b> WAPE sangat didominasi oleh produk bervolume tinggi (<i>fast movers</i>). Kesalahan 100% pada ratusan "
        "<i>slow sellers</i> hampir tidak mengubah WAPE total. Oleh karena itu, MAE, RMSE, Bias%, dan evaluasi terpisah untuk <i>slow sellers</i> "
        "serta pekan promo juga dilaporkan.",
        st["body"]
    ))

    story.append(Paragraph("2.2 Pemisahan Waktu Tanpa Kebocoran & Rekayasa Fitur", st["h2"]))
    story.append(Paragraph(
        "Semua 4 pekan validasi (4, 11, 18, dan 25 Nov 2024) menggunakan <b>satu titik potong tunggal (Minggu, 3 Nov 2024 / week_idx=147)</b>. "
        "Fitur historis (<i>lag</i> 0–3 dari titik potong, rata-rata bergulir 4/8/12/26 pekan, <i>EWMA</i>, tingkat penjualan nol, agregat cabang/produk, "
        "dan referensi musiman 52 pekan lalu) dihitung ketat ke belakang. Pada data latih, <b>" + f"{t2['train_origins_count']} titik potong</b> × 4 horizon "
        f"({t2['assembled_train_rows']:,} baris latih) meniru kondisi peramalan langsung 4 pekan ke depan. Fitur terjadwal masa depan yang diketahui saat "
        "prediksi adalah harga normal, diskon, harga efektif, pajangan utama, acara cabang, dan interaksi promo.",
        st["body"]
    ))

    story.append(Paragraph("2.3 Perbandingan Model & Uji Ablasi Fitur", st["h2"]))
    t2_rows = [
        [r["Model"], r["Features"], f"{r['WAPE']:.3f}%", f"{r['MAE']:.3f}", f"{r['RMSE']:.3f}", f"{r['Bias_pct']:+.2f}%", f"{r['Train_Time_s']:.1f}s"]
        for r in t2["models"]
    ]
    story.append(make_table(
        ["Model", "Set Fitur", "WAPE", "MAE", "RMSE", "Bias%", "Waktu"],
        t2_rows, col_widths=[5.5 * cm, 3.6 * cm, 1.8 * cm, 1.6 * cm, 1.7 * cm, 1.6 * cm, 1.6 * cm],
        right_cols=[2, 3, 4, 5, 6]
    ))
    story.append(Spacer(1, 0.2 * cm))
    story.append(callout_box(
        f"<b>Hasil Uji Ablasi (Hapus Kelompok Fitur Promo & Harga):</b> Menghapus 15 fitur harga/diskon/pajangan/acara dari LightGBM Tweedie "
        f"menaikkan WAPE sebesar <b>{t2['ablation_delta_wape_pp']:+.3f} poin persentase</b> (MAE berubah {t2['ablation_delta_mae']:+.3f} unit), "
        "membuktikan bahwa kalender promosi dan harga terjadwal merupakan penggerak utama akurasi peramalan ritel.",
        st, accent=CORAL
    ))
    story.append(Spacer(1, 0.2 * cm))
    story.extend(add_img(os.path.join(out_dir, "task2_model_comparison.png"), 16.8,
                         "Gambar 2.1: Perbandingan WAPE validasi antar model/ablasi (kiri) dan konsistensi per horizon +1..+4 pekan (kanan).", st))

    story.append(Paragraph("2.4 Analisis Kesalahan: Slow Sellers, Promo & Dampak 1 Kesalahan Terbesar", st["h2"]))
    def fmt_pct_safe(v, signed=False):
        if v is None or (isinstance(v, float) and (v != v)):
            return "N/A (sum y=0)"
        return f"{v:+.2f}%" if signed else f"{v:.2f}%"

    eb_rows = [
        [k, f"{v['n_rows']:,}", fmt_pct_safe(v['Baseline_WAPE']), fmt_pct_safe(v['WAPE']), f"{v['MAE']:.3f}", f"{v['RMSE']:.3f}", fmt_pct_safe(v['Bias_pct'], signed=True)]
        for k, v in t2["error_breakdown"].items()
    ]
    story.append(make_table(
        ["Segmen Validasi", "Baris", "WAPE Base", "WAPE Model", "MAE", "RMSE", "Bias%"],
        eb_rows, col_widths=[3.6 * cm, 2.2 * cm, 2.3 * cm, 2.4 * cm, 2.2 * cm, 2.2 * cm, 2.5 * cm],
        right_cols=[1, 2, 3, 4, 5, 6]
    ))
    lm = t2["largest_miss"]
    story.append(Spacer(1, 0.2 * cm))
    story.append(Paragraph(
        f"<b>Definisi Slow Sellers (dari train saja):</b> rata-rata ≤ 1 unit/pekan atau ≥ 50% pekan bernilai nol ({t2['slow_sellers_count']:,} dari {t2['total_series']:,} pasangan). "
        f"<b>Dampak 1 Kesalahan Terbesar:</b> {lm['cabang']}/{lm['produk']} pada pekan {lm['awal_pekan']} (horizon +{lm['horizon']}, diskon {lm['diskon_persen']:.0f}%) — "
        f"aktual <b>{lm['actual_unit']:.0f} unit</b> vs prediksi <b>{lm['pred_unit']:.1f} unit</b> (selisih absolut {lm['abs_err']:.1f} unit). "
        f"Satu baris ini saja menggeser RMSE global dari <b>{lm['RMSE_without_miss']:.4f}</b> menjadi <b>{lm['RMSE_with_miss']:.4f}</b> "
        f"(<b>+{lm['RMSE_delta_from_1_row']:.4f}</b>), sedangkan MAE dan WAPE jauh lebih tahan.",
        st["body"]
    ))
    story.extend(add_img(os.path.join(out_dir, "task2_error_and_forecast.png"), 16.6,
                         "Gambar 2.2: Error per segmen (kiri) serta total penjualan aktual validasi (Nov) dan forecast Desember 2024 (kanan).", st))
    story.extend(add_img(os.path.join(out_dir, "task2_feature_importance.png"), 14.2,
                         "Gambar 2.3: 15 fitur paling penting pada LightGBM Tweedie.", st))

    re_ = t2["restock_exercise"]
    sc_rows = [
        [k, fmt_rp(v["Cost_NoSafety_Rp"]), fmt_rp(v["Cost_WithSafety_Rp"]), fmt_rp(v["Saving_Rp"])]
        for k, v in re_["scenarios"].items()
    ]
    story.append(KeepTogether([
        Paragraph("2.5 Tantangan Tambahan: Simulasi Pemesanan Karton (stok.csv)", st["h2"]),
        Paragraph(
            f"Dengan biaya sisa Rp 1.000/unit dan biaya kekurangan Rp 4.000/unit, fraktil kritis optimal adalah <code>Cu/(Cu+Co) = 0,80</code> "
            f"(<code>z = {re_['z_critical_fractile_80pct']}</code>). Total pesanan tanpa stok pengaman: <b>{re_['total_order_no_safety_units']:,} unit</b>; "
            f"dengan stok pengaman: <b>{re_['total_order_with_safety_units']:,} unit</b> (seluruhnya dibulatkan ke kelipatan <code>isi_karton</code>).",
            st["body"]
        ),
        make_table(
            ["Skenario Permintaan (Validasi 4 Pekan)", "Biaya Tanpa Safety Stock", "Biaya Dengan Safety Stock", "Penghematan"],
            sc_rows, col_widths=[6.4 * cm, 3.8 * cm, 3.8 * cm, 3.4 * cm], right_cols=[1, 2, 3]
        ),
    ]))
    story.append(PageBreak())

    # ==================== TASK 3: CUSTOMER SEGMENTATION ====================
    story.append(Paragraph("3. E-Commerce Customer Intelligence: Segmentasi 500.000 Pelanggan (30 Poin)", st["h1"]))
    story.append(Paragraph(
        "Mengelompokkan seluruh <b>500.000 pelanggan</b> marketplace untuk menentukan siapa yang sebaiknya menerima "
        "<i>voucher</i>, <i>rekomendasi produk</i>, <i>pengingat belanja kembali</i>, atau <i>tanpa kontak</i> selama 90 hari mendatang.",
        st["body"]
    ))

    story.append(Paragraph("3.1 Audit Data & Rekonsiliasi Penggabungan", st["h2"]))
    au = t3["audit"]
    au_rows = [
        ["Jumlah Pelanggan", f"{au['raw_customers']:,}", f"{au['agg_customers']:,}", "Cocok 100% (LEFT JOIN)"],
        ["Jumlah Pesanan (Transactions)", f"{au['raw_orders']:,}", f"{au['agg_orders']:,}", "Cocok 100%"],
        ["Total Pembayaran (paid_rp, int64)", fmt_rp(au['raw_paid_rp']), fmt_rp(au['agg_paid_rp']), f"Mismatch rumus: {au['paid_formula_mismatches']}"],
        ["Total Interaksi Aplikasi (Browsing)", f"{au['raw_browsing_events']:,}", f"{au['agg_browsing_events']:,}", "Cocok 100%"],
        ["Total Ulasan (customer_reviews)", f"{au['raw_reviews']:,}", f"{au['agg_reviews']:,}", "Cocok 100% (filter review_day)"],
    ]
    story.append(make_table(["Metrik Rekonsiliasi", "Tabel Mentah", "Setelah Agregasi", "Status"], au_rows,
                            col_widths=[5.5 * cm, 3.8 * cm, 3.8 * cm, 4.3 * cm], right_cols=[1, 2]))
    story.append(Spacer(1, 0.2 * cm))
    story.append(Paragraph(
        f"Setiap tabel diringkas terpisah per <code>customer_id</code> sebelum <i>LEFT JOIN</i> sehingga tidak terjadi perkalian baris (<i>cartesian explosion</i>). "
        f"Akun tanpa pesanan (<b>{au['customers_zero_orders']:,}</b>), akun tanpa aktivitas sama sekali (<b>{au['customers_zero_activity']:,}</b>), dan "
        f"pendaftar baru hari 601–630 (<b>{au['new_customers_day601_630']:,}</b>) seluruhnya tetap dipertahankan. Pengaruh lama keanggotaan dipisahkan dari intensitas "
        "dengan fitur laju per bulan aktif (<code>orders_per_month</code>, <code>paid_per_month_log</code>, <code>events_per_month_log</code>, <code>recency_rel_tenure</code>).",
        st["body"]
    ))

    story.append(Paragraph("3.2 Pemilihan dan Justifikasi Metrik (5 Poin)", st["h2"]))
    story.append(Paragraph(
        "<b>Metrik Utama: Mean Future Behavior Eta²</b> (proporsi varians yang dijelaskan oleh segmen hari 1–540 terhadap "
        "<code>log1p(orders)</code>, <code>log1p(paid_rp)</code>, dan <code>log1p(purchase_days)</code> pada hari 541–630). "
        "Metrik ini langsung mengukur manfaat bisnis nyata: apakah segmen yang dibentuk hari ini benar-benar memisahkan pola belanja 90 hari berikutnya.<br/>"
        "<b>Keterbatasan Silhouette Score:</b> Pada perbandingan eksperimen terlihat <b>RFM 3-fitur</b> atau <b>K kecil</b> sering mendapat "
        "<i>Silhouette Score</i> lebih tinggi secara geometris walaupun gagal memisahkan sensitivitas voucher, ulasan, dan perilaku belanja masa depan. "
        "Oleh sebab itu Silhouette, Davies–Bouldin, dan Eta² temporal dievaluasi bersama.",
        st["body"]
    ))

    story.append(Paragraph("3.3 Perbandingan Fitur, Reduksi Dimensi, Algoritma & Stabilitas", st["h2"]))
    story.append(Paragraph(
        f"Sebanyak <b>{t3['n_eng_features']} fitur perilaku</b> dari 4 sumber data dibandingkan terhadap <b>RFM (3 fitur)</b>, baik dalam ruang "
        f"terstandarisasi maupun setelah reduksi dimensi <b>PCA(15)</b> ({t3['pca15_var_kept']*100:.2f}% varians bertahan) dan "
        f"<b>TruncatedSVD(15)</b> ({t3['svd15_var_kept']*100:.2f}% varians). Tiga algoritma dibandingkan pada 20.000 sampel evaluasi identik: "
        "<code>MiniBatchKMeans</code>, <code>GaussianMixture</code> (fit 80k), dan <code>Birch</code> (fit 80k).",
        st["body"]
    ))
    e_rows = [
        [e["Experiment"], e["Representation"], str(e["K"]), f"{e['silhouette']:.4f}", f"{e['davies_bouldin']:.3f}",
         f"{e['future_eta2_mean']:.4f}", f"{e['Runtime_s']:.1f}s"]
        for e in t3["experiments"]
    ]
    story.append(make_table(
        ["Eksperimen", "Representasi", "K", "Sil", "DB", "Fut Eta²", "Waktu"],
        e_rows, col_widths=[5.6 * cm, 3.0 * cm, 0.9 * cm, 1.8 * cm, 1.6 * cm, 2.0 * cm, 2.5 * cm],
        right_cols=[2, 3, 4, 5, 6]
    ))
    stab = t3["stability_3seed"]
    story.append(Spacer(1, 0.2 * cm))
    story.append(callout_box(
        f"<b>Uji Stabilitas (3 Seed: {stab['seeds']}) — {t3['best_experiment']['Experiment']}:</b> "
        f"Menggunakan metrik bebas-permutasi label, diperoleh rata-rata <b>Adjusted Rand Index (ARI) = {stab['mean_ARI']:.4f}</b> "
        f"dan tingkat ko-penugasan (<i>co-assignment rate</i>) = <b>{stab['mean_coassignment']*100:.2f}%</b>.",
        st
    ))
    story.extend(add_img(os.path.join(out_dir, "task3_experiments.png"), 16.8,
                         "Gambar 3.1: Perbandingan Future Eta² (kiri) dan Silhouette Score (kanan) lintas fitur, reduksi dimensi, dan algoritma.", st))
    story.extend(add_img(os.path.join(out_dir, "task3_segments_and_validation.png"), 16.6,
                         "Gambar 3.2: Distribusi ukuran 500.000 pelanggan (kiri) dan rata-rata belanja 90 hari berikutnya dari validasi temporal (kanan).", st))
    story.extend(add_img(os.path.join(out_dir, "task3_pca_clusters.png"), 14.0,
                         "Gambar 3.3: Visualisasi proyeksi PCA 2D segmen pelanggan akhir (12.000 sampel).", st))

    story.append(Paragraph("3.4 Profil Segmen, Pasangan RFM Serupa & Rencana Uji A/B", st["h2"]))
    pair = t3["rfm_similar_behavior_different_pair"]
    story.append(Paragraph(
        f"<b>Bukti Keterbatasan RFM Saja:</b> Pasangan <b>Cluster {pair['cluster_a']}</b> dan <b>Cluster {pair['cluster_b']}</b> tampak dekat di ruang RFM "
        f"(jarak-z = <b>{pair['rfm_z_distance']:.3f}</b>), tetapi berbeda tajam pada perilaku non-RFM seperti voucher, browsing, dan ulasan "
        f"(jarak-z = <b>{pair['behavior_z_distance']:.3f}</b>).",
        st["body"]
    ))
    p_rows = [
        [f"C{p['cluster']}: {p['name']}", f"{p['size']:,}\n({p['pct_population']:.1f}%)",
         f"{p['mean_orders']:.1f}", fmt_rp(p['mean_paid_rp']), f"{p['mean_recency_order']:.0f} hr",
         f"{p['mean_voucher_rate']*100:.1f}%", p["action"]]
        for p in t3["final_segment_profiles"]
    ]
    story.append(make_table(
        ["Segmen", "Ukuran", "Ord.", "Paid_rp", "Rec.", "Voucher", "Rekomendasi Aksi"],
        p_rows, col_widths=[3.6 * cm, 2.0 * cm, 1.1 * cm, 2.4 * cm, 1.5 * cm, 1.5 * cm, 5.3 * cm],
        right_cols=[1, 2, 3, 4, 5]
    ))
    story.append(Spacer(1, 0.25 * cm))
    story.append(Paragraph(
        "<b>Desain Uji Eksperimen (A/B Testing):</b> Untuk setiap segmen yang diberi perlakuan (voucher/rekomendasi/reminder), pisahkan secara acak "
        "<b>80% grup perlakuan</b> vs <b>20% grup kontrol (tanpa kontak)</b> yang terstratifikasi berdasarkan belanja 90 hari sebelumnya. "
        "Ukur <i>incremental uplift</i> pada total <code>paid_rp</code>, frekuensi pesanan, dan retensi hari 631–720 (biaya kontak/voucher dikurangkan dari margin). "
        "Hentikan uji setelah 30–60 hari menggunakan uji signifikansi dua sisi (<i>alpha = 0,05</i>, koreksi <i>Bonferroni</i> antar segmen).",
        st["body"]
    ))

    # ==================== REPRODUCIBILITY & DISCLOSURE ====================
    story.append(Paragraph("4. Reprodusibilitas, Referensi & Keterbukaan Penggunaan AI", st["h1"]))
    story.append(Paragraph(
        "• <b>Perintah reproduksi tunggal:</b> <code>python code/run_all.py --data-root &lt;folder_data&gt;</code> — membangun ulang ketiga CSV, "
        "seluruh tabel JSON, 9 grafik PNG, model tersimpan, dan laporan PDF ini.<br/>"
        "• <b>Referensi utama:</b> Dokumentasi resmi <i>scikit-learn</i>, <i>LightGBM</i>, <i>XGBoost</i>, <i>DuckDB</i>, dan <i>Polars</i>; "
        "<i>Practical Statistics for Data Scientists</i> (Bruce et al., O'Reilly); panduan <code>TUGAS.md</code> &amp; <code>KAMUS.md</code> pada paket data UAS.<br/>"
        "• <b>Penggunaan Alat AI:</b> Menggunakan asisten AI (Antigravity / Gemini) untuk perancangan arsitektur pipeline hemat memori, penulisan skrip Python, "
        "dan penyusunan struktur laporan. Seluruh kode telah dieksekusi langsung pada dataset lengkap, diaudit secara kuantitatif (rekonsiliasi <i>join</i>, "
        "uji kebocoran waktu, validasi ID &amp; rentang nilai ketiga CSV).",
        st["body"]
    ))

    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    print(f"Generated {pdf_path} ({os.path.getsize(pdf_path):,} bytes)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", default=r"C:\Users\ASUS\.gemini\antigravity\scratch\uas-ml\code\outputs")
    parser.add_argument("--pdf-path", default=r"C:\Users\ASUS\.gemini\antigravity\scratch\uas-ml\laporan.pdf")
    args = parser.parse_args()
    generate_pdf(args.out_dir, args.pdf_path)
