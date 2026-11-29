import pyarrow.parquet as pq
import pandas as pd
import numpy as np

# Read train_primary.parquet and holdout.parquet
p_tr = pq.read_table('data/processed/train_primary.parquet', columns=['norm_label', 'class_id', 'dt', 'day'])
df_tr = p_tr.to_pandas()

p_ho = pq.read_table('data/processed/holdout.parquet', columns=['norm_label', 'class_id', 'dt', 'day'])
df_ho = p_ho.to_pandas()

print("=== 2017 ATTACK TIMESTAMPS: TRAIN vs HOLDOUT ===")
classes = [
    ('FTP-PATATOR', 1),
    ('DOS-SLOWLORIS', 2),
    ('DOS-SLOWHTTPTEST', 3),
    ('DOS-GOLDENEYE', 4),
    ('WEB-ATTACKS', 5),
    ('BOT', 6)
]

# Let's inspect the norm_label names present
print("Unique train labels:", df_tr['norm_label'].unique())
print("Unique holdout labels:", df_ho['norm_label'].unique())

for lbl in df_tr['norm_label'].unique():
    if lbl == 'BENIGN':
        continue
    sub_tr = df_tr[df_tr['norm_label'] == lbl]
    sub_ho = df_ho[df_ho['norm_label'] == lbl]
    
    cnt_tr = len(sub_tr)
    min_tr = sub_tr['dt'].min()
    max_tr = sub_tr['dt'].max()
    
    cnt_ho = len(sub_ho)
    min_ho = sub_ho['dt'].min() if not sub_ho.empty else None
    max_ho = sub_ho['dt'].max() if not sub_ho.empty else None
    
    # Calculate physical gap
    if max_tr and min_ho:
        gap_sec = (min_ho - max_tr).total_seconds()
        gap_min = gap_sec / 60.0
    else:
        gap_sec = None
        gap_min = None
        
    print(f"\n--- Class: {lbl} ---")
    print(f"  Train  : {cnt_tr:>6} flows | {min_tr} to {max_tr}")
    print(f"  Holdout: {cnt_ho:>6} flows | {min_ho} to {max_ho}")
    print(f"  Gap    : {gap_sec} seconds ({gap_min:.2f} minutes)")
    
    # Check boundary overlap
    if max_tr == min_ho:
        flows_at_boundary_tr = len(sub_tr[sub_tr['dt'] == max_tr])
        flows_at_boundary_ho = len(sub_ho[sub_ho['dt'] == min_ho])
        print(f"  * CONTIGUOUS BOUNDARY at {max_tr}: {flows_at_boundary_tr} in train, {flows_at_boundary_ho} in holdout")
    elif min_ho and min_ho < max_tr:
        print(f"  * WARNING: Inversion! min_ho {min_ho} < max_tr {max_tr}")

