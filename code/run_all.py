"""Single-command orchestrator to reproduce ALL UAS ML tables, charts, report PDF, and CSVs.

Usage:
    python code/run_all.py --data-root C:\\path\\to\\uas_ml_data
"""

import argparse
import os
import subprocess
import sys


def find_task_dir(root: str, marker_file: str) -> str:
    for dirpath, _, files in os.walk(root):
        if marker_file in files:
            return dirpath
    raise FileNotFoundError(f"Could not find {marker_file} under {root}")


def run_step(cmd: list[str], title: str):
    print(f"\n{'=' * 75}\n{title}\n{'=' * 75}", flush=True)
    res = subprocess.run(cmd)
    if res.returncode != 0:
        raise SystemExit(f"Step failed ({title}) with exit code {res.returncode}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-root", required=True, help="Root folder containing extracted fraud/, ritel/, segmentasi/ folders")
    parser.add_argument("--skip-tasks", nargs="*", default=[], help="Optional task numbers to skip (e.g. 1 2 3)")
    args = parser.parse_args()

    code_dir = os.path.dirname(os.path.abspath(__file__))
    repo_dir = os.path.dirname(code_dir)
    out_dir = os.path.join(code_dir, "outputs")
    model_dir = os.path.join(code_dir, "models")
    py = sys.executable

    if "1" not in args.skip_tasks:
        fraud_dir = find_task_dir(os.path.join(args.data_root, "fraud"), "fitur.csv")
        run_step([
            py, os.path.join(code_dir, "task1_fraud.py"),
            "--data-dir", fraud_dir,
            "--out-dir", out_dir,
            "--model-dir", model_dir,
            "--sub-path", os.path.join(repo_dir, "prediksi_klasifikasi.csv"),
        ], "STEP 1: FRAUD DETECTION (TASK 1)")

    if "2" not in args.skip_tasks:
        ritel_dir = find_task_dir(os.path.join(args.data_root, "ritel"), "train.csv")
        run_step([
            py, os.path.join(code_dir, "task2_ritel.py"),
            "--data-dir", ritel_dir,
            "--out-dir", out_dir,
            "--model-dir", model_dir,
            "--sub-path", os.path.join(repo_dir, "prediksi_regresi.csv"),
        ], "STEP 2: RETAIL SALES FORECASTING (TASK 2)")

    if "3" not in args.skip_tasks:
        seg_dir = find_task_dir(os.path.join(args.data_root, "segmentasi"), "customers.parquet")
        run_step([
            py, os.path.join(code_dir, "task3_segmentasi.py"),
            "--data-dir", seg_dir,
            "--out-dir", out_dir,
            "--model-dir", model_dir,
            "--sub-path", os.path.join(repo_dir, "cluster.csv"),
        ], "STEP 3: CUSTOMER SEGMENTATION (TASK 3)")

    run_step([
        py, os.path.join(code_dir, "generate_report.py"),
        "--out-dir", out_dir,
        "--pdf-path", os.path.join(repo_dir, "laporan.pdf"),
    ], "STEP 4: GENERATE LAPORAN.PDF")

    run_step([
        py, os.path.join(code_dir, "validate_submissions.py"),
        "--repo-dir", repo_dir,
        "--data-root", args.data_root,
    ], "STEP 5: VALIDATE ALL 3 SUBMISSION CSVs")

    print("\nALL UAS ML PIPELINE STEPS COMPLETED SUCCESSFULLY!")


if __name__ == "__main__":
    main()
