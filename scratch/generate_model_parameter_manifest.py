import json
import pandas as pd
import os

manifest = {
    "manifest_metadata": {
        "title": "Phase 2 Combined CIC-IDS2017 + CSE-CIC-IDS2018 Final Nine-Model Parameter Manifest",
        "date_created_utc": "2026-11-10T17:15:00Z",
        "author": "Independent Senior AI/ML Research Supervisor & Experimental Auditor",
        "status": "LOCKED_PRE_TRAINING",
        "training_authorized": False,
        "total_models": 9,
        "algorithms": ["LightGBM", "XGBoost", "Random Forest"],
        "seeds": [2026, 2027, 2028],
        "primary_training_flows": 3146331,
        "diagnostic_validation_flows": 232726,
        "conformal_calibration_flows": 287690,
        "monitored_classes": 7
    },
    "models": [
        # --- LightGBM Models (Fixed 90 rounds, subsample=0.8, subsample_freq=1, colsample=0.8, leaves=64) ---
        {
            "model_id": "lgb_c1_s2026",
            "family": "lightgbm",
            "algorithm": "LightGBM",
            "random_seed": 2026,
            "objective": "multiclass",
            "num_class": 7,
            "num_leaves": 64,
            "learning_rate": 0.1,
            "n_estimators": 90,
            "subsample": 0.8,
            "subsample_freq": 1,
            "colsample_bytree": 0.8,
            "min_child_samples": 50,
            "early_stopping_rounds": None,
            "validation_mode": "diagnostic_only",
            "n_jobs": -1,
            "hardware": "cpu/hist"
        },
        {
            "model_id": "lgb_c1_s2027",
            "family": "lightgbm",
            "algorithm": "LightGBM",
            "random_seed": 2027,
            "objective": "multiclass",
            "num_class": 7,
            "num_leaves": 64,
            "learning_rate": 0.1,
            "n_estimators": 90,
            "subsample": 0.8,
            "subsample_freq": 1,
            "colsample_bytree": 0.8,
            "min_child_samples": 50,
            "early_stopping_rounds": None,
            "validation_mode": "diagnostic_only",
            "n_jobs": -1,
            "hardware": "cpu/hist"
        },
        {
            "model_id": "lgb_c1_s2028",
            "family": "lightgbm",
            "algorithm": "LightGBM",
            "random_seed": 2028,
            "objective": "multiclass",
            "num_class": 7,
            "num_leaves": 64,
            "learning_rate": 0.1,
            "n_estimators": 90,
            "subsample": 0.8,
            "subsample_freq": 1,
            "colsample_bytree": 0.8,
            "min_child_samples": 50,
            "early_stopping_rounds": None,
            "validation_mode": "diagnostic_only",
            "n_jobs": -1,
            "hardware": "cpu/hist"
        },
        # --- XGBoost Models (Baseline Matched: 93, 94, 89 rounds, subsample=0.8, colsample=0.8, max_depth=8) ---
        {
            "model_id": "xgb_c2_s2026",
            "family": "xgboost",
            "algorithm": "XGBoost",
            "random_seed": 2026,
            "objective": "multi:softprob",
            "num_class": 7,
            "max_depth": 8,
            "learning_rate": 0.1,
            "n_estimators": 93,
            "subsample": 0.8,
            "subsample_freq": None, # XGBoost performs subsampling per tree natively when subsample < 1.0
            "colsample_bytree": 0.8,
            "min_child_weight": 5,
            "tree_method": "hist",
            "early_stopping_rounds": None,
            "validation_mode": "diagnostic_only",
            "n_jobs": -1,
            "hardware": "cpu/hist"
        },
        {
            "model_id": "xgb_c2_s2027",
            "family": "xgboost",
            "algorithm": "XGBoost",
            "random_seed": 2027,
            "objective": "multi:softprob",
            "num_class": 7,
            "max_depth": 8,
            "learning_rate": 0.1,
            "n_estimators": 94,
            "subsample": 0.8,
            "subsample_freq": None,
            "colsample_bytree": 0.8,
            "min_child_weight": 5,
            "tree_method": "hist",
            "early_stopping_rounds": None,
            "validation_mode": "diagnostic_only",
            "n_jobs": -1,
            "hardware": "cpu/hist"
        },
        {
            "model_id": "xgb_c2_s2028",
            "family": "xgboost",
            "algorithm": "XGBoost",
            "random_seed": 2028,
            "objective": "multi:softprob",
            "num_class": 7,
            "max_depth": 8,
            "learning_rate": 0.1,
            "n_estimators": 89,
            "subsample": 0.8,
            "subsample_freq": None,
            "colsample_bytree": 0.8,
            "min_child_weight": 5,
            "tree_method": "hist",
            "early_stopping_rounds": None,
            "validation_mode": "diagnostic_only",
            "n_jobs": -1,
            "hardware": "cpu/hist"
        },
        # --- Random Forest Models (200 trees, max_depth=16, max_samples=0.5, split=10, leaf=4, sequential) ---
        {
            "model_id": "rf_c3_s2026",
            "family": "random_forest",
            "algorithm": "Random Forest",
            "random_seed": 2026,
            "objective": "gini",
            "num_class": 7,
            "max_depth": 16,
            "learning_rate": None,
            "n_estimators": 200,
            "subsample": 0.5, # max_samples
            "subsample_freq": None,
            "colsample_bytree": "sqrt", # max_features
            "min_child_samples": 4, # min_samples_leaf
            "min_samples_split": 10,
            "early_stopping_rounds": None,
            "validation_mode": "diagnostic_oob",
            "n_jobs": -1,
            "hardware": "cpu_sequential_memory_monitored"
        },
        {
            "model_id": "rf_c3_s2027",
            "family": "random_forest",
            "algorithm": "Random Forest",
            "random_seed": 2027,
            "objective": "gini",
            "num_class": 7,
            "max_depth": 16,
            "learning_rate": None,
            "n_estimators": 200,
            "subsample": 0.5,
            "subsample_freq": None,
            "colsample_bytree": "sqrt",
            "min_child_samples": 4,
            "min_samples_split": 10,
            "early_stopping_rounds": None,
            "validation_mode": "diagnostic_oob",
            "n_jobs": -1,
            "hardware": "cpu_sequential_memory_monitored"
        },
        {
            "model_id": "rf_c3_s2028",
            "family": "random_forest",
            "algorithm": "Random Forest",
            "random_seed": 2028,
            "objective": "gini",
            "num_class": 7,
            "max_depth": 16,
            "learning_rate": None,
            "n_estimators": 200,
            "subsample": 0.5,
            "subsample_freq": None,
            "colsample_bytree": "sqrt",
            "min_child_samples": 4,
            "min_samples_split": 10,
            "early_stopping_rounds": None,
            "validation_mode": "diagnostic_oob",
            "n_jobs": -1,
            "hardware": "cpu_sequential_memory_monitored"
        }
    ]
}

# Write JSON manifest
json_path = 'deliverables/phase_2/manifests/PHASE_2_COMBINED_MODEL_PARAMETER_MANIFEST.json'
with open(json_path, 'w') as f:
    json.dump(manifest, f, indent=2)
print(f"Saved JSON manifest: {json_path}")

# Write CSV manifest
df = pd.DataFrame(manifest["models"])
csv_path = 'deliverables/phase_2/manifests/PHASE_2_COMBINED_MODEL_PARAMETER_MANIFEST.csv'
df.to_csv(csv_path, index=False)
print(f"Saved CSV manifest: {csv_path}")

# Also mirror to configs/
with open('configs/phase_2_combined_model_parameters.json', 'w') as f:
    json.dump(manifest, f, indent=2)
print("Mirrored to configs/phase_2_combined_model_parameters.json")

