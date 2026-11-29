import pyarrow.parquet as pq
import pandas as pd
import numpy as np

table = pq.read_table('data/processed/train_2018_primary.parquet', columns=['day', 'norm_label', 'dt'])
df = table.to_pandas()

for day, day_df in df.groupby('day'):
    print(f"\n================ Day: {day} ================")
    ben = day_df[day_df['norm_label'] == 'BENIGN']
    att = day_df[day_df['norm_label'] != 'BENIGN']
    print(f"Benign count: {len(ben):,}")
    print(f"Benign time range: {ben['dt'].min()} to {ben['dt'].max()}")
    if not att.empty:
        for lbl, a_df in att.groupby('norm_label'):
            print(f"Attack {lbl} count: {len(a_df):,}")
            print(f"Attack {lbl} time range: {a_df['dt'].min()} to {a_df['dt'].max()}")
            # Check overlap between attack time and benign flows
            ben_during_att = ben[(ben['dt'] >= a_df['dt'].min()) & (ben['dt'] <= a_df['dt'].max())]
            print(f"Benign flows during {lbl} training time window: {len(ben_during_att):,}")
            # Check benign flows AFTER attack training time window (in the remaining 40% time window)
            ben_after_att = ben[ben['dt'] > a_df['dt'].max()]
            print(f"Benign flows AFTER {lbl} training time window (in the eval/test time range): {len(ben_after_att):,}")

