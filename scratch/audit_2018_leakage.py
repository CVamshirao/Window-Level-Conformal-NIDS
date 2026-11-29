import pyarrow.parquet as pq
import pandas as pd

table = pq.read_table('data/processed/train_2018_primary.parquet', columns=['day', 'norm_label', 'dt'])
df = table.to_pandas()

benign = df[df['norm_label'] == 'BENIGN']
print('2018 Benign timestamp ranges by day:')
for d, sub in benign.groupby('day'):
    print(f"Day {d}: min={sub['dt'].min()}, max={sub['dt'].max()}, count={len(sub)}")

attacks = df[df['norm_label'] != 'BENIGN']
print('\n2018 Attack timestamp ranges by day:')
for (d, lbl), sub in attacks.groupby(['day', 'norm_label']):
    print(f"Day {d} | {lbl}: min={sub['dt'].min()}, max={sub['dt'].max()}, count={len(sub)}")

