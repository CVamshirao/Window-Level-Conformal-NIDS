import os
import hashlib
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

DATA_DIR = "data/processed"
SCHEMA_PATH = "deliverables/phase_2/manifests/PHASE_2_FINAL_FEATURE_SCHEMA.csv"
features = pd.read_csv(SCHEMA_PATH)['canonical_feature_name'].tolist()

# Load 2017
df17 = pq.read_table(os.path.join(DATA_DIR, "train_primary.parquet")).to_pandas()
df17['source_file'] = 'train_primary.parquet'
df17['group_id'] = '2017_' + df17['window_id']

# Load 2018
df18 = pq.read_table(os.path.join(DATA_DIR, "train_2018_primary.parquet")).to_pandas().iloc[:2083666].copy()
df18['source_file'] = 'train_2018_primary.parquet'
df18['dt'] = pd.to_datetime(df18['dt'])
df18['group_id'] = '2018_' + df18['day'] + '_H' + df18['dt'].dt.hour.astype(str).str.zfill(2)

df_all = pd.concat([df17, df18], ignore_index=True)
print(f"Total flows: {len(df_all):,}")
print(f"Total groups: {df_all['group_id'].nunique():,}")

# Group breakdown by class
group_class = df_all.groupby(['group_id', 'norm_label']).size().unstack(fill_value=0)
print("\nGroups summary:")
for c in ['FTP-BRUTE', 'DOS-SLOWLORIS', 'DOS-SLOWHTTPTEST', 'DOS-GOLDENEYE', 'WEB', 'BOT', 'BENIGN']:
    groups_with_c = group_class[group_class[c] > 0]
    total_c = df_all[df_all['norm_label'] == c].shape[0]
    print(f"Class {c:<18}: {len(groups_with_c):2d} groups contain this class (Total flows: {total_c:,})")
    if len(groups_with_c) <= 10:
        print(f"   Groups: {list(groups_with_c.index)}")

