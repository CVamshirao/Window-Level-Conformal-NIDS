import pyarrow.parquet as pq
import pandas as pd
import glob

# Check if there are other files with WEB
for f in ['data/processed/test_canonical.parquet', 'data/processed/holdout.parquet', 'data/processed/val.parquet']:
    t = pq.read_table(f, columns=['norm_label', 'dt'])
    df = t.to_pandas()
    web = df[df['norm_label'] == 'WEB']
    if not web.empty:
        print(f"WEB in {f}: {len(web)} flows | {web['dt'].min()} to {web['dt'].max()}")

