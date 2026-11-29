import pyarrow.parquet as pq
import pandas as pd

print("=== LOCAL VERIFICATION OF COMBINED TRAINING CORPUS ===")
p17 = pq.read_table('data/processed/train_primary.parquet')
print(f"2017 Train Primary: {p17.num_rows:,} rows x {p17.num_columns} columns")

p18 = pq.read_table('data/processed/train_2018_primary.parquet')
print(f"2018 Train Primary: {p18.num_rows:,} rows x {p18.num_columns} columns")

# Check rows where dt <= attack cutoffs in 2018 (morning training window)
cutoffs = {
    '2018-02-14': pd.Timestamp('2018-02-14 11:31:41'),
    '2018-02-15': pd.Timestamp('2018-02-15 11:25:08'),
    '2018-02-16': pd.Timestamp('2018-02-16 10:33:18'),
    '2018-02-22': pd.Timestamp('2018-02-22 11:23:11'),
    '2018-03-02': pd.Timestamp('2018-03-02 11:06:32')
}

df18 = p18.select(['day', 'dt', 'norm_label']).to_pandas()
ben = df18[df18['norm_label'] == 'BENIGN']
att = df18[df18['norm_label'] != 'BENIGN']

# Calculate morning benign
morning_benign = 0
for d, cutoff in cutoffs.items():
    sub = ben[(ben['day'] == d) & (ben['dt'] <= cutoff)]
    morning_benign += len(sub)

total_att_18 = len(att)
total_train_18 = morning_benign + total_att_18
total_train_17 = p17.num_rows
combined_train = total_train_17 + total_train_18

print(f"\n2017 Total Training Flows: {total_train_17:,}")
print(f"2018 Morning Benign Flows: {morning_benign:,}")
print(f"2018 Attack Flows (60%):   {total_att_18:,}")
print(f"2018 Total Training Flows: {total_train_18:,}")
print(f"Combined Training Corpus : {combined_train:,} (Target: 3,146,331)")
print(f"Matches Target Exactly   : {combined_train == 3146331}")

