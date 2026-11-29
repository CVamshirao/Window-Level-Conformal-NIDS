import pyarrow.parquet as pq
import pandas as pd
import numpy as np

p18 = pq.read_table('data/processed/train_2018_primary.parquet', columns=['norm_label', 'class_id', 'day', 'dt'])
df18 = p18.to_pandas()

# Define attack cutoffs
cutoffs = {
    '2018-02-14': pd.Timestamp('2018-02-14 11:31:41'),
    '2018-02-15': pd.Timestamp('2018-02-15 11:25:08'),
    '2018-02-16': pd.Timestamp('2018-02-16 10:33:18'),
    '2018-02-22': pd.Timestamp('2018-02-22 11:23:11'),
    '2018-03-02': pd.Timestamp('2018-03-02 11:06:32')
}

ben = df18[df18['norm_label'] == 'BENIGN']
print("=== AFTERNOON BENIGN FLOWS IN train_2018_primary.parquet ===")
total_after = 0
for d, cutoff in cutoffs.items():
    sub = ben[(ben['day'] == d) & (ben['dt'] > cutoff)]
    total_after += len(sub)
    print(f"Day {d} (Cutoff: {cutoff}): {len(sub):>6} flows | min={sub['dt'].min()} to max={sub['dt'].max()}")

print(f"\nTotal Afternoon Benign Flows: {total_after:,}")

