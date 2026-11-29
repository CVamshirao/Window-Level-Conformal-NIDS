import glob
import pyarrow.parquet as pq
import pandas as pd

for p in sorted(glob.glob('data/processed/*.parquet')):
    schema = pq.read_schema(p)
    cols_to_read = [c for c in ['norm_label', 'class_id', 'Label', 'Label_Category', 'day'] if c in schema.names]
    table = pq.read_table(p, columns=cols_to_read)
    df = table.to_pandas()
    print("=" * 60)
    print(f"File: {p} (Total rows: {len(df):,})")
    if 'norm_label' in df.columns:
        print(df['norm_label'].value_counts())
    elif 'Label' in df.columns:
        print(df['Label'].value_counts())
    if 'class_id' in df.columns:
        print("class_id counts:")
        print(df['class_id'].value_counts())
