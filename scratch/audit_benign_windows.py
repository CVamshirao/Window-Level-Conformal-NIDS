import pyarrow.parquet as pq
import pandas as pd
import numpy as np

p18 = pq.read_table('data/processed/train_2018_primary.parquet', columns=['norm_label', 'day', 'dt'])
df18 = p18.to_pandas()
ben = df18[df18['norm_label'] == 'BENIGN'].copy()

# Add hour column
ben['hour'] = ben['dt'].dt.hour

print("=== BENIGN FLOW DISTRIBUTION BY HOUR IN train_2018_primary.parquet ===")
pt = pd.pivot_table(ben, index='hour', columns='day', values='dt', aggfunc='count', fill_value=0)
print(pt)

# Let's see what happens if we select benign validation flows ONLY from the midday or afternoon window
# Cutoffs for attack training:
# 2018-02-14: 11:31:41
# 2018-02-15: 11:25:08
# 2018-02-16: 10:33:18
# 2018-02-22: 11:23:11
# 2018-03-02: 11:06:32

# If we define:
# Midday Validation Window: 11:46:41 to 12:15:00
# Notice that for 2018-02-14, 11:31:41 + 15 min = 11:46:41!
# For 2018-02-15, 11:25:08 + 15 min = 11:40:08!
# For 2018-02-16, 10:33:18 + 15 min = 10:48:18!
# For 2018-02-22, 11:23:11 + 15 min = 11:38:11!
# For 2018-03-02, 11:06:32 + 15 min = 11:21:32!

# So on ALL 5 days, by 11:46:41, a full 15-minute buffer has elapsed since the end of the morning training window!
print("\n=== BENIGN FLOWS IN WINDOWS (train_2018_primary.parquet) ===")
cutoffs = {
    '2018-02-14': pd.Timestamp('2018-02-14 11:31:41'),
    '2018-02-15': pd.Timestamp('2018-02-15 11:25:08'),
    '2018-02-16': pd.Timestamp('2018-02-16 10:33:18'),
    '2018-02-22': pd.Timestamp('2018-02-22 11:23:11'),
    '2018-03-02': pd.Timestamp('2018-03-02 11:06:32')
}

for d, cutoff in cutoffs.items():
    sub = ben[ben['day'] == d]
    buf_end = cutoff + pd.Timedelta(minutes=15)
    val_end = buf_end + pd.Timedelta(minutes=30)
    
    cnt_train = len(sub[sub['dt'] <= cutoff])
    cnt_buf1 = len(sub[(sub['dt'] > cutoff) & (sub['dt'] <= buf_end)])
    cnt_val = len(sub[(sub['dt'] > buf_end) & (sub['dt'] <= val_end)])
    cnt_buf2 = len(sub[(sub['dt'] > val_end) & (sub['dt'] <= val_end + pd.Timedelta(minutes=15))])
    cnt_test = len(sub[sub['dt'] > val_end + pd.Timedelta(minutes=15)])
    
    print(f"Day {d}:")
    print(f"  Train (<= {cutoff.strftime('%H:%M:%S')}): {cnt_train:>6} flows")
    print(f"  Buffer 1 (15 min: {cutoff.strftime('%H:%M:%S')} - {buf_end.strftime('%H:%M:%S')}): {cnt_buf1:>6} flows")
    print(f"  Val (30 min: {buf_end.strftime('%H:%M:%S')} - {val_end.strftime('%H:%M:%S')}): {cnt_val:>6} flows")
    print(f"  Buffer 2 (15 min): {cnt_buf2:>6} flows")
    print(f"  Test (> Buffer 2): {cnt_test:>6} flows")

