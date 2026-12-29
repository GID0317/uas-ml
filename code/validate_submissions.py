"""Strict validator for all three UAS ML submission CSV files."""

import argparse
import os
import sys
import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")


def validate_file(sub_path: str, tmpl_path: str, expected_cols: list[str], expected_rows: int, mode: str):
    print(f"\n--- Validating {os.path.basename(sub_path)} ---")
    assert os.path.exists(sub_path), f"Missing file: {sub_path}"
    sub = pd.read_csv(sub_path)
    tmpl = pd.read_csv(tmpl_path, usecols=[expected_cols[0]])

    assert list(sub.columns) == expected_cols, f"Header mismatch: got {list(sub.columns)}, expected {expected_cols}"
    assert len(sub) == expected_rows, f"Row count mismatch: got {len(sub):,}, expected {expected_rows:,}"
    assert sub.isna().sum().sum() == 0, f"Contains NaN/blank values: {sub.isna().sum().to_dict()}"

    id_col, val_col = expected_cols
    assert sub[id_col].nunique() == expected_rows, f"Duplicate IDs detected in {id_col}"
    assert set(sub[id_col].values) == set(tmpl[id_col].values), f"ID set does not match template {tmpl_path}"

    vals = sub[val_col].to_numpy()
    assert np.isfinite(vals).all(), f"Contains Inf values in {val_col}"

    if mode == "prob":
        assert (vals >= 0.0).all() and (vals <= 1.0).all(), f"Probabilities out of [0,1]: min={vals.min()}, max={vals.max()}"
        print(f"  [OK] {len(sub):,} rows | min={vals.min():.6f} max={vals.max():.6f} mean={vals.mean():.6f}")
    elif mode == "reg":
        assert (vals >= 0.0).all(), f"Negative forecasts found: min={vals.min()}"
        print(f"  [OK] {len(sub):,} rows | min={vals.min():.4f} max={vals.max():.4f} mean={vals.mean():.4f} sum={vals.sum():,.1f}")
    elif mode == "cluster":
        assert np.all(vals == np.floor(vals)), "Cluster labels must be integers"
        vals_i = vals.astype(int)
        noise_cnt = int((vals_i == -1).sum())
        noise_pct = 100.0 * noise_cnt / len(vals_i)
        non_noise = np.unique(vals_i[vals_i != -1])
        assert 2 <= len(non_noise) <= 30, f"Distinct clusters must be 2..30, got {len(non_noise)}"
        assert (non_noise >= 0).all() and (non_noise <= 9999).all(), "Cluster labels must be in 0..9999"
        assert noise_pct <= 10.0, f"Noise exceeds 10%: {noise_pct:.2f}%"
        print(f"  [OK] {len(sub):,} rows | clusters={len(non_noise)} ({list(non_noise)}) | noise={noise_cnt:,} ({noise_pct:.2f}%)")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-dir", default=r"C:\Users\ASUS\.gemini\antigravity\scratch\uas-ml")
    parser.add_argument("--data-root", default=r"C:\Users\ASUS\.gemini\antigravity\scratch\uas_ml_data")
    args = parser.parse_args()

    # Locate sample_submission.csv for each task dynamically
    def find_tmpl(sub):
        for root, _, files in os.walk(os.path.join(args.data_root, sub)):
            if "sample_submission.csv" in files:
                return os.path.join(root, "sample_submission.csv")
        raise FileNotFoundError(f"sample_submission.csv not found under {sub}")

    validate_file(
        os.path.join(args.repo_dir, "prediksi_klasifikasi.csv"),
        find_tmpl("fraud"),
        ["event_id", "probability"],
        500000,
        "prob",
    )
    validate_file(
        os.path.join(args.repo_dir, "prediksi_regresi.csv"),
        find_tmpl("ritel"),
        ["id", "unit"],
        128000,
        "reg",
    )
    validate_file(
        os.path.join(args.repo_dir, "cluster.csv"),
        find_tmpl("segmentasi"),
        ["customer_id", "cluster"],
        500000,
        "cluster",
    )
    print("\nALL 3 SUBMISSION CSV FILES PASSED STRICT VALIDATION!")


if __name__ == "__main__":
    main()
