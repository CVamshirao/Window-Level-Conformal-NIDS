import pyarrow.parquet as pq
import numpy as np
import pandas as pd
import xgboost as xgb
import joblib
import json

# Load datasets
print("Loading datasets...")
df_train = pq.read_table('data/processed/train_primary.parquet').to_pandas()
df_val = pq.read_table('data/processed/val.parquet').to_pandas()

# Filter pure benign
train_benign = df_train[df_train['norm_label'] == 'BENIGN']
val_benign = df_val[df_val['norm_label'] == 'BENIGN']

print(f"Total train benign: {len(train_benign):,}, Total val benign: {len(val_benign):,}")

# Deterministic sampling: Seed 2026, exactly 10,000 rows each
s_train = train_benign.sample(n=10000, random_state=2026)
s_val = val_benign.sample(n=10000, random_state=2026)

feature_cols = [c for c in df_train.columns if c not in ['Destination Port', 'norm_label', 'class_id', 'day', 'dt', 'window_id']]
print(f"Using {len(feature_cols)} features: {feature_cols[:5]} ... {feature_cols[-5:]}")

# Load models
seeds = [2026, 2027, 2028]
xgb_models = {}
rf_models = {}

for s in seeds:
    m = xgb.Booster()
    m.load_model(f'deliverables/phase_B/models/xgboost_c2_seed_{s}/model.json')
    xgb_models[s] = m
    rf_models[s] = joblib.load(f'deliverables/phase_B/models/random_forest_c3_seed_{s}/model.joblib')

dtrain = xgb.DMatrix(s_train[feature_cols])
dval = xgb.DMatrix(s_val[feature_cols])

def get_stats(p_mat, name, model_name, seed, split):
    # Simplex check
    row_sums = p_mat.sum(axis=1)
    simplex_valid = bool(np.allclose(row_sums, 1.0, atol=1e-4) and (p_mat >= -1e-7).all())
    
    eps = 1e-12
    p_safe = np.clip(p_mat, eps, 1.0)
    p_safe = p_safe / p_safe.sum(axis=1, keepdims=True)
    
    h = -np.sum(p_safe * np.log(p_safe), axis=1)
    h_norm = h / np.log(7.0)
    
    mean_h = float(np.mean(h))
    std_h = float(np.std(h))
    med_h = float(np.median(h))
    p10 = float(np.percentile(h, 10))
    p25 = float(np.percentile(h, 25))
    p75 = float(np.percentile(h, 75))
    p90 = float(np.percentile(h, 90))
    
    mean_hnorm = float(np.mean(h_norm))
    mean_max_p = float(np.mean(np.max(p_mat, axis=1)))
    mean_p0 = float(np.mean(p_mat[:, 0]))
    
    return {
        'identifier': name,
        'model': model_name,
        'seed': seed,
        'split': split,
        'mean_h': mean_h,
        'std_h': std_h,
        'median_h': med_h,
        'p10': p10,
        'p25': p25,
        'p75': p75,
        'p90': p90,
        'mean_hnorm': mean_hnorm,
        'mean_max_p': mean_max_p,
        'mean_p0': mean_p0,
        'simplex_valid': simplex_valid
    }

records = []

# XGBoost
p_xgb_train_all = []
p_xgb_val_all = []
for s in seeds:
    p_tr = xgb_models[s].predict(dtrain)
    p_vl = xgb_models[s].predict(dval)
    p_xgb_train_all.append(p_tr)
    p_xgb_val_all.append(p_vl)
    
    records.append(get_stats(p_tr, f'XGB_Seed_{s}_InSample', 'XGBoost', s, 'In-Sample (Train)'))
    records.append(get_stats(p_vl, f'XGB_Seed_{s}_OutOfSample', 'XGBoost', s, 'Validation (val.parquet)'))

p_xgb_train_mean = np.mean(p_xgb_train_all, axis=0)
p_xgb_val_mean = np.mean(p_xgb_val_all, axis=0)
records.append(get_stats(p_xgb_train_mean, 'XGB_Ensemble_InSample', 'XGBoost (3-Seed Mean)', '2026-2028', 'In-Sample (Train)'))
records.append(get_stats(p_xgb_val_mean, 'XGB_Ensemble_OutOfSample', 'XGBoost (3-Seed Mean)', '2026-2028', 'Validation (val.parquet)'))

# Random Forest
p_rf_train_all = []
p_rf_val_all = []
for s in seeds:
    p_tr = rf_models[s].predict_proba(s_train[feature_cols])
    p_vl = rf_models[s].predict_proba(s_val[feature_cols])
    p_rf_train_all.append(p_tr)
    p_rf_val_all.append(p_vl)
    
    records.append(get_stats(p_tr, f'RF_Seed_{s}_InSample', 'Random Forest', s, 'In-Sample (Train)'))
    records.append(get_stats(p_vl, f'RF_Seed_{s}_OutOfSample', 'Random Forest', s, 'Validation (val.parquet)'))

p_rf_train_mean = np.mean(p_rf_train_all, axis=0)
p_rf_val_mean = np.mean(p_rf_val_all, axis=0)
records.append(get_stats(p_rf_train_mean, 'RF_Ensemble_InSample', 'Random Forest (3-Seed Mean)', '2026-2028', 'In-Sample (Train)'))
records.append(get_stats(p_rf_val_mean, 'RF_Ensemble_OutOfSample', 'Random Forest (3-Seed Mean)', '2026-2028', 'Validation (val.parquet)'))

df_results = pd.DataFrame(records)
print("\n=== COMPLETE ENTROPY AUDIT RESULTS ===")
print(df_results[['identifier', 'mean_h', 'median_h', 'p90', 'mean_hnorm', 'mean_max_p', 'mean_p0', 'simplex_valid']].to_string(index=False))

with open('scratch/entropy_audit_results.json', 'w') as f:
    json.dump(records, f, indent=2)

df_results.to_csv('scratch/entropy_audit_results.csv', index=False)
print("\nSaved results to scratch/entropy_audit_results.json and csv.")

