import os
import hashlib
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

DATA_DIR = r"C:\Users\vamshi rao\.gemini\antigravity\scratch\Dissertation_Project\data\processed"

schema_path = r"C:\Users\vamshi rao\.gemini\antigravity\scratch\Dissertation_Project\deliverables\phase_2\manifests\PHASE_2_FINAL_FEATURE_SCHEMA.csv"
schema_df = pd.read_csv(schema_path)
canonical_features = schema_df['canonical_feature_name'].tolist()

print("Auditing cross-split overlap and leakage...")

# Load datasets - we need canonical features + class_id
def load_split(fname, max_rows=None):
    p = os.path.join(DATA_DIR, fname)
    table = pq.read_table(p, columns=canonical_features + ['class_id'])
    df = table.to_pandas()
    if max_rows and len(df) > max_rows:
        df = df.iloc[:max_rows]
    return df

print("Loading val...")
df_val = load_split("val.parquet")
print("Loading holdout...")
df_holdout = load_split("holdout.parquet")
print("Loading cal...")
df_cal = load_split("cal.parquet")

# Hash evaluation sets for fast set lookup
def hash_features(df):
    # Convert features to bytes and compute SHA-256 for each row
    # Use pandas util hash or numpy hash
    vals = df[canonical_features].to_numpy().astype(np.float32)
    # create row byte representation
    hashes = set()
    for row in vals:
        hashes.add(hashlib.md5(row.tobytes()).hexdigest())
    return hashes

print("Hashing val features...")
val_hashes = hash_features(df_val)
print(f"Val unique feature hashes: {len(val_hashes)} / {len(df_val)}")

print("Hashing holdout features...")
holdout_hashes = hash_features(df_holdout)
print(f"Holdout unique feature hashes: {len(holdout_hashes)} / {len(df_holdout)}")

print("Hashing cal features...")
cal_hashes = hash_features(df_cal)
print(f"Cal unique feature hashes: {len(cal_hashes)} / {len(df_cal)}")

# Check inter-eval set overlaps
print("\n=== Inter-Evaluation Split Overlaps ===")
print("Val & Holdout feature overlap:", len(val_hashes.intersection(holdout_hashes)))
print("Val & Cal feature overlap:", len(val_hashes.intersection(cal_hashes)))
print("Cal & Holdout feature overlap:", len(cal_hashes.intersection(holdout_hashes)))

# Now stream-check train_primary and train_2018_primary in chunks
def check_train_overlap(train_fname, val_h, hold_h, cal_h):
    p = os.path.join(DATA_DIR, train_fname)
    parquet_file = pq.ParquetFile(p)
    num_row_groups = parquet_file.num_row_groups
    
    val_overlap = 0
    holdout_overlap = 0
    cal_overlap = 0
    total_rows = 0
    
    for i in range(num_row_groups):
        batch = parquet_file.read_row_group(i, columns=canonical_features)
        vals = batch.to_pandas().to_numpy().astype(np.float32)
        total_rows += len(vals)
        for row in vals:
            h = hashlib.md5(row.tobytes()).hexdigest()
            if h in val_h:
                val_overlap += 1
            if h in hold_h:
                holdout_overlap += 1
            if h in cal_h:
                cal_overlap += 1
                
    return total_rows, val_overlap, holdout_overlap, cal_overlap

print("\nChecking train_primary.parquet against evaluation hashes...")
t_rows, v_ov, h_ov, c_ov = check_train_overlap("train_primary.parquet", val_hashes, holdout_hashes, cal_hashes)
print(f"train_primary ({t_rows} rows): Overlap with Val={v_ov}, Holdout={h_ov}, Cal={c_ov}")

print("\nChecking train_2018_primary.parquet against evaluation hashes...")
t18_rows, v18_ov, h18_ov, c18_ov = check_train_overlap("train_2018_primary.parquet", val_hashes, holdout_hashes, cal_hashes)
print(f"train_2018_primary ({t18_rows} rows): Overlap with Val={v18_ov}, Holdout={h18_ov}, Cal={c18_ov}")

