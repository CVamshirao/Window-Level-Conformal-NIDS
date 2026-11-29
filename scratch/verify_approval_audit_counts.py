import pyarrow.parquet as pq
import pandas as pd
import numpy as np

# 1. 2017 Train
p17 = pq.read_table('data/processed/train_primary.parquet', columns=['norm_label', 'class_id'])
df17 = p17.to_pandas()
print("2017 Train class breakdown:")
print(df17['norm_label'].value_counts())
print("Total 2017 train:", len(df17))

# 2. 2018 Train
p18 = pq.read_table('data/processed/train_2018_primary.parquet', columns=['norm_label', 'class_id', 'day', 'dt'])
df18 = p18.to_pandas()
print("\n2018 Train class breakdown:")
print(df18['norm_label'].value_counts())
print("Total 2018 train:", len(df18))

# 3. Afternoon benign count in 2018
cutoffs = {
    '2018-02-14': '2018-02-14 11:31:41',
    '2018-02-15': '2018-02-15 11:25:08',
    '2018-02-16': '2018-02-16 10:33:18',
    '2018-02-22': '2018-02-22 11:23:11',
    '2018-03-02': '2018-03-02 11:06:32'
}

afternoon_benign_indices = []
for day, cutoff in cutoffs.items():
    sub = df18[(df18['day'] == day) & (df18['norm_label'] == 'BENIGN') & (df18['dt'] > cutoff)]
    afternoon_benign_indices.extend(sub.index)
    print(f"Day {day} afternoon benign (> {cutoff}): {len(sub):,}")

total_afternoon_benign = len(afternoon_benign_indices)
print(f"\nTotal afternoon benign in 2018 train: {total_afternoon_benign:,}")
print(f"Remaining 2018 benign if purged: {2000000 - total_afternoon_benign:,}")
print(f"Revised 2018 train total if purged: {len(df18) - total_afternoon_benign:,}")
print(f"Combined train total if purged: {len(df17) + len(df18) - total_afternoon_benign:,}")

