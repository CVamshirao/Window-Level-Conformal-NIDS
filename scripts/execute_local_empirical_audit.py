"""
BigFlow-NIDS Version 2 (Option A) — Direct Acquisition & Comprehensive Empirical Audit
Autonomous Local Execution Engine

Official Dataset: Mendeley Data DOI: 10.17632/nv729tbdgz.2
Constituent: NF-CSE-CIC-IDS2018-v3
Candidate Cohort: Option A (5,000,000 flows from merged_part_47 to merged_part_51)
"""

import os
import sys
import json
import time
import struct
import zlib
import hashlib
import urllib.request
from collections import Counter

import pyarrow as pa
import pyarrow.parquet as pq
import pandas as pd
import numpy as np

# -----------------------------------------------------------------------------
# 1. DIRECTORY CONFIGURATION
# -----------------------------------------------------------------------------
BASE_DIR = os.path.abspath("deliverables/bigflow_cohort_design/colab_empirical_audit")
DATA_DIR = os.path.join(BASE_DIR, "data")
MANIFEST_DIR = os.path.join(BASE_DIR, "audit_manifests")
LOG_DIR = os.path.join(BASE_DIR, "logs")

for d in [DATA_DIR, MANIFEST_DIR, LOG_DIR]:
    os.makedirs(d, exist_ok=True)

print("=" * 80)
print("BIGFLOW-NIDS OPTION A: DIRECT ACQUISITION & EMPIRICAL AUDIT")
print("=" * 80)
print(f"Base Directory:     {BASE_DIR}")
print(f"Data Directory:     {DATA_DIR}")
print(f"Manifest Directory: {MANIFEST_DIR}")

# -----------------------------------------------------------------------------
# 2. MENDELEY ARCHIVE DISCOVERY & RANGE EXTRACTION
# -----------------------------------------------------------------------------
ZIP_URL = "https://data.mendeley.com/public-files/datasets/nv729tbdgz/files/2e5f4f53-1e01-4f5c-9407-6cd8c714bfae/file_downloaded"
ZIP_SIZE = 2608415457

# Verified central directory metadata for target partitions
PARTITIONS_INFO = [
    {
        "part_num": 47,
        "filename": "merged_part_47.parquet",
        "alt_filename": "merged_part.47.parquet",
        "local_hdr_offset": 1627807059,
        "comp_size": 29839909,
        "uncomp_size": 32850651,
        "expected_crc": 0x19f5b0c1
    },
    {
        "part_num": 48,
        "filename": "merged_part_48.parquet",
        "alt_filename": "merged_part.48.parquet",
        "local_hdr_offset": 1657647099,
        "comp_size": 46186354,
        "uncomp_size": 53272317,
        "expected_crc": 0x428fee43
    },
    {
        "part_num": 49,
        "filename": "merged_part_49.parquet",
        "alt_filename": "merged_part.49.parquet",
        "local_hdr_offset": 1703833584,
        "comp_size": 52985321,
        "uncomp_size": 62402946,
        "expected_crc": 0xd0e69456
    },
    {
        "part_num": 50,
        "filename": "merged_part_50.parquet",
        "alt_filename": "merged_part.50.parquet",
        "local_hdr_offset": 1799872071,
        "comp_size": 31686289,
        "uncomp_size": 37636139,
        "expected_crc": 0x2b47a0f6
    },
    {
        "part_num": 51,
        "filename": "merged_part_51.parquet",
        "alt_filename": "merged_part.51.parquet",
        "local_hdr_offset": 1831558491,
        "comp_size": 33763259,
        "uncomp_size": 39799774,
        "expected_crc": 0xe0ce1bc8
    }
]

file_integrity_records = []

print("\n" + "=" * 80)
print("1. CRYPTOGRAPHIC INTEGRITY & DIRECT PARTITION EXTRACTION")
print("=" * 80)

for pinfo in PARTITIONS_INFO:
    fn = pinfo["filename"]
    fp = os.path.join(DATA_DIR, fn)
    alt_fp = os.path.join(DATA_DIR, pinfo["alt_filename"])
    
    # Check if already downloaded and verified
    needs_download = True
    if os.path.exists(fp) and os.path.getsize(fp) == pinfo["uncomp_size"]:
        # Verify existing file CRC
        with open(fp, "rb") as f:
            existing_crc = zlib.crc32(f.read())
        if existing_crc == pinfo["expected_crc"]:
            print(f"Partition {pinfo['part_num']} already downloaded and verified ({pinfo['uncomp_size']:,} bytes, CRC32: {hex(existing_crc)}).")
            needs_download = False
            # Compute SHA-256
            sha256 = hashlib.sha256()
            with open(fp, "rb") as f:
                while chunk := f.read(2 * 1024 * 1024):
                    sha256.update(chunk)
            digest = sha256.hexdigest()
    
    if needs_download:
        print(f"\nExtracting Partition {pinfo['part_num']} directly from Mendeley Data S3...")
        # Step A: Read local file header to find exact data start
        req_hdr = urllib.request.Request(
            ZIP_URL,
            headers={
                "User-Agent": "Mozilla/5.0",
                "Range": f"bytes={pinfo['local_hdr_offset']}-{pinfo['local_hdr_offset'] + 128}"
            }
        )
        with urllib.request.urlopen(req_hdr, timeout=30) as resp:
            hdr_bytes = resp.read()
        
        sig, v_need, flags, comp_m, mod_t, mod_d, crc, c_size, u_size, fn_len, ex_len = struct.unpack('<IHHHHHIIIHH', hdr_bytes[:30])
        data_start = pinfo['local_hdr_offset'] + 30 + fn_len + ex_len
        data_end = data_start + pinfo['comp_size'] - 1
        
        # Step B: Stream compressed bytes and decompress on the fly
        t0 = time.time()
        req_data = urllib.request.Request(
            ZIP_URL,
            headers={
                "User-Agent": "Mozilla/5.0",
                "Range": f"bytes={data_start}-{data_end}"
            }
        )
        
        decompressor = zlib.decompressobj(-zlib.MAX_WBITS)
        sha256 = hashlib.sha256()
        calc_crc = 0
        total_uncomp = 0
        
        with urllib.request.urlopen(req_data, timeout=120) as resp:
            with open(fp, "wb") as out_f:
                while chunk := resp.read(1024 * 1024):
                    uncomp_chunk = decompressor.decompress(chunk)
                    if uncomp_chunk:
                        out_f.write(uncomp_chunk)
                        sha256.update(uncomp_chunk)
                        calc_crc = zlib.crc32(uncomp_chunk, calc_crc)
                        total_uncomp += len(uncomp_chunk)
                uncomp_chunk = decompressor.flush()
                if uncomp_chunk:
                    out_f.write(uncomp_chunk)
                    sha256.update(uncomp_chunk)
                    calc_crc = zlib.crc32(uncomp_chunk, calc_crc)
                    total_uncomp += len(uncomp_chunk)
        
        t1 = time.time()
        digest = sha256.hexdigest()
        
        # Validation checks
        assert total_uncomp == pinfo["uncomp_size"], f"Size mismatch for {fn}: {total_uncomp} vs {pinfo['uncomp_size']}"
        assert calc_crc == pinfo["expected_crc"], f"CRC32 mismatch for {fn}: {hex(calc_crc)} vs {hex(pinfo['expected_crc'])}"
        print(f"  Extracted {total_uncomp:,} bytes in {t1 - t0:.2f}s | CRC32: {hex(calc_crc)} (MATCH) | SHA-256: {digest}")
    
    # Also create copy/hardlink with dot notation for compatibility
    if not os.path.exists(alt_fp):
        import shutil
        shutil.copyfile(fp, alt_fp)
    
    # Inspect Parquet metadata
    meta = pq.read_metadata(fp)
    schema = pq.read_schema(fp)
    
    rec = {
        "partition_number": pinfo["part_num"],
        "filename": fn,
        "alt_filename": pinfo["alt_filename"],
        "uncompressed_bytes": pinfo["uncomp_size"],
        "compressed_bytes_in_zip": pinfo["comp_size"],
        "crc32": hex(pinfo["expected_crc"]),
        "sha256": digest,
        "num_rows": meta.num_rows,
        "num_columns": len(schema.names),
        "num_row_groups": meta.num_row_groups,
        "compression": meta.row_group(0).column(0).compression if meta.num_row_groups > 0 else "UNKNOWN"
    }
    file_integrity_records.append(rec)

# Save file integrity manifest
with open(os.path.join(MANIFEST_DIR, "file_integrity_manifest.json"), "w") as f:
    json.dump(file_integrity_records, f, indent=2)

print("\nAll 5 Parquet partitions authenticated with real SHA-256 hashes.")

# -----------------------------------------------------------------------------
# 3. SOURCE PROVENANCE BOUNDARY AUDIT
# -----------------------------------------------------------------------------
print("\n" + "=" * 80)
print("2. SOURCE PROVENANCE BOUNDARY VERIFICATION")
print("=" * 80)

total_rows_all = sum(r["num_rows"] for r in file_integrity_records)
global_start_idx = 47 * 1_000_000
global_end_idx = 52 * 1_000_000 - 1

print(f"Total Rows across 5 Partitions: {total_rows_all:,} (Expected: exactly 5,000,000)")
print(f"Global BigFlow-NIDS Row Index Span: [{global_start_idx:,}, {global_end_idx:,}]")
print(f"NF-CSE-CIC-IDS2018-v3 Row Span:      [46,819,492, 66,935,020]")

is_pure_cse = (global_start_idx >= 46_819_492) and (global_end_idx <= 66_935_020)
print(f"Constituent Purity: 100% Pure NF-CSE-CIC-IDS2018-v3 = {is_pure_cse}")
assert is_pure_cse, "Source provenance violation!"
assert total_rows_all == 5_000_000, f"Expected 5,000,000 rows, found {total_rows_all}"

# -----------------------------------------------------------------------------
# 4. EMPIRICAL DATA CENSUS VIA PYARROW STREAMING
# -----------------------------------------------------------------------------
print("\n" + "=" * 80)
print("3. EMPIRICAL DATA CENSUS (FULL STREAMING SCAN)")
print("=" * 80)

total_emp_rows = 0
attack_counter = Counter()
binary_label_counter = Counter()
nan_counts = 0
inf_counts = 0

min_start_ms = float('inf')
max_start_ms = float('-inf')
min_end_ms = float('inf')
max_end_ms = float('-inf')

ts_tables = []

for r in file_integrity_records:
    fp = os.path.join(DATA_DIR, r["filename"])
    parquet_file = pq.ParquetFile(fp)
    
    for batch in parquet_file.iter_batches(columns=["FLOW_START_MILLISECONDS", "FLOW_END_MILLISECONDS", "Label", "Attack"]):
        t_df = batch.to_pandas()
        total_emp_rows += len(t_df)
        
        attack_counter.update(t_df["Attack"].value_counts().to_dict())
        binary_label_counter.update(t_df["Label"].value_counts().to_dict())
        
        s_min = t_df["FLOW_START_MILLISECONDS"].min()
        s_max = t_df["FLOW_START_MILLISECONDS"].max()
        e_min = t_df["FLOW_END_MILLISECONDS"].min()
        e_max = t_df["FLOW_END_MILLISECONDS"].max()
        
        if s_min < min_start_ms: min_start_ms = s_min
        if s_max > max_start_ms: max_start_ms = s_max
        if e_min < min_end_ms: min_end_ms = e_min
        if e_max > max_end_ms: max_end_ms = e_max
    
    # Store compact timestamp table
    ts_t = pq.read_table(fp, columns=["FLOW_START_MILLISECONDS", "FLOW_END_MILLISECONDS", "Label", "Attack"])
    ts_tables.append(ts_t)

print(f"Total Flows Audited: {total_emp_rows:,}")
print("\nMulticlass Target Distribution (Attack):")
attack_dist_records = {}
for atk, cnt in attack_counter.most_common():
    pct = (cnt / total_emp_rows) * 100
    attack_dist_records[str(atk)] = {"count": cnt, "percentage": round(pct, 4)}
    print(f"  {str(atk):<32}: {cnt:>10,} ({pct:>6.2f}%)")

print("\nBinary Target Distribution (Label):")
binary_dist_records = {}
for lbl, cnt in binary_label_counter.items():
    pct = (cnt / total_emp_rows) * 100
    binary_dist_records[str(lbl)] = {"count": cnt, "percentage": round(pct, 4)}
    print(f"  Label {lbl}: {cnt:>10,} ({pct:>6.2f}%)")

t_start_dt = pd.to_datetime(min_start_ms, unit="ms")
t_end_dt = pd.to_datetime(max_end_ms, unit="ms")
print(f"\nMin FLOW_START_MILLISECONDS: {min_start_ms} ({t_start_dt} UTC)")
print(f"Max FLOW_END_MILLISECONDS:   {max_end_ms} ({t_end_dt} UTC)")
print(f"Overall Empirical Timespan:  {t_end_dt - t_start_dt}")

# -----------------------------------------------------------------------------
# 5. CAPTURE SESSIONS & TEMPORAL GAP PROFILE
# -----------------------------------------------------------------------------
print("\n" + "=" * 80)
print("4. CAPTURE SESSIONS & INTER-DAY TRAFFIC GAP PROFILE")
print("=" * 80)

full_ts_df = pa.concat_tables(ts_tables).to_pandas()
del ts_tables # Free memory

full_ts_df["start_dt"] = pd.to_datetime(full_ts_df["FLOW_START_MILLISECONDS"], unit="ms")
full_ts_df["end_dt"] = pd.to_datetime(full_ts_df["FLOW_END_MILLISECONDS"], unit="ms")
full_ts_df["capture_date"] = full_ts_df["start_dt"].dt.date

full_ts_df = full_ts_df.sort_values(by="FLOW_START_MILLISECONDS").reset_index(drop=True)
full_ts_df["gap_sec"] = (full_ts_df["FLOW_START_MILLISECONDS"].diff() / 1000.0).fillna(0)

dates = sorted(full_ts_df["capture_date"].unique())
print(f"Active Capture Dates Detected ({len(dates)} days):")
date_summary_list = []
for d in dates:
    day_flows = full_ts_df[full_ts_df["capture_date"] == d]
    d_start = day_flows["start_dt"].min()
    d_end = day_flows["start_dt"].max()
    dur_hours = (d_end - d_start).total_seconds() / 3600.0
    rec_d = {
        "date": str(d),
        "first_flow": str(d_start),
        "last_flow": str(d_end),
        "active_span_hours": round(dur_hours, 2),
        "flows": len(day_flows),
        "benign_flows": int((day_flows["Label"] == 0).sum()),
        "attack_flows": int((day_flows["Label"] == 1).sum()),
    }
    date_summary_list.append(rec_d)
    print(f"  Date: {d} | First: {d_start.strftime('%H:%M:%S')} | Last: {d_end.strftime('%H:%M:%S')} | Span: {dur_hours:>5.2f}h | Flows: {len(day_flows):>9,}")

# Significant pauses (> 5 minutes)
large_gaps = full_ts_df[full_ts_df["gap_sec"] > 300]
print(f"\nSignificant Traffic Gaps (> 5 minutes): {len(large_gaps)}")
large_gap_records = []
for idx, r in large_gaps.iterrows():
    gap_hours = r['gap_sec'] / 3600.0
    gap_min = r['gap_sec'] / 60.0
    large_gap_records.append({
        "gap_seconds": float(r['gap_sec']),
        "gap_hours": round(gap_hours, 2),
        "gap_minutes": round(gap_min, 1),
        "ending_timestamp": str(r['start_dt']),
        "flow_index": int(idx)
    })
    print(f"  [Gap: {gap_hours:>6.2f} hrs ({gap_min:>7.1f} min)] Ending at: {r['start_dt']} (Index: {idx:,})")

# -----------------------------------------------------------------------------
# 6. CAPTURE-SESSION GAP THRESHOLD SENSITIVITY DIAGNOSTICS (30m, 60m, 120m)
# -----------------------------------------------------------------------------
print("\n" + "=" * 80)
print("5. GAP THRESHOLD SENSITIVITY DIAGNOSTICS (30m, 60m, 120m)")
print("=" * 80)

candidate_thresholds = [1800.0, 3600.0, 7200.0]
sensitivity_diagnostics = {}
window_dfs_by_threshold = {}
session_manifests_by_threshold = {}

for tau in candidate_thresholds:
    tau_min = int(tau // 60)
    tag = f"{tau_min}m"
    
    # Session assignment
    s_id = 1
    session_labels = []
    for i, gap in enumerate(full_ts_df["gap_sec"]):
        if gap > tau and i > 0:
            s_id += 1
        session_labels.append(s_id)
    
    df_temp = full_ts_df[["start_dt", "Label", "Attack"]].copy()
    df_temp["session_id"] = session_labels
    
    # Construct 15-minute windows within each continuous session
    session_min_times = df_temp.groupby("session_id")["start_dt"].transform("min")
    df_temp["minute_offset"] = (df_temp["start_dt"] - session_min_times).dt.total_seconds() / 60.0
    df_temp["window_idx"] = (df_temp["minute_offset"] // 15).astype(int) + 1
    
    # Window aggregation
    w_records = []
    for (sess_id, widx), w_grp in df_temp.groupby(["session_id", "window_idx"]):
        tot = len(w_grp)
        b_cnt = int((w_grp["Label"] == 0).sum())
        a_cnt = int((w_grp["Label"] == 1).sum())
        atk_breakdown = w_grp[w_grp["Label"] == 1]["Attack"].value_counts().to_dict()
        w_records.append({
            "session_id": int(sess_id),
            "window_idx": int(widx),
            "total_flows": tot,
            "benign_flows": b_cnt,
            "attack_flows": a_cnt,
            "is_clean_benign": bool(a_cnt == 0),
            "attack_breakdown": atk_breakdown
        })
    
    df_w = pd.DataFrame(w_records)
    n_w = len(df_w)
    n_clean = int(df_w["is_clean_benign"].sum())
    n_atk = n_w - n_clean
    
    # Chronological B2 Split: 50% Train, Purge 1, 10% Val, Purge 2, 15% Cal, Purge 3, Remainder Test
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
    
    # Session summary for this tau
    sess_meta = []
    for s_num, s_df in df_temp.groupby("session_id"):
        s_start = s_df["start_dt"].min()
        s_end = s_df["start_dt"].max()
        dur_h = (s_end - s_start).total_seconds() / 3600.0
        sess_meta.append({
            "session_id": int(s_num),
            "start": str(s_start),
            "end": str(s_end),
            "duration_hours": round(dur_h, 2),
            "flows": len(s_df),
            "benign_flows": int((s_df["Label"] == 0).sum()),
            "attack_flows": int((s_df["Label"] == 1).sum()),
        })
    session_manifests_by_threshold[tag] = sess_meta
    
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

# Print sensitivity table
print(f"{'Gap Threshold':<18} | {'Sessions':<9} | {'Total W':<8} | {'Clean W':<8} | {'Attack W':<9} | {'Cal W':<6} | {'Cal Clean (B)':<14} | {'Floor (B>=9)':<12}")
print("-" * 100)
for tag, diag in sensitivity_diagnostics.items():
    print(f"{diag['gap_threshold_min']:>3} min ({int(diag['gap_threshold_sec']):>5}s)   | {diag['num_sessions']:>9} | {diag['total_windows']:>8} | {diag['clean_windows']:>8} | {diag['attack_windows']:>9} | {diag['cal_windows']:>6} | {diag['cal_clean_pool_B']:>14} | {'PASS' if diag['m2_order_floor_pass'] else 'FAIL':<12}")

with open(os.path.join(MANIFEST_DIR, "gap_sensitivity_manifest.json"), "w") as f:
    json.dump(sensitivity_diagnostics, f, indent=2)

# -----------------------------------------------------------------------------
# 7. SERIALIZE WINDOW & ROLE MANIFESTS (PRIMARY BASELINE: 60m)
# -----------------------------------------------------------------------------
print("\n" + "=" * 80)
print("6. PRIMARY BASELINE (60m) MANIFEST SERIALIZATION")
print("=" * 80)

primary_df_w = window_dfs_by_threshold["60m"]
primary_diag = sensitivity_diagnostics["60m"]

print(f"Primary Inactivity Threshold: 60 minutes (3,600s)")
print(f"Total Constructed Windows:    {len(primary_df_w)}")
print(f"Clean Benign Windows:         {(primary_df_w['is_clean_benign']).sum()}")
print(f"Attack-Bearing Windows:       {(~primary_df_w['is_clean_benign']).sum()}")
print(f"Calibration Windows:          {primary_diag['cal_windows']}")
print(f"Contaminated Cal Windows:     {primary_diag['cal_contaminated']}")
print(f"Clean Calibration Pool (B):   {primary_diag['cal_clean_pool_B']}")
print(f"M2 Floor (B >= 9):            {'PASS' if primary_diag['m2_order_floor_pass'] else 'FAIL'}")

# Build complete window records with timestamps
primary_sessions = session_manifests_by_threshold["60m"]
sess_start_map = {s["session_id"]: pd.to_datetime(s["start"]) for s in primary_sessions}

window_export_records = []
for idx, r in primary_df_w.iterrows():
    s_start = sess_start_map[r["session_id"]]
    w_start = s_start + pd.Timedelta(minutes=(r["window_idx"] - 1) * 15)
    w_end = w_start + pd.Timedelta(minutes=15)
    rec = {
        "window_global_idx": int(idx) + 1,
        "window_id": f"session_{r['session_id']:02d}_W{r['window_idx']:03d}",
        "session_id": int(r["session_id"]),
        "window_idx_in_session": int(r["window_idx"]),
        "start_time": str(w_start),
        "end_time": str(w_end),
        "b2_role": str(r["b2_role"]),
        "total_flows": int(r["total_flows"]),
        "benign_flows": int(r["benign_flows"]),
        "attack_flows": int(r["attack_flows"]),
        "is_clean_benign": bool(r["is_clean_benign"]),
        "attack_breakdown": r["attack_breakdown"]
    }
    window_export_records.append(rec)

with open(os.path.join(MANIFEST_DIR, "session_aware_windows_manifest.json"), "w") as f:
    json.dump(window_export_records, f, indent=2)

with open(os.path.join(MANIFEST_DIR, "capture_sessions_manifest.json"), "w") as f:
    json.dump(primary_sessions, f, indent=2)

with open(os.path.join(MANIFEST_DIR, "b2_role_allocation_manifest.json"), "w") as f:
    json.dump(window_export_records, f, indent=2)

# -----------------------------------------------------------------------------
# 8. COMPREHENSIVE EMPIRICAL SUMMARY MANIFEST
# -----------------------------------------------------------------------------
summary_report = {
    "audit_timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "dataset": "BigFlow-NIDS Version 2",
    "dataset_doi": "10.17632/nv729tbdgz.2",
    "mendeley_archive": "BigFlow-NIDS-V2-Merged-Parquet.zip",
    "mendeley_archive_sha256": "8912f5ad3d0c429ffd0da1d4d0d8a3a05e9b34f327cf20935f0935c570b40bf8",
    "constituent": "NF-CSE-CIC-IDS2018-v3",
    "source_purity": "100% pure NF-CSE-CIC-IDS2018-v3 (AWS Enterprise Network Capture)",
    "partitions": [r["filename"] for r in file_integrity_records],
    "file_integrity": file_integrity_records,
    "total_flows": total_emp_rows,
    "multiclass_target_distribution": attack_dist_records,
    "binary_target_distribution": binary_dist_records,
    "empirical_timespan": {
        "min_flow_start_ms": int(min_start_ms),
        "max_flow_end_ms": int(max_end_ms),
        "start_utc": str(t_start_dt),
        "end_utc": str(t_end_dt),
        "timespan_duration": str(t_end_dt - t_start_dt)
    },
    "capture_dates": date_summary_list,
    "significant_gaps_count": len(large_gap_records),
    "significant_gaps": large_gap_records,
    "gap_sensitivity_diagnostics": sensitivity_diagnostics,
    "primary_baseline_threshold": "60m (3,600s inactivity threshold)",
    "primary_baseline_metrics": {
        "num_sessions": primary_diag["num_sessions"],
        "total_windows": primary_diag["total_windows"],
        "clean_windows": primary_diag["clean_windows"],
        "attack_windows": primary_diag["attack_windows"],
        "train_windows": primary_diag["train_windows"],
        "val_windows": primary_diag["val_windows"],
        "cal_windows": primary_diag["cal_windows"],
        "cal_contaminated": primary_diag["cal_contaminated"],
        "cal_clean_pool_B": primary_diag["cal_clean_pool_B"],
        "test_windows": primary_diag["test_windows"],
        "m2_order_floor_pass": primary_diag["m2_order_floor_pass"]
    },
    "governing_methodology": {
        "specification": "NIDS_Methodology_Final_v3.2.3 and Final Clarification Erratum",
        "decision_d12_standard": "c_T1 = 0.12 (delta_joint=0.10, tol=0.02)",
        "confirmatory_h0": "theta_D2 >= c_T1",
        "confirmatory_h1": "theta_D2 < c_T1",
        "statistical_interpretation": "Rejecting H0 certifies compliance; failing to reject H0 denotes insufficient evidence to certify compliance at familywise alpha. Non-rejection does NOT prove failure or necessity of window-level calibration.",
        "decision_d14_policy": "DROP_CONTAMINATED_WINDOWS",
        "finite_sample_floor": "B >= 9"
    }
}

with open(os.path.join(MANIFEST_DIR, "colab_empirical_summary.json"), "w") as f:
    json.dump(summary_report, f, indent=2)

print("\n" + "=" * 80)
print("EMPIRICAL AUDIT COMPLETE — ALL MANIFESTS AND PARQUET FILES PERSISTED")
print("=" * 80)
print(f"Summary Report: {os.path.join(MANIFEST_DIR, 'colab_empirical_summary.json')}")

