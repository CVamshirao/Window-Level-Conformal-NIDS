import pyarrow.parquet as pq
import pandas as pd
import numpy as np

p_tr = pq.read_table('data/processed/train_primary.parquet', columns=['norm_label', 'dt'])
df_tr = p_tr.to_pandas()

p_ho = pq.read_table('data/processed/holdout.parquet', columns=['norm_label', 'dt'])
df_ho = p_ho.to_pandas()

classes = ['FTP-BRUTE', 'DOS-SLOWLORIS', 'DOS-SLOWHTTPTEST', 'DOS-GOLDENEYE', 'WEB', 'BOT']

for c in classes:
    sub_tr = df_tr[df_tr['norm_label'] == c]
    sub_ho = df_ho[df_ho['norm_label'] == c]
    
    t_cutoff = sub_tr['dt'].max()
    print(f"\n========================================================")
    print(f"CLASS: {c}")
    print(f"========================================================")
    print(f"Total Train: {len(sub_tr):,} flows | {sub_tr['dt'].min()} to {sub_tr['dt'].max()}")
    print(f"Total Holdout: {len(sub_ho):,} flows | {sub_ho['dt'].min()} to {sub_ho['dt'].max()}")
    
    # Boundary minute analysis
    tr_boundary_flows = len(sub_tr[sub_tr['dt'] == t_cutoff])
    ho_boundary_flows = len(sub_ho[sub_ho['dt'] == t_cutoff])
    total_boundary_flows = tr_boundary_flows + ho_boundary_flows
    print(f"Boundary Minute: {t_cutoff}")
    print(f"  - Flows in Train at boundary minute: {tr_boundary_flows:,}")
    print(f"  - Flows in Holdout at boundary minute: {ho_boundary_flows:,}")
    print(f"  - Total flows in that single minute: {total_boundary_flows:,}")
    print(f"  - Percentage of Holdout occurring at boundary minute: {ho_boundary_flows / len(sub_ho) * 100:.2f}%")
    
    # Check holdout distribution over time
    ho_dur = (sub_ho['dt'].max() - sub_ho['dt'].min()).total_seconds() / 60.0
    print(f"Holdout duration: {ho_dur:.2f} minutes")
    print("Holdout first 5 minutes of flows:")
    first_5_mins = sub_ho['dt'].value_counts().sort_index().head(5)
    for dt, cnt in first_5_mins.items():
        print(f"    {dt}: {cnt:>5} flows")

