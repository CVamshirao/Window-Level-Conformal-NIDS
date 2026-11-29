import pyarrow.parquet as pq
import pandas as pd
import numpy as np

meta = pq.read_metadata('data/processed/test.parquet')
print("Test parquet metadata:")
print("Num rows:", meta.num_rows)
print("Num columns:", meta.num_columns)
print("Schema names:", meta.schema.names)

table = pq.read_table('data/processed/test.parquet', columns=['norm_label', 'class_id', 'day', 'dt', 'Destination Port', 'Protocol'])
df = table.to_pandas()
print("\nUnique norm_label counts in test.parquet:")
print(df['norm_label'].value_counts())
print("\nUnique class_id counts in test.parquet:")
print(df['class_id'].value_counts())
print("\nUnique days:")
print(df['day'].value_counts())
print("\nTimestamps range per day:")
for d, sub in df.groupby('day'):
    print(f"Day {d}: min={sub['dt'].min()}, max={sub['dt'].max()}, count={len(sub)}")

