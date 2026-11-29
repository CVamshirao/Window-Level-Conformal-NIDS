import pyarrow.parquet as pq
import pandas as pd
import numpy as np

# Let's inspect train_2018_primary.parquet benign rows
p18 = pq.read_table('data/processed/train_2018_primary.parquet')
print("2018 train schema columns:", p18.column_names)

# Check if there is an original row index or flow hash
df18 = p18.select(['day', 'norm_label', 'dt']).to_pandas()
ben18 = df18[df18['norm_label'] == 'BENIGN']

print("Benign flows in train_2018_primary.parquet by day:")
for d, sub in ben18.groupby('day'):
    print(f"Day {d}: {len(sub):,} flows, min={sub['dt'].min()}, max={sub['dt'].max()}")

