import pandas as pd
import numpy as np

# 1. Training support
df_train = pd.read_parquet('data/processed/train_primary.parquet')
print("=== TRAINING SET (1,062,665 flows) ===")
print("Label value counts:")
print(df_train['norm_label'].value_counts())
bot_train = df_train[df_train['norm_label'] == 'BOT']
print(f"BOT training support: {len(bot_train)} flows ({len(bot_train)/len(df_train)*100:.4f}% of training)")

# 2. Validation support
df_val = pd.read_parquet('data/processed/val.parquet')
print("\n=== VALIDATION SET (77,436 flows) ===")
print(df_val['norm_label'].value_counts())
bot_val = df_val[df_val['norm_label'] == 'BOT']
print(f"BOT validation support: {len(bot_val)} flows ({len(bot_val)/len(df_val)*100:.4f}% of validation)")

# 3. Holdout support
df_ho = pd.read_parquet('data/processed/holdout.parquet')
print("\n=== HOLDOUT SET (52,918 flows) ===")
print(df_ho['norm_label'].value_counts())
bot_ho = df_ho[df_ho['norm_label'] == 'BOT']
print(f"BOT holdout support: {len(bot_ho)} flows ({len(bot_ho)/len(df_ho)*100:.4f}% of holdout)")

# 4. Score distributions for XGBoost (seed 2026)
print("\n=== XGBOOST SCORES FOR BOT CHANNEL ===")
for split_name, score_file in [
    ('Val', 'deliverables/phase_B/scores/xgboost_c2_seed_2026_val_scores.parquet'),
    ('Cal', 'deliverables/phase_B/scores/xgboost_c2_seed_2026_cal_scores.parquet'),
    ('Holdout', 'deliverables/phase_B/scores/xgboost_c2_seed_2026_holdout_scores.parquet'),
    ('Test', 'deliverables/phase_B/scores/xgboost_c2_seed_2026_test_scores.parquet'),
]:
    sdf = pd.read_parquet(score_file)
    print(f"\n--- {split_name} ({len(sdf)} rows) ---")
    bot_scores = sdf['score_bot']
    print(f"Overall score_bot: min={bot_scores.min():.6f}, median={bot_scores.median():.6f}, mean={bot_scores.mean():.6f}, max={bot_scores.max():.6f}")
    if 'true_label' in sdf.columns:
        for lbl in sdf['true_label'].unique():
            if lbl in ['BOT', 'BENIGN']:
                lbl_scores = sdf[sdf['true_label'] == lbl]['score_bot']
                print(f"  {lbl:10s} (n={len(lbl_scores)}): min={lbl_scores.min():.6f}, median={lbl_scores.median():.6f}, mean={lbl_scores.mean():.6f}, max={lbl_scores.max():.6f}, >0.5: {(lbl_scores > 0.5).sum()}, >0.05: {(lbl_scores > 0.05).sum()}")

# 5. Confusion Matrix for Holdout for XGBoost
print("\n=== HOLDOUT CONFUSION MATRIX (XGBoost seed 2026) ===")
cm = pd.read_csv('MODEL_CONFUSION_MATRICES/xgboost_c2_seed_2026_holdout_d0_confusion_matrix.csv', index_col=0)
print(cm)

