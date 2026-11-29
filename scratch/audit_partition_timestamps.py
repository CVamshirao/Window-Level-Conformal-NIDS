import pyarrow.parquet as pq
import pandas as pd
import numpy as np

files = {
    '2017_train': 'data/processed/train_primary.parquet',
    '2017_val': 'data/processed/val.parquet',
    '2017_cal': 'data/processed/cal.parquet',
    '2017_holdout': 'data/processed/holdout.parquet',
    '2017_test': 'data/processed/test.parquet',
    '2018_train': 'data/processed/train_2018_primary.parquet'
}

records = []
for fname, path in files.items():
    print(f"Reading {fname}...")
    t = pq.read_table(path, columns=['norm_label', 'class_id', 'day', 'dt'])
    df = t.to_pandas()
    for (lbl, cid, day), sub in df.groupby(['norm_label', 'class_id', 'day']):
        records.append({
            'dataset_partition': fname,
            'norm_label': lbl,
            'class_id': cid,
            'day': str(day),
            'count': len(sub),
            'ts_min': str(sub['dt'].min()),
            'ts_max': str(sub['dt'].max())
        })

res = pd.DataFrame(records)
res.to_csv('scratch/parquet_timestamps_audit.csv', index=False)
print("Saved to scratch/parquet_timestamps_audit.csv")
print(res.to_string())

