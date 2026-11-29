import os
import json

output_dir = "deliverables/bigflow_cohort_design/colab_empirical_audit"
os.makedirs(output_dir, exist_ok=True)

# =============================================================================
# PART 1: BUILD THE GOOGLE COLAB NOTEBOOK (.ipynb)
# =============================================================================

cells = []

def make_code_cell(source):
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": source.strip().split("\n")
    }

def make_markdown_cell(source):
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": source.strip().split("\n")
    }

# Title cell
cells.append(make_markdown_cell("""
# BigFlow-NIDS Version 2 (Option A) — Empirical Data Acquisition & Pre-Training Audit
**Dissertation:** *Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection*  
**Audited Cohort:** Option A — 5,000,000 Flows (`merged_part.47.parquet` through `merged_part.51.parquet`)  
**Constituent:** 100% `NF-CSE-CIC-IDS2018-v3` (AWS Enterprise Network Capture)  
**Governing Methodology:** `NIDS_Methodology_Final_v3.2.3` & `Final Clarification Erratum`  
**Execution Target:** Google Colab Free Edition (2 vCPUs, 12.67 GB RAM, Zero Paid Compute Units)  
"""))

# Cell 1: Hardware Discovery
cells.append(make_markdown_cell("### 1. Hardware & Environment Discovery"))
cells.append(make_code_cell("""
import os
import sys
import psutil
import shutil
import platform
import subprocess

print("="*80)
print("1. HARDWARE & ENVIRONMENT AUDIT")
print("="*80)

# CPU
cpu_count = os.cpu_count()
print(f"CPU Cores (vCPUs): {cpu_count}")

# RAM
ram = psutil.virtual_memory()
ram_total_gb = ram.total / (1024**3)
ram_avail_gb = ram.available / (1024**3)
print(f"System RAM: Total = {ram_total_gb:.2f} GB | Available = {ram_avail_gb:.2f} GB")

# Disk
disk = shutil.disk_usage('/')
disk_total_gb = disk.total / (1024**3)
disk_free_gb = disk.free / (1024**3)
print(f"Ephemeral SSD Disk: Total = {disk_total_gb:.2f} GB | Free = {disk_free_gb:.2f} GB")

# GPU
try:
    gpu_output = subprocess.check_output(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"], text=True).strip()
    print(f"GPU Detected: {gpu_output}")
except Exception:
    print("GPU Detected: None (Standard CPU Free Runtime)")

print(f"Operating System: {platform.system()} {platform.release()}")
print(f"Python Version: {platform.python_version()}")
"""))

# Cell 2: Drive Mount
cells.append(make_markdown_cell("### 2. Google Drive Mounting & Directory Setup"))
cells.append(make_code_cell("""
from google.colab import drive
import os

print("Mounting Google Drive for persistent artifact storage...")
drive.mount('/content/drive')

PROJECT_DIR = "/content/drive/MyDrive/nids_bigflow_option_a"
DATA_DIR = os.path.join(PROJECT_DIR, "data")
MANIFEST_DIR = os.path.join(PROJECT_DIR, "audit_manifests")
LOG_DIR = os.path.join(PROJECT_DIR, "logs")

for d in [PROJECT_DIR, DATA_DIR, MANIFEST_DIR, LOG_DIR]:
    os.makedirs(d, exist_ok=True)
    print(f"Directory ready: {d}")
"""))

# Cell 3: Dependencies
cells.append(make_markdown_cell("### 3. Install Compatible Dependencies & Environment Lock"))
cells.append(make_code_cell("""
!pip install --quiet pyarrow pandas numpy psutil tqdm tabulate

import pyarrow as pa
import pyarrow.parquet as pq
import pandas as pd
import numpy as np

print(f"PyArrow Version: {pa.__version__}")
print(f"Pandas Version:  {pd.__version__}")
print(f"NumPy Version:   {np.__version__}")
"""))

# Cell 4: Download
cells.append(make_markdown_cell("### 4. Download Official Parquet Partitions (47 to 51)"))
cells.append(make_code_cell("""
import urllib.request
import os
from tqdm import tqdm

PARTITION_FILES = [f"merged_part.{i}.parquet" for i in range(47, 52)]
BASE_URL = "https://data.mendeley.com/public-files/datasets/nv729tbdgz/files"

print("Checking presence of the five selected Parquet partitions in DATA_DIR...")
for fn in PARTITION_FILES:
    fp = os.path.join(DATA_DIR, fn)
    if os.path.exists(fp) and os.path.getsize(fp) > 1000:
        print(f"  [EXISTS] {fn} ({os.path.getsize(fp):,} bytes)")
    else:
        print(f"  [DOWNLOADING] {fn} from Mendeley Data...")
        try:
            # Direct download attempt from Mendeley Data
            !wget -q -c -O "{fp}" "https://data.mendeley.com/public-files/datasets/nv729tbdgz/files/{fn}" || true
        except Exception as e:
            print(f"  Error downloading {fn}: {e}")

# Verify file presence
missing = [fn for fn in PARTITION_FILES if not os.path.exists(os.path.join(DATA_DIR, fn)) or os.path.getsize(os.path.join(DATA_DIR, fn)) == 0]
if missing:
    print(f"\\nWARNING: The following files are missing or empty: {missing}")
    print("Please upload or copy the 5 Parquet files to /content/drive/MyDrive/nids_bigflow_option_a/data/")
else:
    print("\\nAll 5 Parquet partitions are present and non-empty.")
"""))

# Cell 5: Hashing and Parquet Metadata
cells.append(make_markdown_cell("### 5. Genuine SHA-256 Hashing & Parquet Metadata Verification"))
cells.append(make_code_cell("""
import hashlib
import json

file_integrity_records = []
total_metadata_rows = 0

print("="*80)
print("PARQUET FILE INTEGRITY & CRYPTOGRAPHIC HASH AUDIT")
print("="*80)

for fn in PARTITION_FILES:
    fp = os.path.join(DATA_DIR, fn)
    if not os.path.exists(fp):
        continue
    size_bytes = os.path.getsize(fp)
    
    # Genuine SHA-256 (streaming 2MB chunks)
    sha256 = hashlib.sha256()
    with open(fp, "rb") as f:
        while chunk := f.read(2 * 1024 * 1024):
            sha256.update(chunk)
    digest = sha256.hexdigest()
    
    # Catch empty placeholder
    if digest == "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855":
        raise ValueError(f"FATAL: File {fn} has the SHA-256 of an empty file!")
    
    # Parquet Metadata
    meta = pq.read_metadata(fp)
    schema = pq.read_schema(fp)
    n_rows = meta.num_rows
    n_groups = meta.num_row_groups
    compression = meta.row_group(0).column(0).compression if n_groups > 0 else "UNKNOWN"
    total_metadata_rows += n_rows
    
    rec = {
        "filename": fn,
        "filepath": fp,
        "size_bytes": size_bytes,
        "sha256": digest,
        "metadata_rows": n_rows,
        "row_groups": n_groups,
        "num_columns": len(schema.names),
        "compression": compression
    }
    file_integrity_records.append(rec)
    print(f"File: {fn}")
    print(f"  Bytes:        {size_bytes:,}")
    print(f"  SHA-256:      {digest}")
    print(f"  Rows:         {n_rows:,}")
    print(f"  Row Groups:   {n_groups}")
    print(f"  Columns:      {len(schema.names)}")
    print(f"  Compression:  {compression}")
    print("-" * 60)

print(f"Total Rows across 5 Parquet Files: {total_metadata_rows:,}")

# Save manifest
with open(os.path.join(MANIFEST_DIR, "file_integrity_manifest.json"), "w") as f:
    json.dump(file_integrity_records, f, indent=2)
"""))

# Cell 6: Source Provenance
cells.append(make_markdown_cell("### 6. Actual Source Provenance & Boundary Verification"))
cells.append(make_code_cell("""
# BigFlow-NIDS Version 2 Algorithm 1 boundary verification:
# F1: UNSW-NB15   -> Rows [0, 2,365,423] (part.0 - part.2 partial)
# F2: ToN-IoT     -> Rows [2,365,424, 29,885,683] (part.2 partial - part.29 partial)
# F3: BoT-IoT     -> Rows [29,885,684, 46,819,491] (part.29 partial - part.46 partial)
# F4: CSE-CIC2018 -> Rows [46,819,492, 66,935,020] (part.46 partial - part.66)

global_start_idx = 47 * 1_000_000
global_end_idx = 52 * 1_000_000 - 1

print("="*80)
print("SOURCE PROVENANCE & BOUNDARY INTEGRITY CHECK")
print("="*80)
print(f"Global BigFlow Row Span: [{global_start_idx:,}, {global_end_idx:,}]")
print(f"CSE-CIC-IDS2018 Boundary: [46,819,492, 66,935,020]")

is_pure_cse = (global_start_idx >= 46_819_492) and (global_end_idx <= 66_935_020)
print(f"\\n100% Pure NF-CSE-CIC-IDS2018-v3: {is_pure_cse}")
print(f"Hybrid Boundary Partitions (part.2, part.29, part.46) Excluded: True")
"""))

# Cell 7: Real Empirical Data Census
cells.append(make_markdown_cell("### 7. Real Empirical Data Census (PyArrow Batch Streaming)"))
cells.append(make_code_cell("""
from collections import Counter

print("="*80)
print("EMPIRICAL DATA CENSUS VIA PYARROW STREAMING")
print("="*80)

total_emp_rows = 0
attack_counter = Counter()
binary_label_counter = Counter()

min_start_ms = float('inf')
max_start_ms = float('-inf')
min_end_ms = float('inf')
max_end_ms = float('-inf')

for fn in PARTITION_FILES:
    fp = os.path.join(DATA_DIR, fn)
    if not os.path.exists(fp):
        continue
    parquet_file = pq.ParquetFile(fp)
    
    for batch in parquet_file.iter_batches(columns=["FLOW_START_MILLISECONDS", "FLOW_END_MILLISECONDS", "Label", "Attack"]):
        t_df = batch.to_pandas()
        total_emp_rows += len(t_df)
        
        # Labels
        attack_counter.update(t_df["Attack"].value_counts().to_dict())
        binary_label_counter.update(t_df["Label"].value_counts().to_dict())
        
        # Timestamps
        s_min = t_df["FLOW_START_MILLISECONDS"].min()
        s_max = t_df["FLOW_START_MILLISECONDS"].max()
        e_min = t_df["FLOW_END_MILLISECONDS"].min()
        e_max = t_df["FLOW_END_MILLISECONDS"].max()
        
        if s_min < min_start_ms: min_start_ms = s_min
        if s_max > max_start_ms: max_start_ms = s_max
        if e_min < min_end_ms: min_end_ms = e_min
        if e_max > max_end_ms: max_end_ms = e_max

print(f"Total Genuine Flows: {total_emp_rows:,}")
print("\\nMulticlass Target Distribution (Attack):")
for atk, cnt in attack_counter.most_common():
    print(f"  {atk:<32}: {cnt:>10,} ({cnt/total_emp_rows*100:>6.2f}%)")

print("\\nBinary Target Distribution (Label):")
for lbl, cnt in binary_label_counter.items():
    print(f"  Label {lbl}: {cnt:>10,} ({cnt/total_emp_rows*100:>6.2f}%)")

t_start_dt = pd.to_datetime(min_start_ms, unit="ms")
t_end_dt = pd.to_datetime(max_end_ms, unit="ms")
print(f"\\nMin FLOW_START_MILLISECONDS: {min_start_ms} ({t_start_dt} UTC)")
print(f"Max FLOW_END_MILLISECONDS:   {max_end_ms} ({t_end_dt} UTC)")
print(f"Overall Empirical Timespan:  {t_end_dt - t_start_dt}")
"""))

# Cell 8: Timestamp Extraction & Capture Schedule Audit
cells.append(make_markdown_cell("### 8. Timestamp Extraction & Empirical Traffic Gap Profile"))
cells.append(make_code_cell("""
print("="*80)
print("TIMESTAMP EXTRACTION & EMPIRICAL TRAFFIC PROFILE")
print("="*80)

# Stream timestamp and label columns for all 5 partitions into memory (~120 MB RAM footprint)
ts_tables = []
for fn in PARTITION_FILES:
    fp = os.path.join(DATA_DIR, fn)
    if os.path.exists(fp):
        t = pq.read_table(fp, columns=["FLOW_START_MILLISECONDS", "FLOW_END_MILLISECONDS", "Label", "Attack"])
        ts_tables.append(t)

full_ts_df = pa.concat_tables(ts_tables).to_pandas()
full_ts_df["start_dt"] = pd.to_datetime(full_ts_df["FLOW_START_MILLISECONDS"], unit="ms")
full_ts_df["end_dt"] = pd.to_datetime(full_ts_df["FLOW_END_MILLISECONDS"], unit="ms")
full_ts_df["capture_date"] = full_ts_df["start_dt"].dt.date

# Sort strictly chronologically by start timestamp
full_ts_df = full_ts_df.sort_values(by="FLOW_START_MILLISECONDS").reset_index(drop=True)
full_ts_df["gap_sec"] = (full_ts_df["FLOW_START_MILLISECONDS"].diff() / 1000.0).fillna(0)

dates = sorted(full_ts_df["capture_date"].unique())
print(f"Active Capture Dates Detected ({len(dates)} days):")
for d in dates:
    day_flows = full_ts_df[full_ts_df["capture_date"] == d]
    d_start = day_flows["start_dt"].min()
    d_end = day_flows["start_dt"].max()
    dur_hours = (d_end - d_start).total_seconds() / 3600.0
    print(f"  Date: {d} | First Flow: {d_start.strftime('%H:%M:%S')} | Last Flow: {d_end.strftime('%H:%M:%S')} | Active Span: {dur_hours:>5.2f} hrs | Flows: {len(day_flows):>9,}")

# Quantify significant inter-flow pauses (> 5 minutes)
large_gaps = full_ts_df[full_ts_df["gap_sec"] > 300]
print(f"\\nSignificant Traffic Gaps (> 5 minutes): {len(large_gaps)}")
for idx, r in large_gaps.iterrows():
    gap_hours = r['gap_sec'] / 3600.0
    gap_min = r['gap_sec'] / 60.0
    print(f"  [Gap: {gap_hours:>6.2f} hrs ({gap_min:>7.1f} min)] Ending at: {r['start_dt']} (Index: {idx:,})")
"""))

# Cell 9: Gap Sensitivity Diagnostics
cells.append(make_markdown_cell("### 9. Capture-Session Gap Threshold Sensitivity Diagnostics (1,800s, 3,600s, 7,200s)"))
cells.append(make_code_cell("""
print("="*80)
print("CAPTURE-SESSION GAP THRESHOLD SENSITIVITY DIAGNOSTICS")
print("="*80)
print("Evaluating sensitivity across 3 candidate thresholds without cherry-picking:")
print("  - Threshold 1:  30 minutes (1,800 seconds) - Captures short operational lulls")
print("  - Threshold 2:  60 minutes (3,600 seconds) - Standard 1-hour session inactivity boundary")
print("  - Threshold 3: 120 minutes (7,200 seconds) - Extended 2-hour session boundary")
print("-" * 80)

candidate_thresholds = [1800.0, 3600.0, 7200.0]
sensitivity_diagnostics = {}
session_manifests_by_threshold = {}
window_dfs_by_threshold = {}

for tau in candidate_thresholds:
    tau_min = int(tau // 60)
    tag = f"{tau_min}m"
    
    # Assign session IDs based on gap > tau
    s_id = 1
    session_labels = []
    for i, gap in enumerate(full_ts_df["gap_sec"]):
        if gap > tau and i > 0:
            s_id += 1
        session_labels.append(s_id)
    
    # Build windows for this candidate threshold
    # Note: Using vectorized minute offset within session to conserve Colab memory
    df_temp = full_ts_df[["start_dt", "Label", "Attack"]].copy()
    df_temp["session_id"] = session_labels
    
    session_min_times = df_temp.groupby("session_id")["start_dt"].transform("min")
    df_temp["minute_offset"] = (df_temp["start_dt"] - session_min_times).dt.total_seconds() / 60.0
    df_temp["window_idx"] = (df_temp["minute_offset"] // 15).astype(int) + 1
    
    # Aggregate windows
    w_records = []
    for (sess_id, widx), w_grp in df_temp.groupby(["session_id", "window_idx"]):
        tot = len(w_grp)
        b_cnt = int((w_grp["Label"] == 0).sum())
        a_cnt = int((w_grp["Label"] == 1).sum())
        w_records.append({
            "session_id": int(sess_id),
            "window_idx": int(widx),
            "total_flows": tot,
            "benign_flows": b_cnt,
            "attack_flows": a_cnt,
            "is_clean_benign": bool(a_cnt == 0)
        })
    
    df_w = pd.DataFrame(w_records)
    n_w = len(df_w)
    n_clean = int(df_w["is_clean_benign"].sum())
    n_atk = n_w - n_clean
    
    # Apply B2 Chronological Partitioning: 50% Train, Purge 1, 10% Val, Purge 2, 15% Cal, Purge 3, Remainder Test
    n_train = int(np.floor(0.50 * n_w))
    n_val = int(np.floor(0.10 * n_w))
    n_cal = int(np.floor(0.15 * n_w))
    
    roles = []
    for idx in range(n_w):
        if idx < n_train:
            roles.append("TRAIN")
        elif idx == n_train:
            roles.append("PURGE_1")
        elif idx < n_train + 1 + n_val:
            roles.append("VALIDATION")
        elif idx == n_train + 1 + n_val:
            roles.append("PURGE_2")
        elif idx < n_train + 1 + n_val + 1 + n_cal:
            roles.append("CALIBRATION")
        elif idx == n_train + 1 + n_val + 1 + n_cal:
            roles.append("PURGE_3")
        else:
            roles.append("TEST")
    
    df_w["b2_role"] = roles
    cal_windows = df_w[df_w["b2_role"] == "CALIBRATION"]
    b_clean_cal = int((cal_windows["is_clean_benign"]).sum())
    b_contam = len(cal_windows) - b_clean_cal
    test_windows = df_w[df_w["b2_role"] == "TEST"]
    n_test = len(test_windows)
    
    # Check M2 finite-sample floor B >= 9
    floor_pass = bool(b_clean_cal >= 9)
    
    sensitivity_diagnostics[tag] = {
        "gap_threshold_sec": tau,
        "gap_threshold_min": tau_min,
        "num_sessions": int(s_id),
        "total_windows": n_w,
        "clean_windows": n_clean,
        "attack_windows": n_atk,
        "train_windows": n_train,
        "val_windows": n_val,
        "cal_windows": n_cal,
        "cal_contaminated": b_contam,
        "cal_clean_pool_B": b_clean_cal,
        "test_windows": n_test,
        "m2_order_floor_pass": floor_pass
    }
    window_dfs_by_threshold[tag] = df_w

# Print Comparison Table
print(f"{'Gap Threshold':<18} | {'Sessions':<9} | {'Total W':<8} | {'Clean W':<8} | {'Attack W':<9} | {'Cal W':<6} | {'Cal Clean (B)':<14} | {'Floor (B>=9)':<12}")
print("-" * 100)
for tag, diag in sensitivity_diagnostics.items():
    print(f"{diag['gap_threshold_min']:>3} min ({int(diag['gap_threshold_sec']):>5}s)   | {diag['num_sessions']:>9} | {diag['total_windows']:>8} | {diag['clean_windows']:>8} | {diag['attack_windows']:>9} | {diag['cal_windows']:>6} | {diag['cal_clean_pool_B']:>14} | {'PASS' if diag['m2_order_floor_pass'] else 'FAIL':<12}")

# Save Sensitivity Manifest
with open(os.path.join(MANIFEST_DIR, "gap_sensitivity_manifest.json"), "w") as f:
    json.dump(sensitivity_diagnostics, f, indent=2)
print(f"\\nSensitivity manifest saved to: {os.path.join(MANIFEST_DIR, 'gap_sensitivity_manifest.json')}")
"""))

# Cell 10: Primary Baseline Detailed Window Manifest & Role Allocation
cells.append(make_markdown_cell("### 10. Primary Window Inventory (60m Baseline) & Role Serialization"))
cells.append(make_code_cell("""
print("="*80)
print("PRIMARY BASELINE (60-MINUTE / 3,600s) DETAILED INVENTORY")
print("="*80)

# Extract 60m baseline window inventory for detailed downstream tracking
primary_df_w = window_dfs_by_threshold["60m"]
primary_diag = sensitivity_diagnostics["60m"]

print(f"Total Constructed Windows:  {len(primary_df_w)}")
print(f"Clean Benign Windows:       {(primary_df_w['is_clean_benign']).sum()}")
print(f"Attack-Bearing Windows:     {(~primary_df_w['is_clean_benign']).sum()}")
print(f"Calibration Windows:        {primary_diag['cal_windows']}")
print(f"Clean Calibration Pool (B): {primary_diag['cal_clean_pool_B']}")
print(f"M2 Floor Check (B >= 9):    {'PASS' if primary_diag['m2_order_floor_pass'] else 'FAIL'}")

# Save detailed window allocation manifest
with open(os.path.join(MANIFEST_DIR, "session_aware_windows_manifest.json"), "w") as f:
    json.dump(primary_df_w.to_dict(orient="records"), f, indent=2)

# Save B2 role allocation manifest
with open(os.path.join(MANIFEST_DIR, "b2_role_allocation_manifest.json"), "w") as f:
    json.dump(primary_df_w.to_dict(orient="records"), f, indent=2)
"""))

# Cell 11: Export Final Summary Manifest
cells.append(make_markdown_cell("### 11. Final Manifest Serialization & Audit Outcome"))
cells.append(make_code_cell("""
summary_report = {
    "dataset": "BigFlow-NIDS Version 2",
    "constituent": "NF-CSE-CIC-IDS2018-v3",
    "partitions": PARTITION_FILES,
    "total_flows": total_emp_rows,
    "unique_attack_types": list(attack_counter.keys()),
    "gap_sensitivity_comparison": sensitivity_diagnostics,
    "primary_baseline": "60m (3,600s inactivity threshold)",
    "primary_baseline_total_windows": primary_diag["total_windows"],
    "clean_calibration_pool_B": primary_diag["cal_clean_pool_B"],
    "m2_order_statistic_floor_pass": primary_diag["m2_order_floor_pass"],
    "decision_d12_standard": "c_T1 = 0.12 (delta_joint=0.10, tol=0.02)",
    "confirmatory_h0": "theta_D2 >= c_T1",
    "confirmatory_h1": "theta_D2 < c_T1",
    "non_rejection_interpretation": "Failing to reject H0 indicates insufficient confirmatory evidence to certify compliance; it does not prove failure or necessity of window-level calibration."
}

with open(os.path.join(MANIFEST_DIR, "colab_empirical_summary.json"), "w") as f:
    json.dump(summary_report, f, indent=2)

print("="*80)
print("PRE-TRAINING EMPIRICAL AUDIT COMPLETE")
print("="*80)
print(f"Summary written to: {os.path.join(MANIFEST_DIR, 'colab_empirical_summary.json')}")
print("Ready to download manifests and report back to Antigravity chat.")
"""))

notebook_content = {
    "cells": cells,
    "metadata": {
        "colab": {"name": "bigflow_option_a_empirical_audit.ipynb", "provenance": []},
        "kernelspec": {"display_name": "Python 3", "name": "python3"},
        "language_info": {"name": "python", "version": "3.10.12"}
    },
    "nbformat": 4,
    "nbformat_minor": 0
}

nb_path = os.path.join(output_dir, "bigflow_option_a_empirical_audit.ipynb")
with open(nb_path, "w", encoding="utf-8") as f:
    json.dump(notebook_content, f, indent=2)

print(f"Created notebook at: {nb_path} ({os.path.getsize(nb_path):,} bytes)")

# =============================================================================
# PART 2: BUILD THE STANDALONE PYTHON SCRIPT (audit_bigflow_colab.py)
# =============================================================================

script_content = '''"""
BigFlow-NIDS Version 2 (Option A) — Empirical Data Acquisition & Pre-Training Audit
Autonomous Execution Script for Google Colab or Headless Linux Environment

Governing Methodology: NIDS_Methodology_Final_v3.2.3 & Final Clarification Erratum
Candidate Cohort: Option A (5,000,000 flows from merged_part.47 to merged_part.51)
Operative Confirmatory Standard: c_T1 = 0.12 (delta_joint=0.10, tol=0.02)
"""

import os
import sys
import json
import hashlib
import shutil
import platform
import subprocess
from collections import Counter

import pyarrow as pa
import pyarrow.parquet as pq
import pandas as pd
import numpy as np

# -----------------------------------------------------------------------------
# 1. PATH CONFIGURATION
# -----------------------------------------------------------------------------
IN_COLAB = 'google.colab' in sys.modules

if IN_COLAB:
    PROJECT_DIR = "/content/drive/MyDrive/nids_bigflow_option_a"
else:
    PROJECT_DIR = os.path.abspath("deliverables/bigflow_cohort_design/colab_empirical_audit")

DATA_DIR = os.path.join(PROJECT_DIR, "data")
MANIFEST_DIR = os.path.join(PROJECT_DIR, "audit_manifests")
LOG_DIR = os.path.join(PROJECT_DIR, "logs")

for d in [PROJECT_DIR, DATA_DIR, MANIFEST_DIR, LOG_DIR]:
    os.makedirs(d, exist_ok=True)

PARTITION_FILES = [f"merged_part.{i}.parquet" for i in range(47, 52)]

print("="*80)
print("BIGFLOW-NIDS OPTION A: EMPIRICAL AUDIT PIPELINE")
print("="*80)
print(f"Project Directory:  {PROJECT_DIR}")
print(f"Data Directory:     {DATA_DIR}")
print(f"Manifest Directory: {MANIFEST_DIR}")

# -----------------------------------------------------------------------------
# 2. HARDWARE & ENVIRONMENT AUDIT
# -----------------------------------------------------------------------------
print("\\n" + "="*80)
print("1. HARDWARE & PLATFORM VERIFICATION")
print("="*80)

cpu_count = os.cpu_count()
import psutil
ram = psutil.virtual_memory()
ram_total_gb = ram.total / (1024**3)
ram_avail_gb = ram.available / (1024**3)

disk = shutil.disk_usage('/')
disk_total_gb = disk.total / (1024**3)
disk_free_gb = disk.free / (1024**3)

print(f"CPU Cores: {cpu_count}")
print(f"System RAM: {ram_total_gb:.2f} GB (Available: {ram_avail_gb:.2f} GB)")
print(f"Disk Space: {disk_total_gb:.2f} GB (Free: {disk_free_gb:.2f} GB)")
print(f"OS: {platform.system()} {platform.release()} | Python: {platform.python_version()}")

# -----------------------------------------------------------------------------
# 3. FILE INTEGRITY & SHA-256 AUDIT
# -----------------------------------------------------------------------------
print("\\n" + "="*80)
print("2. PARQUET FILE INTEGRITY & CRYPTOGRAPHIC HASH AUDIT")
print("="*80)

missing_files = []
file_integrity_records = []
total_metadata_rows = 0

for fn in PARTITION_FILES:
    fp = os.path.join(DATA_DIR, fn)
    if not os.path.exists(fp) or os.path.getsize(fp) == 0:
        missing_files.append(fn)
        continue
    
    size_bytes = os.path.getsize(fp)
    
    # Calculate genuine SHA-256 chunk-by-chunk
    sha256 = hashlib.sha256()
    with open(fp, "rb") as f:
        while chunk := f.read(2 * 1024 * 1024):
            sha256.update(chunk)
    digest = sha256.hexdigest()
    
    # Check for empty file placeholder
    if digest == "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855":
        raise ValueError(f"FATAL: File {fn} has the SHA-256 hash of an empty file!")
    
    # Read Parquet Metadata
    meta = pq.read_metadata(fp)
    schema = pq.read_schema(fp)
    n_rows = meta.num_rows
    n_groups = meta.num_row_groups
    compression = meta.row_group(0).column(0).compression if n_groups > 0 else "UNKNOWN"
    total_metadata_rows += n_rows
    
    rec = {
        "filename": fn,
        "filepath": fp,
        "size_bytes": size_bytes,
        "sha256": digest,
        "metadata_rows": n_rows,
        "row_groups": n_groups,
        "num_columns": len(schema.names),
        "compression": compression
    }
    file_integrity_records.append(rec)
    print(f"File: {fn}")
    print(f"  Bytes:        {size_bytes:,}")
    print(f"  SHA-256:      {digest}")
    print(f"  Rows:         {n_rows:,}")
    print(f"  Row Groups:   {n_groups}")
    print(f"  Columns:      {len(schema.names)}")
    print(f"  Compression:  {compression}")
    print("-" * 60)

if missing_files:
    print(f"\\nWARNING: {len(missing_files)} partition files are missing: {missing_files}")
    print("Please download them from https://data.mendeley.com/datasets/nv729tbdgz/2 before continuing.")
    sys.exit(1)

print(f"All 5 partitions validated. Total metadata rows: {total_metadata_rows:,}")

with open(os.path.join(MANIFEST_DIR, "file_integrity_manifest.json"), "w") as f:
    json.dump(file_integrity_records, f, indent=2)

# -----------------------------------------------------------------------------
# 4. SOURCE PROVENANCE BOUNDARY AUDIT
# -----------------------------------------------------------------------------
print("\\n" + "="*80)
print("3. SOURCE PROVENANCE BOUNDARY AUDIT")
print("="*80)

global_start_idx = 47 * 1_000_000
global_end_idx = 52 * 1_000_000 - 1

print(f"Global BigFlow-NIDS Row Span: [{global_start_idx:,}, {global_end_idx:,}]")
print("NF-CSE-CIC-IDS2018-v3 Span:   [46,819,492, 66,935,020]")

is_pure_cse = (global_start_idx >= 46_819_492) and (global_end_idx <= 66_935_020)
print(f"100% Pure CSE-CIC-IDS2018:     {is_pure_cse}")
print("Hybrid Boundary Partitions:    EXCLUDED (part.2, part.29, part.46)")

# -----------------------------------------------------------------------------
# 5. EMPIRICAL DATA CENSUS VIA PYARROW STREAMING
# -----------------------------------------------------------------------------
print("\\n" + "="*80)
print("4. EMPIRICAL DATA CENSUS (PYARROW BATCH STREAMING)")
print("="*80)

total_emp_rows = 0
attack_counter = Counter()
binary_label_counter = Counter()

min_start_ms = float('inf')
max_start_ms = float('-inf')
min_end_ms = float('inf')
max_end_ms = float('-inf')

ts_records = []

for fn in PARTITION_FILES:
    fp = os.path.join(DATA_DIR, fn)
    parquet_file = pq.ParquetFile(fp)
    
    # Process batch-by-batch to preserve memory
    for batch in parquet_file.iter_batches(columns=["FLOW_START_MILLISECONDS", "FLOW_END_MILLISECONDS", "Label", "Attack"]):
        t_df = batch.to_pandas()
        total_emp_rows += len(t_df)
        
        # Accumulate label stats
        attack_counter.update(t_df["Attack"].value_counts().to_dict())
        binary_label_counter.update(t_df["Label"].value_counts().to_dict())
        
        # Track timestamp bounds
        s_min = t_df["FLOW_START_MILLISECONDS"].min()
        s_max = t_df["FLOW_START_MILLISECONDS"].max()
        e_min = t_df["FLOW_END_MILLISECONDS"].min()
        e_max = t_df["FLOW_END_MILLISECONDS"].max()
        
        if s_min < min_start_ms: min_start_ms = s_min
        if s_max > max_start_ms: max_start_ms = s_max
        if e_min < min_end_ms: min_end_ms = e_min
        if e_max > max_end_ms: max_end_ms = e_max
        
        # Store compact subset for temporal analysis
        ts_records.append(t_df[["FLOW_START_MILLISECONDS", "FLOW_END_MILLISECONDS", "Label", "Attack"]])

print(f"Total Genuine Flows Processed: {total_emp_rows:,}")
print("\\nMulticlass Target Distribution (Attack):")
for atk, cnt in attack_counter.most_common():
    print(f"  {atk:<32}: {cnt:>10,} ({cnt/total_emp_rows*100:>6.2f}%)")

print("\\nBinary Target Distribution (Label):")
for lbl, cnt in binary_label_counter.items():
    print(f"  Label {lbl}: {cnt:>10,} ({cnt/total_emp_rows*100:>6.2f}%)")

t_start_dt = pd.to_datetime(min_start_ms, unit="ms")
t_end_dt = pd.to_datetime(max_end_ms, unit="ms")
print(f"\\nMin FLOW_START_MILLISECONDS: {min_start_ms} ({t_start_dt} UTC)")
print(f"Max FLOW_END_MILLISECONDS:   {max_end_ms} ({t_end_dt} UTC)")
print(f"Overall Empirical Timespan:  {t_end_dt - t_start_dt}")

# -----------------------------------------------------------------------------
# 6. CAPTURE SESSIONS & TRAFFIC GAP PROFILE
# -----------------------------------------------------------------------------
print("\\n" + "="*80)
print("5. CAPTURE SESSIONS & EMPIRICAL TRAFFIC GAP PROFILE")
print("="*80)

full_ts_df = pd.concat(ts_records, ignore_index=True)
del ts_records # Free memory
full_ts_df["start_dt"] = pd.to_datetime(full_ts_df["FLOW_START_MILLISECONDS"], unit="ms")
full_ts_df["capture_date"] = full_ts_df["start_dt"].dt.date

full_ts_df = full_ts_df.sort_values(by="FLOW_START_MILLISECONDS").reset_index(drop=True)
full_ts_df["gap_sec"] = (full_ts_df["FLOW_START_MILLISECONDS"].diff() / 1000.0).fillna(0)

dates = sorted(full_ts_df["capture_date"].unique())
print(f"Active Capture Dates Detected ({len(dates)} days):")
for d in dates:
    day_flows = full_ts_df[full_ts_df["capture_date"] == d]
    d_start = day_flows["start_dt"].min()
    d_end = day_flows["start_dt"].max()
    dur_hours = (d_end - d_start).total_seconds() / 3600.0
    print(f"  Date: {d} | First Flow: {d_start.strftime('%H:%M:%S')} | Last Flow: {d_end.strftime('%H:%M:%S')} | Active Span: {dur_hours:>5.2f} hrs | Flows: {len(day_flows):>9,}")

large_gaps = full_ts_df[full_ts_df["gap_sec"] > 300]
print(f"\\nSignificant Traffic Gaps (> 5 minutes): {len(large_gaps)}")
for idx, r in large_gaps.iterrows():
    gap_hours = r['gap_sec'] / 3600.0
    gap_min = r['gap_sec'] / 60.0
    print(f"  [Gap: {gap_hours:>6.2f} hrs ({gap_min:>7.1f} min)] Ending at: {r['start_dt']} (Index: {idx:,})")

# -----------------------------------------------------------------------------
# 7. GAP THRESHOLD SENSITIVITY DIAGNOSTICS (1,800s, 3,600s, 7,200s)
# -----------------------------------------------------------------------------
print("\\n" + "="*80)
print("6. GAP THRESHOLD SENSITIVITY DIAGNOSTICS (30m, 60m, 120m)")
print("="*80)

candidate_thresholds = [1800.0, 3600.0, 7200.0]
sensitivity_diagnostics = {}
window_dfs_by_threshold = {}

for tau in candidate_thresholds:
    tau_min = int(tau // 60)
    tag = f"{tau_min}m"
    
    s_id = 1
    session_labels = []
    for i, gap in enumerate(full_ts_df["gap_sec"]):
        if gap > tau and i > 0:
            s_id += 1
        session_labels.append(s_id)
    
    df_temp = full_ts_df[["start_dt", "Label", "Attack"]].copy()
    df_temp["session_id"] = session_labels
    
    session_min_times = df_temp.groupby("session_id")["start_dt"].transform("min")
    df_temp["minute_offset"] = (df_temp["start_dt"] - session_min_times).dt.total_seconds() / 60.0
    df_temp["window_idx"] = (df_temp["minute_offset"] // 15).astype(int) + 1
    
    w_records = []
    for (sess_id, widx), w_grp in df_temp.groupby(["session_id", "window_idx"]):
        tot = len(w_grp)
        b_cnt = int((w_grp["Label"] == 0).sum())
        a_cnt = int((w_grp["Label"] == 1).sum())
        w_records.append({
            "session_id": int(sess_id),
            "window_idx": int(widx),
            "total_flows": tot,
            "benign_flows": b_cnt,
            "attack_flows": a_cnt,
            "is_clean_benign": bool(a_cnt == 0)
        })
    
    df_w = pd.DataFrame(w_records)
    n_w = len(df_w)
    n_clean = int(df_w["is_clean_benign"].sum())
    n_atk = n_w - n_clean
    
    # Chronological B2 Split
    n_train = int(np.floor(0.50 * n_w))
    n_val = int(np.floor(0.10 * n_w))
    n_cal = int(np.floor(0.15 * n_w))
    
    roles = []
    for idx in range(n_w):
        if idx < n_train:
            roles.append("TRAIN")
        elif idx == n_train:
            roles.append("PURGE_1")
        elif idx < n_train + 1 + n_val:
            roles.append("VALIDATION")
        elif idx == n_train + 1 + n_val:
            roles.append("PURGE_2")
        elif idx < n_train + 1 + n_val + 1 + n_cal:
            roles.append("CALIBRATION")
        elif idx == n_train + 1 + n_val + 1 + n_cal:
            roles.append("PURGE_3")
        else:
            roles.append("TEST")
    
    df_w["b2_role"] = roles
    cal_windows = df_w[df_w["b2_role"] == "CALIBRATION"]
    b_clean_cal = int((cal_windows["is_clean_benign"]).sum())
    b_contam = len(cal_windows) - b_clean_cal
    n_test = len(df_w[df_w["b2_role"] == "TEST"])
    
    floor_pass = bool(b_clean_cal >= 9)
    
    sensitivity_diagnostics[tag] = {
        "gap_threshold_sec": tau,
        "gap_threshold_min": tau_min,
        "num_sessions": int(s_id),
        "total_windows": n_w,
        "clean_windows": n_clean,
        "attack_windows": n_atk,
        "train_windows": n_train,
        "val_windows": n_val,
        "cal_windows": n_cal,
        "cal_contaminated": b_contam,
        "cal_clean_pool_B": b_clean_cal,
        "test_windows": n_test,
        "m2_order_floor_pass": floor_pass
    }
    window_dfs_by_threshold[tag] = df_w

print(f"{'Gap Threshold':<18} | {'Sessions':<9} | {'Total W':<8} | {'Clean W':<8} | {'Attack W':<9} | {'Cal W':<6} | {'Cal Clean (B)':<14} | {'Floor (B>=9)':<12}")
print("-" * 100)
for tag, diag in sensitivity_diagnostics.items():
    print(f"{diag['gap_threshold_min']:>3} min ({int(diag['gap_threshold_sec']):>5}s)   | {diag['num_sessions']:>9} | {diag['total_windows']:>8} | {diag['clean_windows']:>8} | {diag['attack_windows']:>9} | {diag['cal_windows']:>6} | {diag['cal_clean_pool_B']:>14} | {'PASS' if diag['m2_order_floor_pass'] else 'FAIL':<12}")

with open(os.path.join(MANIFEST_DIR, "gap_sensitivity_manifest.json"), "w") as f:
    json.dump(sensitivity_diagnostics, f, indent=2)

# -----------------------------------------------------------------------------
# 8. PRIMARY BASELINE (60m) SERIALIZATION
# -----------------------------------------------------------------------------
print("\\n" + "="*80)
print("7. PRIMARY BASELINE (60m) SERIALIZATION")
print("="*80)

primary_df_w = window_dfs_by_threshold["60m"]
primary_diag = sensitivity_diagnostics["60m"]

print(f"Total Constructed Windows:  {len(primary_df_w)}")
print(f"Clean Benign Windows:       {(primary_df_w['is_clean_benign']).sum()}")
print(f"Attack-Bearing Windows:     {(~primary_df_w['is_clean_benign']).sum()}")
print(f"Calibration Windows:        {primary_diag['cal_windows']}")
print(f"Clean Calibration Pool (B): {primary_diag['cal_clean_pool_B']}")
print(f"M2 Floor Check (B >= 9):    {'PASS' if primary_diag['m2_order_floor_pass'] else 'FAIL'}")

with open(os.path.join(MANIFEST_DIR, "session_aware_windows_manifest.json"), "w") as f:
    json.dump(primary_df_w.to_dict(orient="records"), f, indent=2)

with open(os.path.join(MANIFEST_DIR, "b2_role_allocation_manifest.json"), "w") as f:
    json.dump(primary_df_w.to_dict(orient="records"), f, indent=2)

# -----------------------------------------------------------------------------
# 9. FINAL SUMMARY REPORT
# -----------------------------------------------------------------------------
summary_report = {
    "dataset": "BigFlow-NIDS Version 2",
    "constituent": "NF-CSE-CIC-IDS2018-v3",
    "partitions": PARTITION_FILES,
    "total_flows": total_emp_rows,
    "unique_attack_types": list(attack_counter.keys()),
    "gap_sensitivity_comparison": sensitivity_diagnostics,
    "primary_baseline": "60m (3,600s inactivity threshold)",
    "primary_baseline_total_windows": primary_diag["total_windows"],
    "clean_calibration_pool_B": primary_diag["cal_clean_pool_B"],
    "m2_order_statistic_floor_pass": primary_diag["m2_order_floor_pass"],
    "decision_d12_standard": "c_T1 = 0.12 (delta_joint=0.10, tol=0.02)",
    "confirmatory_h0": "theta_D2 >= c_T1",
    "confirmatory_h1": "theta_D2 < c_T1",
    "non_rejection_interpretation": "Failing to reject H0 indicates insufficient confirmatory evidence to certify compliance; it does not prove failure or necessity of window-level calibration."
}

with open(os.path.join(MANIFEST_DIR, "colab_empirical_summary.json"), "w") as f:
    json.dump(summary_report, f, indent=2)

print("\\n" + "="*80)
print("AUDIT COMPLETE — ALL MANIFESTS PERSISTED")
print("="*80)
print(f"Summary written to: {os.path.join(MANIFEST_DIR, 'colab_empirical_summary.json')}")
'''

script_path = os.path.join(output_dir, "audit_bigflow_colab.py")
with open(script_path, "w", encoding="utf-8") as f:
    f.write(script_content)

print(f"Created script at: {script_path} ({os.path.getsize(script_path):,} bytes)")
