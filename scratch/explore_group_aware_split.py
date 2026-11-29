import os
import hashlib
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

DATA_DIR = "data/processed"

# Load 2017 training set
p17 = os.path.join(DATA_DIR, "train_primary.parquet")
print(f"Reading {p17}...")
df17 = pq.read_table(p17).to_pandas()
print(f"2017 rows: {len(df17):,}")

# Load 2018 training set
p18 = os.path.join(DATA_DIR, "train_2018_primary.parquet")
print(f"Reading {p18} (first 2,083,666 rows)...")
df18 = pq.read_table(p18).to_pandas().iloc[:2083666].copy()
print(f"2018 rows: {len(df18):,}")

# Examine 2017 windows and labels
print("\n--- 2017 Windows & Attacks ---")
w17_summary = df17.groupby(['day', 'window_id', 'norm_label']).size().unstack(fill_value=0)
print("Total 2017 windows:", df17['window_id'].nunique())
attack_cols = [c for c in w17_summary.columns if c != 'BENIGN']
w17_summary['total_attacks'] = w17_summary[attack_cols].sum(axis=1)
print("Windows with attacks in 2017:")
print(w17_summary[w17_summary['total_attacks'] > 0][attack_cols + ['BENIGN', 'total_attacks']])

# Examine 2018 timestamps
print("\n--- 2018 Days & Timestamps ---")
print(df18.groupby(['day', 'norm_label']).size())
for day in df18['day'].unique():
    sub = df18[df18['day'] == day]
    t_min = sub['dt'].min()
    t_max = sub['dt'].max()
    print(f"Day {day}: {len(sub):,} flows, dt range: {t_min} to {t_max}")

