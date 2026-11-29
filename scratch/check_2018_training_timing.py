import pyarrow.parquet as pq
import pandas as pd
import numpy as np

p18 = pq.read_table('data/processed/train_2018_primary.parquet', columns=['norm_label', 'class_id', 'day', 'dt'])
df18 = p18.to_pandas()

print("=== 2018 TRAINING ATTACKS IN train_2018_primary.parquet ===")
for lbl, sub in df18[df18['norm_label'] != 'BENIGN'].groupby('norm_label'):
    t_min = sub['dt'].min()
    t_max = sub['dt'].max()
    dur_sec = (t_max - t_min).total_seconds()
    cnt = len(sub)
    rate = cnt / max(1, dur_sec)
    print(f"{lbl:<18}: {cnt:>7} flows | {t_min} to {t_max} | Duration: {dur_sec/60:.2f} min | Rate: {rate:.2f} flows/sec")

print("\n=== 2018 TRAINING BENIGN IN train_2018_primary.parquet ===")
for d, sub in df18[df18['norm_label'] == 'BENIGN'].groupby('day'):
    t_min = sub['dt'].min()
    t_max = sub['dt'].max()
    cnt = len(sub)
    print(f"Day {d}: {cnt:>7} flows | {t_min} to {t_max}")

