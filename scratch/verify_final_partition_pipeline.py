import os
import hashlib
import json
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

DATA_DIR = "data/processed"
SCHEMA_PATH = "deliverables/phase_2/manifests/PHASE_2_FINAL_FEATURE_SCHEMA.csv"
features = pd.read_csv(SCHEMA_PATH)['canonical_feature_name'].tolist()

# Load datasets
df17 = pq.read_table(os.path.join(DATA_DIR, "train_primary.parquet")).to_pandas()
df17['source_file'] = 'train_primary.parquet'
df17['source_row_index'] = np.arange(len(df17), dtype=np.int64)
df17['dataset_origin'] = 'CIC-IDS2017'
df17['group_id'] = '2017_' + df17['window_id']

df18 = pq.read_table(os.path.join(DATA_DIR, "train_2018_primary.parquet")).to_pandas().iloc[:2083666].copy()
df18['source_file'] = 'train_2018_primary.parquet'
df18['source_row_index'] = np.arange(len(df18), dtype=np.int64)
df18['dataset_origin'] = 'CSE-CIC-IDS2018'
df18['dt'] = pd.to_datetime(df18['dt'])
df18['group_id'] = '2018_' + df18['day'] + '_H' + df18['dt'].dt.hour.astype(str).str.zfill(2)

df_all = pd.concat([df17, df18], ignore_index=True)

val_groups = [
    '2017_Wednesday_W07',  # SlowHTTPTest
    '2017_Wednesday_W11',  # GoldenEye
    '2017_Wednesday_W06',  # Slowloris
    '2017_Thursday_W04',   # Web
    '2017_Tuesday_W04',    # FTP-Brute
    '2017_Tuesday_W05',    # FTP-Brute
    '2018_2018-03-02_H10', # Bot
    '2017_Friday_W07',     # Bot
    '2017_Monday_W04',     # Benign
    '2017_Monday_W05'      # Benign
]

df_val_pool = df_all[df_all['group_id'].isin(val_groups)].copy()
df_train_pool = df_all[~df_all['group_id'].isin(val_groups)].copy()

def hash_rows(df, fcols):
    arr = df[fcols].to_numpy(dtype='float32')
    return [hashlib.md5(r.tobytes()).hexdigest() for r in arr]

print("Computing train fingerprints...")
train_fps = set(hash_rows(df_train_pool, features))
print(f"Unique train fingerprints: {len(train_fps):,}")

print("Computing val fingerprints...")
val_fps = hash_rows(df_val_pool, features)
df_val_pool['fp'] = val_fps

# Apply Exclusion Policy to Val pool
df_val_clean = df_val_pool[~df_val_pool['fp'].isin(train_fps)].copy()
print(f"Val clean pool (strictly non-colliding): {len(df_val_clean):,} flows.")

# Target Quotas
TRAIN_QUOTA = {
    "BENIGN": 400000,
    "FTP-BRUTE": 25000,
    "BOT": 25000,
    "DOS-SLOWHTTPTEST": 20000,
    "DOS-GOLDENEYE": 15000,
    "DOS-SLOWLORIS": 8000,
    "WEB": 1500
}

VAL_QUOTA = {
    "BENIGN": 80000,
    "BOT": 5000,
    "DOS-SLOWHTTPTEST": 4000,
    "FTP-BRUTE": 3000,
    "DOS-GOLDENEYE": 3000,
    "DOS-SLOWLORIS": 2000,
    "WEB": 400
}

print("\n--- Sampling Train Subset (494,500 flows) ---")
rng = np.random.RandomState(2026)
train_indices = []
for lbl, count in TRAIN_QUOTA.items():
    sub = df_train_pool[df_train_pool['norm_label'] == lbl].index.to_numpy()
    assert len(sub) >= count, f"Deficit in Train for {lbl}: {len(sub)} < {count}"
    sel = rng.choice(sub, size=count, replace=False)
    train_indices.extend(sel)
    print(f"  {lbl:<20}: sampled {count:8,d} from {len(sub):8,d} available (PASS)")

df_train_final = df_train_pool.loc[train_indices].copy().reset_index(drop=True)

print("\n--- Sampling Val Subset (97,400 flows) ---")
val_indices = []
for lbl, count in VAL_QUOTA.items():
    sub = df_val_clean[df_val_clean['norm_label'] == lbl].index.to_numpy()
    assert len(sub) >= count, f"Deficit in Val for {lbl}: {len(sub)} < {count}"
    sel = rng.choice(sub, size=count, replace=False)
    val_indices.extend(sel)
    print(f"  {lbl:<20}: sampled {count:8,d} from {len(sub):8,d} available (PASS)")

df_val_final = df_val_clean.loc[val_indices].copy().reset_index(drop=True)

# Final Rigorous Integrity Checks
print("\n--- Final Integrity Checks ---")
# 1. Record ID Overlap
tr_keys = set(df_train_final['source_file'] + "__" + df_train_final['source_row_index'].astype(str))
val_keys = set(df_val_final['source_file'] + "__" + df_val_final['source_row_index'].astype(str))
id_overlap = tr_keys & val_keys
print(f"1. Record Identity Overlap: {len(id_overlap)} rows.")
assert len(id_overlap) == 0

# 2. Capture Group Overlap
tr_groups = set(df_train_final['group_id'])
val_groups_set = set(df_val_final['group_id'])
group_overlap = tr_groups & val_groups_set
print(f"2. Capture Group Overlap: {len(group_overlap)} groups.")
assert len(group_overlap) == 0
print(f"   Train groups: {len(tr_groups)}, Val groups: {len(val_groups_set)}")

# 3. Feature Fingerprint Collision
final_tr_fps = set(hash_rows(df_train_final, features))
final_val_fps = hash_rows(df_val_final, features)
fp_collisions = [fp for fp in final_val_fps if fp in final_tr_fps]
print(f"3. Exact 73-Feature Fingerprint Collisions: {len(fp_collisions)} / {len(df_val_final)} ({len(fp_collisions)/len(df_val_final)*100:.4f}%).")
assert len(fp_collisions) == 0

print("\nALL INVARIANTS STRICTLY SATISFIED: 0 IDENTITY OVERLAP, 0 GROUP OVERLAP, 0 FINGERPRINT COLLISIONS!")

