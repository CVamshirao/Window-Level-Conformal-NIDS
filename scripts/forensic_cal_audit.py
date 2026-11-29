#!/usr/bin/env python3
"""Forensic audit of cal.parquet to identify cal_clean_m2."""
import pyarrow.parquet as pq
import pandas as pd
import hashlib, os

CAL_PATH = 'data/processed/cal.parquet'

# The 14 clean window IDs previously defined in audit_cal_clean_m2.py
CLEAN_WIN_IDS = [
    'Friday_W19', 'Monday_W19', 'Monday_W20', 'Monday_W21', 'Monday_W22',
    'Thursday_W19', 'Thursday_W20', 'Thursday_W21', 'Tuesday_W19', 'Tuesday_W20',
    'Tuesday_W21', 'Wednesday_W21', 'Wednesday_W22', 'Wednesday_W24'
]

# SHA-256 of raw cal.parquet file
def sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

print("=" * 70)
print("FORENSIC CALIBRATION DATASET AUDIT")
print("=" * 70)

print(f"\n[1] Raw cal.parquet file:")
print(f"    Path: {os.path.abspath(CAL_PATH)}")
print(f"    Size: {os.path.getsize(CAL_PATH):,} bytes")
sha = sha256_file(CAL_PATH)
print(f"    SHA-256: {sha}")

df = pq.read_table(CAL_PATH).to_pandas()
print(f"    Total rows: {len(df):,}")
print(f"    Columns ({len(df.columns)}): {list(df.columns)[:8]} ...")

all_windows = sorted(df['window_id'].unique())
print(f"\n[2] All window_ids in cal.parquet ({len(all_windows)}):")
for w in all_windows:
    sub = df[df['window_id'] == w]
    nb = (sub['norm_label'] != 'BENIGN').sum()
    print(f"    {w}: {len(sub):,} rows | non-benign: {nb}")

print(f"\n[3] Label distribution in raw cal.parquet:")
print(f"    {df['norm_label'].value_counts().to_dict()}")

contaminated_wins = [w for w in all_windows if w not in CLEAN_WIN_IDS]
print(f"\n[4] Windows NOT in the 14-window clean set (contaminated/excluded):")
for w in contaminated_wins:
    sub = df[df['window_id'] == w]
    nb = (sub['norm_label'] != 'BENIGN').sum()
    print(f"    {w}: {len(sub):,} rows | non-benign: {nb}")
total_excluded = sum(len(df[df['window_id'] == w]) for w in contaminated_wins)
print(f"    Total rows excluded: {total_excluded:,}")

print(f"\n[5] cal_clean_m2 (filter to 14 clean windows):")
df_clean = df[df['window_id'].isin(CLEAN_WIN_IDS)].copy()
print(f"    Rows: {len(df_clean):,}  (expected: 204,453)")
lbl_dist = df_clean['norm_label'].value_counts().to_dict()
print(f"    Label distribution: {lbl_dist}")
nb_clean = int((df_clean['norm_label'] != 'BENIGN').sum())
print(f"    Non-benign count: {nb_clean}  (must be 0)")
print(f"    All BENIGN: {nb_clean == 0}")
print(f"    Clean window count: {df_clean['window_id'].nunique()}  (expected: 14)")
print(f"\n    Per-window row counts:")
for w in CLEAN_WIN_IDS:
    sub = df_clean[df_clean['window_id'] == w]
    present = w in df_clean['window_id'].values
    print(f"    {'  OK ' if present else 'MISS'} {w}: {len(sub):,} rows")

matches_expected = (len(df_clean) == 204453 and nb_clean == 0)
print(f"\n[6] VERDICT: cal_clean_m2 matches 204,453-flow specification? {matches_expected}")
print(f"    cal.parquet SHA-256 (raw file): {sha}")

print("\n" + "=" * 70)
print("FORENSIC AUDIT COMPLETE")
print("=" * 70)

