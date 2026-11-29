import os
import hashlib
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

DATA_DIR = "data/processed"
SCHEMA_PATH = "deliverables/phase_2/manifests/PHASE_2_FINAL_FEATURE_SCHEMA.csv"
features = pd.read_csv(SCHEMA_PATH)['canonical_feature_name'].tolist()

# Load 2017
df17 = pq.read_table(os.path.join(DATA_DIR, "train_primary.parquet")).to_pandas()
df17['source_file'] = 'train_primary.parquet'
df17['group_id'] = '2017_' + df17['window_id']

# Load 2018
df18 = pq.read_table(os.path.join(DATA_DIR, "train_2018_primary.parquet")).to_pandas().iloc[:2083666].copy()
df18['source_file'] = 'train_2018_primary.parquet'
df18['dt'] = pd.to_datetime(df18['dt'])
df18['group_id'] = '2018_' + df18['day'] + '_H' + df18['dt'].dt.hour.astype(str).str.zfill(2)

df_all = pd.concat([df17, df18], ignore_index=True)

# Select a trial candidate group-aware split:
# Let's see: for each attack class, assign 1 group to Val, others to Train:
# SlowHTTP: 2017_Wednesday_W08 to Val (W07, 2018_H10 to Train)
# GoldenEye: 2017_Wednesday_W10 to Val (W11, 2018_H09 to Train)
# Slowloris: 2017_Wednesday_W06 to Val (W02, W05, 2018_H11 to Train)
# FTP-Brute: 2017_Tuesday_W06 to Val (W02-W05, 2018 to Train)
# Web: 2017_Thursday_W05, W06 to Val (W02-W04, 2018 to Train)
# Bot: 2017_Friday_W08, W09 to Val (W03, W05-W07, 2018 to Train)
# Benign: assign ~20 benign-only windows from Monday/Tuesday/etc. to Val

val_groups = [
    '2017_Wednesday_W08',  # SlowHTTPTest + Benign
    '2017_Wednesday_W10',  # GoldenEye + Benign
    '2017_Wednesday_W06',  # Slowloris + Benign
    '2017_Tuesday_W06',    # FTP-Brute + Benign
    '2017_Thursday_W05',   # Web + Benign
    '2017_Thursday_W06',   # Web + Benign
    '2017_Friday_W08',     # Bot + Benign
    '2017_Friday_W09',     # Bot + Benign
    # Benign-only groups for volume
    '2017_Monday_W11', '2017_Monday_W12', '2017_Monday_W13', '2017_Monday_W14', '2017_Monday_W15',
    '2017_Tuesday_W11', '2017_Tuesday_W12', '2017_Tuesday_W13', '2017_Tuesday_W14', '2017_Tuesday_W15',
    '2018_2018-02-14_H05', '2018_2018-02-15_H05', '2018_2018-02-22_H05', '2018_2018-03-02_H01'
]

df_val = df_all[df_all['group_id'].isin(val_groups)].copy()
df_train = df_all[~df_all['group_id'].isin(val_groups)].copy()

print(f"Val rows: {len(df_val):,}")
print("Val class counts:")
print(df_val['norm_label'].value_counts())

print(f"\nTrain rows: {len(df_train):,}")
print("Train class counts:")
print(df_train['norm_label'].value_counts())

# Now check feature fingerprint collision between df_train and df_val
def hash_rows(df, fcols):
    arr = df[fcols].to_numpy(dtype='float32')
    return [hashlib.md5(r.tobytes()).hexdigest() for r in arr]

print("\nComputing fingerprints...")
train_fps = set(hash_rows(df_train, features))
val_fps = hash_rows(df_val, features)
df_val['fp'] = val_fps

collisions = df_val[df_val['fp'].isin(train_fps)]
print(f"Total collision rows in Val: {len(collisions):,} / {len(df_val):,} ({len(collisions)/len(df_val)*100:.2f}%)")
print("Collision breakdown by class:")
print(collisions['norm_label'].value_counts())

# What if we EXCLUDE colliding fingerprints from Val?
df_val_clean = df_val[~df_val['fp'].isin(train_fps)].copy()
print(f"\nAfter EXCLUDING colliding fingerprints from Val:")
print(f"Remaining Val rows: {len(df_val_clean):,}")
print(df_val_clean['norm_label'].value_counts())

