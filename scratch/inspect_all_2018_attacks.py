import pyarrow.parquet as pq
import pandas as pd
import glob
import os

print("=== CHECKING CANONICAL AND CANDIDATES ===")
# Check test_canonical.parquet
if os.path.exists('data/processed/test_canonical.parquet'):
    t_test = pq.read_table('data/processed/test_canonical.parquet', columns=['norm_label', 'dt', 'day'])
    df_test = t_test.to_pandas()
    print("\n--- test_canonical.parquet ---")
    for lbl, sub in df_test[df_test['norm_label'] != 'BENIGN'].groupby('norm_label'):
        print(f"{lbl:<18}: {len(sub):>7} flows | {sub['dt'].min()} to {sub['dt'].max()}")

# Check train_2018_primary.parquet
if os.path.exists('data/processed/train_2018_primary.parquet'):
    t_tr18 = pq.read_table('data/processed/train_2018_primary.parquet', columns=['norm_label', 'dt', 'day'])
    df_tr18 = t_tr18.to_pandas()
    print("\n--- train_2018_primary.parquet ---")
    for lbl, sub in df_tr18[df_tr18['norm_label'] != 'BENIGN'].groupby('norm_label'):
        print(f"{lbl:<18}: {len(sub):>7} flows | {sub['dt'].min()} to {sub['dt'].max()}")

# Check raw 2018 files or wherever raw candidate pools are
for ptn in ['data/processed/*2018*.parquet', 'data/raw/*2018*.parquet', 'data/*2018*.parquet']:
    matches = glob.glob(ptn)
    if matches:
        print(f"\nMatches for {ptn}: {matches}")

