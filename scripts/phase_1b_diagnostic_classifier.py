import json
import numpy as np
import pandas as pd
import lightgbm as lgb
from sklearn.metrics import recall_score, precision_score, roc_auc_score, confusion_matrix
import warnings
warnings.filterwarnings('ignore')

print("=== Phase 1B: Diagnostic Classifier Experiment ===")

# 1. Load canonical features
with open('deliverables/phase_B/models/xgboost_c2_seed_2026/model.json') as f:
    m = json.load(f)
canonical_features = m['learner']['feature_names']
print(f"Loaded {len(canonical_features)} canonical features. Verifying Destination Port is absent...")
assert "Destination Port" not in canonical_features

# 2. Load Train, Val, Holdout
print("Loading train_primary, val, and holdout datasets...")
df_train = pd.read_parquet('data/processed/train_primary.parquet')
df_val = pd.read_parquet('data/processed/val.parquet')
df_ho = pd.read_parquet('data/processed/holdout.parquet')

# Filter train to Benign and Bot
train_mask = df_train['norm_label'].isin(['BENIGN', 'BOT'])
X_train = df_train.loc[train_mask, canonical_features]
y_train = (df_train.loc[train_mask, 'norm_label'] == 'BOT').astype(int)

# Filter val to Benign and Bot for clean binary validation
val_mask = df_val['norm_label'].isin(['BENIGN', 'BOT'])
X_val = df_val.loc[val_mask, canonical_features]
y_val = (df_val.loc[val_mask, 'norm_label'] == 'BOT').astype(int)

# Prepare holdout
X_ho = df_ho[canonical_features]
y_ho = (df_ho['norm_label'] == 'BOT').astype(int)

# Identify the 7 detected vs 359 missed in holdout from baseline XGBoost C2 seed 2026
df_ho_scores = pd.read_parquet('deliverables/phase_B/scores/xgboost_c2_seed_2026_holdout_scores.parquet')
bot_indices = df_ho[df_ho['norm_label'] == 'BOT'].index
detected_indices = bot_indices[df_ho_scores.loc[bot_indices, 'score_bot'] > 0.5]
missed_indices = bot_indices[df_ho_scores.loc[bot_indices, 'score_bot'] <= 0.5]

print(f"Train shapes: X={X_train.shape}, y_pos={y_train.sum()}, y_neg={(y_train == 0).sum()}")
print(f"Val shapes: X={X_val.shape}, y_pos={y_val.sum()}, y_neg={(y_val == 0).sum()}")
print(f"Holdout: Total={len(df_ho)}, Bot={y_ho.sum()} (7 detected, 359 missed in baseline)")

pos_weight = float((y_train == 0).sum() / y_train.sum())
print(f"Calculated positive class imbalance ratio: {pos_weight:.2f}")

# Define experimental configs
configs = [
    {
        "name": "Config 1: Unweighted LightGBM (Baseline Binary)",
        "params": {
            "objective": "binary",
            "metric": "binary_logloss",
            "boosting_type": "gbdt",
            "learning_rate": 0.05,
            "num_leaves": 31,
            "random_state": 2026,
            "n_estimators": 100,
            "verbose": -1,
            "n_jobs": -1
        }
    },
    {
        "name": "Config 2: Class-Weighted LightGBM (scale_pos_weight = 706.3)",
        "params": {
            "objective": "binary",
            "metric": "binary_logloss",
            "boosting_type": "gbdt",
            "learning_rate": 0.05,
            "num_leaves": 31,
            "scale_pos_weight": pos_weight,
            "random_state": 2026,
            "n_estimators": 100,
            "verbose": -1,
            "n_jobs": -1
        }
    },
    {
        "name": "Config 3: Aggressive-Weighted LightGBM (scale_pos_weight = 2000.0)",
        "params": {
            "objective": "binary",
            "metric": "binary_logloss",
            "boosting_type": "gbdt",
            "learning_rate": 0.05,
            "num_leaves": 31,
            "scale_pos_weight": 2000.0,
            "random_state": 2026,
            "n_estimators": 100,
            "verbose": -1,
            "n_jobs": -1
        }
    }
]

results = []

for cfg in configs:
    print(f"\n--- Training {cfg['name']} ---")
    clf = lgb.LGBMClassifier(**cfg['params'])
    clf.fit(X_train, y_train)
    
    # Predict probabilities
    p_val = clf.predict_proba(X_val)[:, 1]
    p_ho = clf.predict_proba(X_ho)[:, 1]
    
    # Default 0.5 threshold evaluation
    pred_val_05 = (p_val >= 0.5).astype(int)
    pred_ho_05 = (p_ho >= 0.5).astype(int)
    
    # Validation metrics
    val_recall = recall_score(y_val, pred_val_05)
    val_fpr = ((pred_val_05 == 1) & (y_val == 0)).sum() / (y_val == 0).sum()
    val_auc = roc_auc_score(y_val, p_val)
    val_fp_count = int(((pred_val_05 == 1) & (y_val == 0)).sum())
    
    # Holdout metrics
    ho_bot_recall = recall_score(y_ho, pred_ho_05)
    ho_detected_recall = (pred_ho_05[df_ho.index.isin(detected_indices)] == 1).mean()
    ho_missed_recall = (pred_ho_05[df_ho.index.isin(missed_indices)] == 1).mean()
    ho_benign_mask = (df_ho['norm_label'] == 'BENIGN')
    ho_benign_fp = int((pred_ho_05[ho_benign_mask] == 1).sum())
    ho_benign_fpr = ho_benign_fp / ho_benign_mask.sum() if ho_benign_mask.sum() > 0 else 0.0
    
    # Top 5 features
    importances = clf.feature_importances_
    top_indices = np.argsort(importances)[::-1][:5]
    top_features = [f"{canonical_features[idx]} ({importances[idx]})" for idx in top_indices]
    
    print(f"Validation: Bot Recall = {val_recall:.4f} ({int(val_recall*y_val.sum())}/{y_val.sum()}), Benign FPR = {val_fpr:.6f} ({val_fp_count} FPs), ROC-AUC = {val_auc:.4f}")
    print(f"Holdout: Bot Recall = {ho_bot_recall:.4f} ({int(ho_bot_recall*y_ho.sum())}/{y_ho.sum()})")
    print(f"  - Detected Sub-population (7 flows): Recall = {ho_detected_recall:.4f} ({int(round(ho_detected_recall*len(detected_indices)))}/7)")
    print(f"  - Missed Sub-population (359 flows): Recall = {ho_missed_recall:.4f} ({int(round(ho_missed_recall*len(missed_indices)))}/359)")
    print(f"  - Benign False Alarms on Holdout: {ho_benign_fp} / {ho_benign_mask.sum()} (FPR = {ho_benign_fpr:.6f})")
    print(f"  - Top 5 Features: {', '.join(top_features)}")
    
    results.append({
        "config": cfg['name'],
        "val_bot_recall": val_recall,
        "val_benign_fp": val_fp_count,
        "val_benign_fpr": val_fpr,
        "val_roc_auc": val_auc,
        "ho_total_bot_recall": ho_bot_recall,
        "ho_detected_7_recall": ho_detected_recall,
        "ho_missed_359_recall": ho_missed_recall,
        "ho_missed_detected_count": int(round(ho_missed_recall*len(missed_indices))),
        "ho_benign_fp": ho_benign_fp,
        "ho_benign_fpr": ho_benign_fpr,
        "top_features": "; ".join(top_features)
    })

res_df = pd.DataFrame(results)
res_df.to_csv('deliverables/phase_B/PHASE_1B_DIAGNOSTIC_CLASSIFIER_RESULTS.csv', index=False)
res_df.to_csv('PHASE_1B_DIAGNOSTIC_CLASSIFIER_RESULTS.csv', index=False)
print("\nSaved diagnostic classifier results to PHASE_1B_DIAGNOSTIC_CLASSIFIER_RESULTS.csv successfully.")

