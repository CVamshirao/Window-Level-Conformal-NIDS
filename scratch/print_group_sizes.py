import os
import pandas as pd
import pyarrow.parquet as pq

DATA_DIR = "data/processed"

df17 = pq.read_table(os.path.join(DATA_DIR, "train_primary.parquet"), columns=['window_id', 'norm_label']).to_pandas()
df17['group_id'] = '2017_' + df17['window_id']

df18 = pq.read_table(os.path.join(DATA_DIR, "train_2018_primary.parquet"), columns=['day', 'dt', 'norm_label']).to_pandas().iloc[:2083666].copy()
df18['dt'] = pd.to_datetime(df18['dt'])
df18['group_id'] = '2018_' + df18['day'] + '_H' + df18['dt'].dt.hour.astype(str).str.zfill(2)

df_all = pd.concat([df17[['group_id', 'norm_label']], df18[['group_id', 'norm_label']]], ignore_index=True)

for c in ['WEB', 'DOS-SLOWLORIS', 'DOS-GOLDENEYE', 'DOS-SLOWHTTPTEST', 'FTP-BRUTE', 'BOT']:
    sub = df_all[df_all['norm_label'] == c]
    print(f"\n=================== Class: {c} (Total: {len(sub):,}) ===================")
    vc = sub['group_id'].value_counts()
    for g, count in vc.items():
        print(f"  {g:<30}: {count:8,d} ({count/len(sub)*100:5.2f}%)")

