import os
import pyarrow.parquet as pq

data_dir = 'data/processed'
for f in sorted(os.listdir(data_dir)):
    if f.endswith('.parquet'):
        path = os.path.join(data_dir, f)
        t = pq.read_table(path)
        sz = os.path.getsize(path)
        print(f"{f:30s} {t.num_rows:>10,d} rows | {t.num_columns:>3d} cols | {sz:>12,d} bytes ({sz / (1024*1024):.2f} MB)")

