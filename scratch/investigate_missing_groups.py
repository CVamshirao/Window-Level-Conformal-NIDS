import os
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

DATA_DIR = 'data/processed'
df17 = pq.read_table(os.path.join(DATA_DIR, 'train_primary.parquet')).to_pandas()
df17['group_id'] = '2017_' + df17['window_id']
df18 = pq.read_table(os.path.join(DATA_DIR, 'train_2018_primary.parquet')).to_pandas().iloc[:2083666].copy()
df18['dt'] = pd.to_datetime(df18['dt'])
df18['group_id'] = '2018_' + df18['day'] + '_H' + df18['dt'].dt.hour.astype(str).str.zfill(2)

df_all = pd.concat([df17, df18], ignore_index=True)
val_groups = [
    '2017_Wednesday_W07', '2017_Wednesday_W11', '2017_Wednesday_W06',
    '2017_Thursday_W04', '2017_Tuesday_W04', '2017_Tuesday_W05',
    '2018_2018-03-02_H10', '2017_Friday_W07', '2017_Monday_W04', '2017_Monday_W05'
]

train_pool = df_all[~df_all['group_id'].isin(val_groups)]
val_pool = df_all[df_all['group_id'].isin(val_groups)]

print(f"Total groups in df_all: {df_all['group_id'].nunique()}")
print(f"Val groups in val_pool: {val_pool['group_id'].nunique()}")
print(f"Train groups in train_pool: {train_pool['group_id'].nunique()}")

# Let us check the sampling with seed 2026:
TRAIN_QUOTA = {'BENIGN': 400000, 'FTP-BRUTE': 25000, 'BOT': 25000, 'DOS-SLOWHTTPTEST': 20000, 'DOS-GOLDENEYE': 15000, 'DOS-SLOWLORIS': 8000, 'WEB': 1500}
rng = np.random.RandomState(2026)
train_indices = []
for lbl, count in TRAIN_QUOTA.items():
    sub = train_pool[train_pool['norm_label'] == lbl].index.to_numpy()
    sel = rng.choice(sub, size=count, replace=False)
    train_indices.extend(sel)

train_sampled = train_pool.loc[train_indices]
print(f"Groups in train_sampled: {train_sampled['group_id'].nunique()}")

all_train_groups = set(train_pool['group_id'].unique())
sampled_train_groups = set(train_sampled['group_id'].unique())
missing = all_train_groups - sampled_train_groups
print(f"Missing groups count: {len(missing)}")
for g in sorted(missing):
    g_df = train_pool[train_pool['group_id'] == g]
    print(f"Missing group: {g}, row count: {len(g_df)}, class counts: {g_df['norm_label'].value_counts().to_dict()}")

