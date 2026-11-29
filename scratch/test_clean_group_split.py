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
print(f"Total flows: {len(df_all):,}")

# Let's design a strategic group assignment that maximizes class representation:
# Val candidate groups:
# SlowHTTPTest: 2017_Wednesday_W07 (4,006 attacks)
# GoldenEye: 2017_Wednesday_W11 (6,381 attacks)
# Slowloris: 2017_Wednesday_W06 (2,241 attacks)
# Web: 2017_Thursday_W04 (587 attacks)
# FTP-Brute: 2017_Tuesday_W04 (1,977 attacks) + 2017_Tuesday_W05 (1,949 attacks) = 3,926
# Bot: 2018_2018-03-02_H10 (25,648 attacks) + 2017_Friday_W07 (622 attacks) = 26,270
# Benign: Assign ~15 pure benign windows from 2017 Monday/Tuesday/etc. to reach ~100k benign
val_groups = [
    '2017_Wednesday_W07',  # SlowHTTPTest (4,006) + Benign (19,547)
    '2017_Wednesday_W11',  # GoldenEye (6,381) + Benign (10,762)
    '2017_Wednesday_W06',  # Slowloris (2,241) + Benign (16,191)
    '2017_Thursday_W04',   # Web (587) + Benign (15,782)
    '2017_Tuesday_W04',    # FTP-Brute (1,977) + Benign (23,009)
    '2017_Tuesday_W05',    # FTP-Brute (1,949) + Benign (20,209)
    '2018_2018-03-02_H10', # Bot (25,648) + Benign (0)
    '2017_Friday_W07',     # Bot (622) + Benign (17,623)
    # Pure Benign groups
    '2017_Monday_W04',     # Benign (27,594)
    '2017_Monday_W05'      # Benign (25,548)
]

df_val_raw = df_all[df_all['group_id'].isin(val_groups)].copy()
df_train_raw = df_all[~df_all['group_id'].isin(val_groups)].copy()

print("\n--- RAW CANDIDATE GROUP ASSIGNMENT ---")
print(f"Val raw rows: {len(df_val_raw):,}")
print("Val raw class distribution:")
print(df_val_raw['norm_label'].value_counts())

print(f"\nTrain raw rows: {len(df_train_raw):,}")
print("Train raw class distribution:")
print(df_train_raw['norm_label'].value_counts())

# Now test Policy 2: Exclusion of shared fingerprints from Val
def hash_rows(df, fcols):
    arr = df[fcols].to_numpy(dtype='float32')
    return [hashlib.md5(r.tobytes()).hexdigest() for r in arr]

print("\nHashing train features...")
train_fps = set(hash_rows(df_train_raw, features))

print("Hashing val features...")
val_fps = hash_rows(df_val_raw, features)
df_val_raw['fp'] = val_fps

# Exclusion policy: Remove any row in Val whose fingerprint exists in Train
df_val_dedup = df_val_raw[~df_val_raw['fp'].isin(train_fps)].copy()
df_val_collisions = df_val_raw[df_val_raw['fp'].isin(train_fps)].copy()

print(f"\n--- EXCLUSION POLICY AUDIT ---")
print(f"Total Val rows before exclusion: {len(df_val_raw):,}")
print(f"Colliding rows excluded: {len(df_val_collisions):,} ({len(df_val_collisions)/len(df_val_raw)*100:.2f}%)")
print(f"Remaining Val rows (Strictly ZERO collisions with Train): {len(df_val_dedup):,}")
print("\nClean Val Class Distribution:")
print(df_val_dedup['norm_label'].value_counts())

# Verify collision is exactly 0
val_clean_fps = set(df_val_dedup['fp'])
col_check = val_clean_fps & train_fps
print(f"\nFinal collision check: {len(col_check)} shared fingerprints (Must be 0).")
assert len(col_check) == 0, "FATAL: Collision remaining!"
print("Zero fingerprint collision strictly verified!")

