import os
import json
import numpy as np
import pandas as pd
import lightgbm as lgb
import xgboost as xgb
import joblib

with open("data/processed/partition_metadata.json", "r", encoding="utf-8") as f:
    part_meta = json.load(f)
feature_cols = part_meta["feature_cols"]

df_val = pd.read_parquet("data/processed/val.parquet")
X_val_all = df_val[feature_cols]

score_cols = ['score_benign', 'score_ftp_brute', 'score_dos_slowloris', 'score_dos_slowhttptest', 'score_dos_goldeneye', 'score_web', 'score_bot']

# 1. LightGBM Val
m_lgb = lgb.Booster(model_file="deliverables/phase_B/models/lightgbm_c1_seed_2026/model.txt")
lgb_fresh_val = m_lgb.predict(X_val_all)
df_saved_lgb_val = pd.read_parquet("deliverables/phase_B/scores/lightgbm_c1_seed_2026_val_scores.parquet")
saved_lgb_val = df_saved_lgb_val[score_cols].values
diff_lgb = np.max(np.abs(lgb_fresh_val - saved_lgb_val))
print(f"LightGBM Val Max Absolute Score Diff: {diff_lgb:.10e}")

# 2. XGBoost Val
m_xgb = xgb.Booster()
m_xgb.load_model("deliverables/phase_B/models/xgboost_c2_seed_2026/model.json")
dval = xgb.DMatrix(X_val_all)
xgb_fresh_val = m_xgb.predict(dval)
df_saved_xgb_val = pd.read_parquet("deliverables/phase_B/scores/xgboost_c2_seed_2026_val_scores.parquet")
saved_xgb_val = df_saved_xgb_val[score_cols].values
diff_xgb = np.max(np.abs(xgb_fresh_val - saved_xgb_val))
print(f"XGBoost Val Max Absolute Score Diff: {diff_xgb:.10e}")

# 3. Random Forest Val
m_rf = joblib.load("deliverables/phase_B/models/random_forest_c3_seed_2026/model.joblib")
rf_fresh_val = m_rf.predict_proba(X_val_all)
df_saved_rf_val = pd.read_parquet("deliverables/phase_B/scores/random_forest_c3_seed_2026_val_scores.parquet")
saved_rf_val = df_saved_rf_val[score_cols].values
diff_rf = np.max(np.abs(rf_fresh_val - saved_rf_val))
print(f"Random Forest Val Max Absolute Score Diff: {diff_rf:.10e}")
