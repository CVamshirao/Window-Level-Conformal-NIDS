import os
import sys
import json
import hashlib
import numpy as np
import pandas as pd
import lightgbm as lgb
import xgboost as xgb
import joblib
from sklearn.metrics import confusion_matrix, classification_report, log_loss, f1_score, precision_score, recall_score, accuracy_score

with open("data/processed/partition_metadata.json", "r", encoding="utf-8") as f:
    part_meta = json.load(f)

feature_cols = part_meta["feature_cols"]
primary_classes = part_meta["primary_classes"] # dict of label: id (7 classes)
a7h_classes = part_meta["a7h_classes"] # dict of label: id (8 classes)
class_names_7 = [k for k, v in sorted(primary_classes.items(), key=lambda x: x[1])]
class_names_8 = [k for k, v in sorted(a7h_classes.items(), key=lambda x: x[1])]

print("Loading data partitions for model evaluation...")
df_train_prim = pd.read_parquet("data/processed/train_primary.parquet")
df_val = pd.read_parquet("data/processed/val.parquet")
df_holdout = pd.read_parquet("data/processed/holdout.parquet")

val_mask_7 = df_val["class_id"] >= 0
X_val_7 = df_val.loc[val_mask_7, feature_cols]
y_val_7 = df_val.loc[val_mask_7, "class_id"].values

holdout_mask_7 = df_holdout["class_id"] >= 0
X_holdout_7 = df_holdout.loc[holdout_mask_7, feature_cols]
y_holdout_7 = df_holdout.loc[holdout_mask_7, "class_id"].values

# For train metrics, take a stratified sample or evaluate on subset to keep it fast
# 100k random sample of train
np.random.seed(42)
sample_idx = np.random.choice(len(df_train_prim), size=min(100000, len(df_train_prim)), replace=False)
X_train_samp = df_train_prim.iloc[sample_idx][feature_cols]
y_train_samp = df_train_prim.iloc[sample_idx]["class_id"].values

results = {}

runs = [
    ("lightgbm_c1_seed_2026", "LightGBM", "C1", 2026, "model.txt"),
    ("lightgbm_c1_seed_2027", "LightGBM", "C1", 2027, "model.txt"),
    ("lightgbm_c1_seed_2028", "LightGBM", "C1", 2028, "model.txt"),
    ("xgboost_c2_seed_2026", "XGBoost", "C2", 2026, "model.json"),
    ("xgboost_c2_seed_2027", "XGBoost", "C2", 2027, "model.json"),
    ("xgboost_c2_seed_2028", "XGBoost", "C2", 2028, "model.json"),
    ("random_forest_c3_seed_2026", "Random Forest", "C3", 2026, "model.joblib"),
    ("random_forest_c3_seed_2027", "Random Forest", "C3", 2027, "model.joblib"),
    ("random_forest_c3_seed_2028", "Random Forest", "C3", 2028, "model.joblib"),
    ("lightgbm_a7h_seed_2026", "LightGBM", "C4 (A7-H)", 2026, "model.txt"),
    ("lightgbm_c5_seed_2026", "LightGBM", "C5 (Port)", 2026, "model.txt")
]

print("\n" + "="*80)
print("EVALUATING SAVED MODELS ON VALIDATION & HOLDOUT")
print("="*80)

for run_id, algo, cfg, seed, model_file in runs:
    model_path = os.path.join("deliverables/phase_B/models", run_id, model_file)
    manifest_path = os.path.join("deliverables/phase_B/models", run_id, "run_manifest.json")
    
    file_exists = os.path.exists(model_path)
    file_size = os.path.getsize(model_path) if file_exists else 0
    with open(manifest_path, "r") as f:
        meta = json.load(f)
    
    print(f"\n--- Model Run: {run_id} ---")
    print(f"Path: {model_path} | Size: {file_size:,} bytes")
    print(f"Meta Best Iter: {meta.get('best_iteration')} | Train Time: {meta.get('train_wallclock_seconds')}s")
    
    if "a7h" in run_id:
        # 8 classes
        continue
    if "c5" in run_id:
        # uses port
        continue
        
    # Load model
    if algo == "LightGBM":
        model = lgb.Booster(model_file=model_path)
        val_probs = model.predict(X_val_7)
        holdout_probs = model.predict(X_holdout_7)
        train_probs = model.predict(X_train_samp)
    elif algo == "XGBoost":
        model = xgb.Booster()
        model.load_model(model_path)
        dval = xgb.DMatrix(X_val_7)
        dholdout = xgb.DMatrix(X_holdout_7)
        dtrain = xgb.DMatrix(X_train_samp)
        val_probs = model.predict(dval)
        holdout_probs = model.predict(dholdout)
        train_probs = model.predict(dtrain)
    elif algo == "Random Forest":
        model = joblib.load(model_path)
        val_probs = model.predict_proba(X_val_7)
        holdout_probs = model.predict_proba(X_holdout_7)
        train_probs = model.predict_proba(X_train_samp)
        
    val_preds = np.argmax(val_probs, axis=1)
    holdout_preds = np.argmax(holdout_probs, axis=1)
    train_preds = np.argmax(train_probs, axis=1)
    
    val_acc = accuracy_score(y_val_7, val_preds)
    val_ll = log_loss(y_val_7, val_probs, labels=list(range(7)))
    val_macro_f1 = f1_score(y_val_7, val_preds, average="macro", zero_division=0)
    
    train_acc = accuracy_score(y_train_samp, train_preds)
    train_ll = log_loss(y_train_samp, train_probs, labels=list(range(7)))
    train_macro_f1 = f1_score(y_train_samp, train_preds, average="macro", zero_division=0)
    
    holdout_acc = accuracy_score(y_holdout_7, holdout_preds)
    holdout_macro_f1 = f1_score(y_holdout_7, holdout_preds, average="macro", zero_division=0)
    
    print(f"Validation: Acc={val_acc:.4f}, LogLoss={val_ll:.5f}, Macro-F1={val_macro_f1:.4f}")
    print(f"Train (sample): Acc={train_acc:.4f}, LogLoss={train_ll:.5f}, Macro-F1={train_macro_f1:.4f}")
    print(f"Holdout: Acc={holdout_acc:.4f}, Macro-F1={holdout_macro_f1:.4f}")
    
    print("Validation predictions distribution:")
    unique, counts = np.unique(val_preds, return_counts=True)
    for u, c in zip(unique, counts):
        print(f"  Class {u} ({class_names_7[u]}): {c:,} predictions")
        
    print("Validation Confusion Matrix (labels 0..6):")
    cm_val = confusion_matrix(y_val_7, val_preds, labels=list(range(7)))
    print(cm_val)
    
    print("Validation Per-Class Report:")
    cr_val = classification_report(y_val_7, val_preds, labels=list(range(7)), target_names=class_names_7, zero_division=0)
    print(cr_val)
    
    print("Holdout Confusion Matrix (labels 0..6):")
    cm_holdout = confusion_matrix(y_holdout_7, holdout_preds, labels=list(range(7)))
    print(cm_holdout)
    
    print("Holdout Per-Class Report:")
    cr_holdout = classification_report(y_holdout_7, holdout_preds, labels=list(range(7)), target_names=class_names_7, zero_division=0)
    print(cr_holdout)

