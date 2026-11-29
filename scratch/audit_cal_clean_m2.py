import pandas as pd
import hashlib

df_cal = pd.read_parquet('data/processed/cal.parquet')
clean_win_ids = [
    'Friday_W19', 'Monday_W19', 'Monday_W20', 'Monday_W21', 'Monday_W22',
    'Thursday_W19', 'Thursday_W20', 'Thursday_W21', 'Tuesday_W19', 'Tuesday_W20',
    'Tuesday_W21', 'Wednesday_W21', 'Wednesday_W22', 'Wednesday_W24'
]
df_cal_clean = df_cal[df_cal['window_id'].isin(clean_win_ids)].copy()
print(f"cal_clean_m2 rows: {len(df_cal_clean):,}")
benign_cnt = int((df_cal_clean['norm_label'] == 'BENIGN').sum())
non_benign_cnt = int((df_cal_clean['norm_label'] != 'BENIGN').sum())
print(f"cal_clean_m2 benign count: {benign_cnt:,}")
print(f"cal_clean_m2 non-benign count: {non_benign_cnt:,}")

schema_path = 'deliverables/phase_2/manifests/PHASE_2_FINAL_FEATURE_SCHEMA.csv'
features = pd.read_csv(schema_path)['canonical_feature_name'].tolist()

def hash_df_features(df, feat_cols):
    arr = df[feat_cols].to_numpy(dtype='float32')
    return set(hashlib.md5(row.tobytes()).hexdigest() for row in arr)

cal_hashes = hash_df_features(df_cal_clean, features)
print(f"cal_clean_m2 unique feature fingerprints: {len(cal_hashes):,}")

df_tr17 = pd.read_parquet('data/processed/train_primary.parquet', columns=features)
tr17_hashes = hash_df_features(df_tr17, features)
cal_tr17_col = cal_hashes & tr17_hashes
print(f"Feature fingerprint collision with train_primary.parquet: {len(cal_tr17_col):,} ({len(cal_tr17_col)/len(cal_hashes)*100:.2f}%)")

df_tr18 = pd.read_parquet('data/processed/train_2018_primary.parquet', columns=features)
tr18_hashes = hash_df_features(df_tr18, features)
cal_tr18_col = cal_hashes & tr18_hashes
print(f"Feature fingerprint collision with train_2018_primary.parquet: {len(cal_tr18_col):,} ({len(cal_tr18_col)/len(cal_hashes)*100:.2f}%)")

