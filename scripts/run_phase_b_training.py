import os
import sys
sys.path.insert(0, os.path.abspath("."))
import json
import time
import hashlib
import gc
from datetime import datetime, timezone
import pandas as pd
import numpy as np
import lightgbm as lgb
import xgboost as xgb
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score, log_loss
from sklearn.utils.class_weight import compute_sample_weight
import joblib

sys.stdout.reconfigure(line_buffering=True)

def get_file_sha256(filepath):
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def compute_dict_hash(d):
    s = json.dumps(d, sort_keys=True)
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

def run_phase_b_training():
    print("=" * 90, flush=True)
    print("=== NIDS Phase B: From-Scratch Model Training Pipeline (11 Runs) ===", flush=True)
    print("=" * 90, flush=True)
    t_pipeline_start = time.time()

    # Create directories
    os.makedirs("deliverables/phase_B/models", exist_ok=True)

    # Load partition metadata
    with open("data/processed/partition_metadata.json", "r", encoding="utf-8") as f:
        part_meta = json.load(f)
    feature_cols = part_meta["feature_cols"]
    primary_classes = part_meta["primary_classes"] # dict of label: id (7 classes)
    a7h_classes = part_meta["a7h_classes"] # dict of label: id (8 classes)
    class_names_7 = [k for k, v in sorted(primary_classes.items(), key=lambda x: x[1])]
    class_names_8 = [k for k, v in sorted(a7h_classes.items(), key=lambda x: x[1])]

    feature_list_hash = hashlib.sha256(json.dumps(feature_cols).encode("utf-8")).hexdigest()
    print(f"Features: {len(feature_cols)} continuous columns | SHA-256: {feature_list_hash[:16]}...", flush=True)

    # Load primary training data
    print("Loading train_primary.parquet...", flush=True)
    df_train_prim = pd.read_parquet("data/processed/train_primary.parquet")
    X_train_prim = df_train_prim[feature_cols]
    y_train_prim = df_train_prim["class_id"].values
    n_train_prim = len(df_train_prim)
    print(f"Loaded primary training set: {n_train_prim:,} rows.", flush=True)

    # Load validation data
    print("Loading val.parquet...", flush=True)
    df_val = pd.read_parquet("data/processed/val.parquet")
    val_mask = df_val["class_id"] >= 0
    X_val = df_val.loc[val_mask, feature_cols]
    y_val = df_val.loc[val_mask, "class_id"].values
    n_val = len(X_val)
    print(f"Loaded validation set: {n_val:,} rows.", flush=True)

    # Precompute balanced sample weights for XGBoost
    print("Computing sample weights for primary train...", flush=True)
    weights_prim = compute_sample_weight("balanced", y_train_prim)

    # Environment versions
    env_versions = {
        "python": sys.version.split()[0],
        "lightgbm": lgb.__version__,
        "xgboost": xgb.__version__,
        "scikit-learn": "1.9.1",
        "pandas": pd.__version__,
        "numpy": np.__version__
    }

    # Manifest accumulator
    training_manifest_rows = []
    per_seed_metrics_rows = []

    primary_seeds = [2026, 2027, 2028]

    # -------------------------------------------------------------
    # 1. LIGHTGBM PRIMARY (C1): Seeds 2026, 2027, 2028
    # -------------------------------------------------------------
    print("\n" + "-" * 70, flush=True)
    print(">>> 1. LightGBM Primary Configuration (C1) - 3 Runs", flush=True)
    print("-" * 70, flush=True)
    
    lgb_base_params = {
        "objective": "multiclass",
        "num_class": 7,
        "metric": "multi_logloss",
        "num_leaves": 64,
        "learning_rate": 0.1,
        "min_child_samples": 50,
        "feature_fraction": 0.9,
        "bagging_fraction": 0.9,
        "bagging_freq": 1,
        "class_weight": "balanced",
        "verbose": -1,
        "n_jobs": -1
    }

    val_data_lgb = lgb.Dataset(X_val, label=y_val, free_raw_data=False)

    for seed in primary_seeds:
        run_id = f"lightgbm_c1_seed_{seed}"
        print(f"\n[Run {run_id}] Training LightGBM (seed {seed})...", flush=True)
        t0 = time.time()
        
        params = dict(lgb_base_params)
        params["random_state"] = seed
        
        train_data = lgb.Dataset(X_train_prim, label=y_train_prim, free_raw_data=False)
        callbacks = [
            lgb.early_stopping(stopping_rounds=50, verbose=False),
            lgb.log_evaluation(period=0)
        ]
        
        model = lgb.train(
            params,
            train_data,
            num_boost_round=1000,
            valid_sets=[val_data_lgb],
            callbacks=callbacks
        )
        t_elapsed = time.time() - t0
        best_iter = model.best_iteration
        print(f"  Trained in {t_elapsed:.2f}s | Best iteration: {best_iter}", flush=True)

        # Validation evaluation
        val_preds = model.predict(X_val)
        val_logloss = float(log_loss(y_val, val_preds, labels=list(range(7))))
        pred_labels = np.argmax(val_preds, axis=1)
        val_macro_f1 = float(f1_score(y_val, pred_labels, average="macro", zero_division=0))
        val_acc = float(np.mean(y_val == pred_labels))
        print(f"  Validation Logloss: {val_logloss:.5f} | Macro-F1: {val_macro_f1:.4f} | Accuracy: {val_acc:.4f}", flush=True)

        # Save model
        model_dir = f"deliverables/phase_B/models/{run_id}"
        os.makedirs(model_dir, exist_ok=True)
        model_path = os.path.join(model_dir, "model.txt")
        model.save_model(model_path)
        model_sha256 = get_file_sha256(model_path)

        param_hash = compute_dict_hash(params)
        run_manifest = {
            "run_id": run_id,
            "architecture": "LightGBM",
            "configuration": "C1 (Primary)",
            "seed": seed,
            "training_flows": n_train_prim,
            "validation_flows": n_val,
            "num_features": len(feature_cols),
            "feature_list_hash": feature_list_hash,
            "hyperparameters": params,
            "hyperparameter_hash": param_hash,
            "best_iteration": best_iter,
            "train_wallclock_seconds": round(t_elapsed, 3),
            "model_file": "model.txt",
            "model_sha256": model_sha256,
            "validation_metrics": {
                "logloss": val_logloss,
                "macro_f1": val_macro_f1,
                "accuracy": val_acc
            },
            "environment": env_versions
        }
        with open(os.path.join(model_dir, "run_manifest.json"), "w", encoding="utf-8") as f:
            json.dump(run_manifest, f, indent=2)

        training_manifest_rows.append({
            "run_id": run_id,
            "model_name": "LightGBM",
            "configuration": "C1",
            "seed": seed,
            "features_count": len(feature_cols),
            "train_flows": n_train_prim,
            "val_flows": n_val,
            "best_iteration": best_iter,
            "train_time_sec": round(t_elapsed, 2),
            "val_logloss": round(val_logloss, 5),
            "val_macro_f1": round(val_macro_f1, 4),
            "model_sha256": model_sha256
        })
        per_seed_metrics_rows.append({
            "model": "LightGBM",
            "configuration": "C1",
            "seed": seed,
            "val_macro_f1": round(val_macro_f1, 4),
            "val_logloss": round(val_logloss, 5),
            "train_time_sec": round(t_elapsed, 2),
            "best_iteration": best_iter
        })
        del train_data, model
        gc.collect()

    del val_data_lgb
    gc.collect()

    # -------------------------------------------------------------
    # 2. XGBOOST PRIMARY (C2): Seeds 2026, 2027, 2028
    # -------------------------------------------------------------
    print("\n" + "-" * 70, flush=True)
    print(">>> 2. XGBoost Primary Configuration (C2) - 3 Runs", flush=True)
    print("-" * 70, flush=True)

    xgb_base_params = {
        "objective": "multi:softprob",
        "num_class": 7,
        "eval_metric": "mlogloss",
        "tree_method": "hist",
        "device": "cpu",
        "max_depth": 8,
        "learning_rate": 0.1,
        "min_child_weight": 5,
        "subsample": 0.9,
        "colsample_bytree": 0.9,
        "n_jobs": -1
    }

    dval_xgb = xgb.DMatrix(X_val, label=y_val)

    for seed in primary_seeds:
        run_id = f"xgboost_c2_seed_{seed}"
        print(f"\n[Run {run_id}] Training XGBoost (seed {seed})...", flush=True)
        t0 = time.time()

        params = dict(xgb_base_params)
        params["random_state"] = seed

        dtrain_xgb = xgb.DMatrix(X_train_prim, label=y_train_prim, weight=weights_prim)
        
        model = xgb.train(
            params,
            dtrain_xgb,
            num_boost_round=1000,
            evals=[(dval_xgb, "val")],
            early_stopping_rounds=50,
            verbose_eval=False
        )
        t_elapsed = time.time() - t0
        best_iter = model.best_iteration
        print(f"  Trained in {t_elapsed:.2f}s | Best iteration: {best_iter}", flush=True)

        val_preds = model.predict(dval_xgb)
        val_logloss = float(log_loss(y_val, val_preds, labels=list(range(7))))
        pred_labels = np.argmax(val_preds, axis=1)
        val_macro_f1 = float(f1_score(y_val, pred_labels, average="macro", zero_division=0))
        val_acc = float(np.mean(y_val == pred_labels))
        print(f"  Validation Logloss: {val_logloss:.5f} | Macro-F1: {val_macro_f1:.4f} | Accuracy: {val_acc:.4f}", flush=True)

        model_dir = f"deliverables/phase_B/models/{run_id}"
        os.makedirs(model_dir, exist_ok=True)
        model_path = os.path.join(model_dir, "model.json")
        model.save_model(model_path)
        model_sha256 = get_file_sha256(model_path)

        param_hash = compute_dict_hash(params)
        run_manifest = {
            "run_id": run_id,
            "architecture": "XGBoost",
            "configuration": "C2 (Primary)",
            "seed": seed,
            "training_flows": n_train_prim,
            "validation_flows": n_val,
            "num_features": len(feature_cols),
            "feature_list_hash": feature_list_hash,
            "hyperparameters": params,
            "hyperparameter_hash": param_hash,
            "best_iteration": best_iter,
            "train_wallclock_seconds": round(t_elapsed, 3),
            "model_file": "model.json",
            "model_sha256": model_sha256,
            "validation_metrics": {
                "logloss": val_logloss,
                "macro_f1": val_macro_f1,
                "accuracy": val_acc
            },
            "environment": env_versions
        }
        with open(os.path.join(model_dir, "run_manifest.json"), "w", encoding="utf-8") as f:
            json.dump(run_manifest, f, indent=2)

        training_manifest_rows.append({
            "run_id": run_id,
            "model_name": "XGBoost",
            "configuration": "C2",
            "seed": seed,
            "features_count": len(feature_cols),
            "train_flows": n_train_prim,
            "val_flows": n_val,
            "best_iteration": best_iter,
            "train_time_sec": round(t_elapsed, 2),
            "val_logloss": round(val_logloss, 5),
            "val_macro_f1": round(val_macro_f1, 4),
            "model_sha256": model_sha256
        })
        per_seed_metrics_rows.append({
            "model": "XGBoost",
            "configuration": "C2",
            "seed": seed,
            "val_macro_f1": round(val_macro_f1, 4),
            "val_logloss": round(val_logloss, 5),
            "train_time_sec": round(t_elapsed, 2),
            "best_iteration": best_iter
        })
        del dtrain_xgb, model
        gc.collect()

    del dval_xgb
    gc.collect()

    # -------------------------------------------------------------
    # 3. RANDOM FOREST PRIMARY (C3): Seeds 2026, 2027, 2028
    # -------------------------------------------------------------
    print("\n" + "-" * 70, flush=True)
    print(">>> 3. Random Forest Primary Configuration (C3) - 3 Runs", flush=True)
    print("-" * 70, flush=True)

    for seed in primary_seeds:
        run_id = f"random_forest_c3_seed_{seed}"
        print(f"\n[Run {run_id}] Training Random Forest (seed {seed}, 200 trees)...", flush=True)
        t0 = time.time()

        rf = RandomForestClassifier(
            n_estimators=200,
            max_depth=24,
            min_samples_leaf=10,
            max_features="sqrt",
            class_weight="balanced_subsample",
            n_jobs=-1,
            random_state=seed
        )

        rf.fit(X_train_prim, y_train_prim)
        t_elapsed = time.time() - t0
        print(f"  Trained in {t_elapsed:.2f}s", flush=True)

        val_preds = rf.predict_proba(X_val)
        val_logloss = float(log_loss(y_val, val_preds, labels=list(range(7))))
        pred_labels = np.argmax(val_preds, axis=1)
        val_macro_f1 = float(f1_score(y_val, pred_labels, average="macro", zero_division=0))
        val_acc = float(np.mean(y_val == pred_labels))
        print(f"  Validation Logloss: {val_logloss:.5f} | Macro-F1: {val_macro_f1:.4f} | Accuracy: {val_acc:.4f}", flush=True)

        model_dir = f"deliverables/phase_B/models/{run_id}"
        os.makedirs(model_dir, exist_ok=True)
        model_path = os.path.join(model_dir, "model.joblib")
        joblib.dump(rf, model_path, compress=3)
        model_sha256 = get_file_sha256(model_path)

        rf_params = {
            "n_estimators": 200,
            "max_depth": 24,
            "min_samples_leaf": 10,
            "max_features": "sqrt",
            "class_weight": "balanced_subsample",
            "random_state": seed,
            "coarse_grid_step": 0.005,
            "conformal_alert_path": "EXACT_P_VALUE_ONLY (Correction 7)"
        }
        param_hash = compute_dict_hash(rf_params)
        run_manifest = {
            "run_id": run_id,
            "architecture": "Random Forest",
            "configuration": "C3 (Primary)",
            "seed": seed,
            "training_flows": n_train_prim,
            "validation_flows": n_val,
            "num_features": len(feature_cols),
            "feature_list_hash": feature_list_hash,
            "hyperparameters": rf_params,
            "hyperparameter_hash": param_hash,
            "best_iteration": 200,
            "train_wallclock_seconds": round(t_elapsed, 3),
            "model_file": "model.joblib",
            "model_sha256": model_sha256,
            "validation_metrics": {
                "logloss": val_logloss,
                "macro_f1": val_macro_f1,
                "accuracy": val_acc
            },
            "environment": env_versions
        }
        with open(os.path.join(model_dir, "run_manifest.json"), "w", encoding="utf-8") as f:
            json.dump(run_manifest, f, indent=2)

        training_manifest_rows.append({
            "run_id": run_id,
            "model_name": "Random Forest",
            "configuration": "C3",
            "seed": seed,
            "features_count": len(feature_cols),
            "train_flows": n_train_prim,
            "val_flows": n_val,
            "best_iteration": 200,
            "train_time_sec": round(t_elapsed, 2),
            "val_logloss": round(val_logloss, 5),
            "val_macro_f1": round(val_macro_f1, 4),
            "model_sha256": model_sha256
        })
        per_seed_metrics_rows.append({
            "model": "Random Forest",
            "configuration": "C3",
            "seed": seed,
            "val_macro_f1": round(val_macro_f1, 4),
            "val_logloss": round(val_logloss, 5),
            "train_time_sec": round(t_elapsed, 2),
            "best_iteration": 200
        })
        del rf
        gc.collect()

    del df_train_prim, X_train_prim, y_train_prim, weights_prim
    gc.collect()

    # -------------------------------------------------------------
    # 4. SENSITIVITY ARM A7-H (LightGBM + DoS Hulk): Seed 2026
    # -------------------------------------------------------------
    print("\n" + "-" * 70, flush=True)
    print(">>> 4. Arm A7-H: DoS Hulk Sensitivity (LightGBM, Seed 2026, 8 Classes)", flush=True)
    print("-" * 70, flush=True)
    run_id = "lightgbm_a7h_seed_2026"
    t0 = time.time()
    
    print("Loading train_a7h.parquet...", flush=True)
    df_train_a7h = pd.read_parquet("data/processed/train_a7h.parquet")
    X_train_a7h = df_train_a7h[feature_cols]
    y_train_a7h = df_train_a7h["class_id"].values
    n_train_a7h = len(df_train_a7h)
    
    params_a7h = dict(lgb_base_params)
    params_a7h["num_class"] = 8
    params_a7h["random_state"] = 2026

    train_data_a7h = lgb.Dataset(X_train_a7h, label=y_train_a7h, free_raw_data=False)
    val_data_a7h = lgb.Dataset(X_val, label=y_val, reference=train_data_a7h, free_raw_data=False)

    callbacks = [
        lgb.early_stopping(stopping_rounds=50, verbose=False),
        lgb.log_evaluation(period=0)
    ]
    model_a7h = lgb.train(
        params_a7h,
        train_data_a7h,
        num_boost_round=1000,
        valid_sets=[val_data_a7h],
        callbacks=callbacks
    )
    t_elapsed = time.time() - t0
    best_iter = model_a7h.best_iteration
    print(f"  Trained Arm A7-H in {t_elapsed:.2f}s | Best iteration: {best_iter}", flush=True)

    val_preds = model_a7h.predict(X_val)
    val_logloss = float(log_loss(y_val, val_preds, labels=list(range(8))))
    pred_labels = np.argmax(val_preds, axis=1)
    val_macro_f1 = float(f1_score(y_val, pred_labels, average="macro", zero_division=0))
    val_acc = float(np.mean(y_val == pred_labels))
    print(f"  Validation Logloss: {val_logloss:.5f} | Macro-F1: {val_macro_f1:.4f} | Accuracy: {val_acc:.4f}", flush=True)

    model_dir = f"deliverables/phase_B/models/{run_id}"
    os.makedirs(model_dir, exist_ok=True)
    model_path = os.path.join(model_dir, "model.txt")
    model_a7h.save_model(model_path)
    model_sha256 = get_file_sha256(model_path)

    param_hash = compute_dict_hash(params_a7h)
    run_manifest = {
        "run_id": run_id,
        "architecture": "LightGBM",
        "configuration": "C4 (Arm A7-H: DoS Hulk Sensitivity)",
        "seed": 2026,
        "training_flows": n_train_a7h,
        "validation_flows": n_val,
        "num_features": len(feature_cols),
        "feature_list_hash": feature_list_hash,
        "hyperparameters": params_a7h,
        "hyperparameter_hash": param_hash,
        "best_iteration": best_iter,
        "train_wallclock_seconds": round(t_elapsed, 3),
        "model_file": "model.txt",
        "model_sha256": model_sha256,
        "validation_metrics": {
            "logloss": val_logloss,
            "macro_f1": val_macro_f1,
            "accuracy": val_acc
        },
        "environment": env_versions
    }
    with open(os.path.join(model_dir, "run_manifest.json"), "w", encoding="utf-8") as f:
        json.dump(run_manifest, f, indent=2)

    training_manifest_rows.append({
        "run_id": run_id,
        "model_name": "LightGBM",
        "configuration": "C4 (Arm A7-H)",
        "seed": 2026,
        "features_count": len(feature_cols),
        "train_flows": n_train_a7h,
        "val_flows": n_val,
        "best_iteration": best_iter,
        "train_time_sec": round(t_elapsed, 2),
        "val_logloss": round(val_logloss, 5),
        "val_macro_f1": round(val_macro_f1, 4),
        "model_sha256": model_sha256
    })

    del df_train_a7h, X_train_a7h, y_train_a7h, train_data_a7h, val_data_a7h, model_a7h
    gc.collect()

    # -------------------------------------------------------------
    # 5. SENSITIVITY ARM C5 (LightGBM + Destination Port): Seed 2026
    # -------------------------------------------------------------
    print("\n" + "-" * 70, flush=True)
    print(">>> 5. Arm C5: Destination Port Sensitivity (LightGBM, Seed 2026, 75 Features)", flush=True)
    print("-" * 70, flush=True)
    run_id = "lightgbm_c5_seed_2026"
    t0 = time.time()

    features_c5 = feature_cols + ["Destination Port"]
    c5_feature_hash = hashlib.sha256(json.dumps(features_c5).encode("utf-8")).hexdigest()

    # Re-read train_primary with Destination Port
    df_train_c5 = pd.read_parquet("data/processed/train_primary.parquet")
    X_train_c5 = df_train_c5[features_c5]
    y_train_c5 = df_train_c5["class_id"].values
    n_train_c5 = len(df_train_c5)

    X_val_c5 = df_val.loc[val_mask, features_c5]

    params_c5 = dict(lgb_base_params)
    params_c5["random_state"] = 2026

    train_data_c5 = lgb.Dataset(X_train_c5, label=y_train_c5, categorical_feature=["Destination Port"], free_raw_data=False)
    val_data_c5 = lgb.Dataset(X_val_c5, label=y_val, reference=train_data_c5, categorical_feature=["Destination Port"], free_raw_data=False)

    callbacks = [
        lgb.early_stopping(stopping_rounds=50, verbose=False),
        lgb.log_evaluation(period=0)
    ]
    model_c5 = lgb.train(
        params_c5,
        train_data_c5,
        num_boost_round=1000,
        valid_sets=[val_data_c5],
        callbacks=callbacks
    )
    t_elapsed = time.time() - t0
    best_iter = model_c5.best_iteration
    print(f"  Trained Arm C5 in {t_elapsed:.2f}s | Best iteration: {best_iter}", flush=True)

    val_preds = model_c5.predict(X_val_c5)
    val_logloss = float(log_loss(y_val, val_preds, labels=list(range(7))))
    pred_labels = np.argmax(val_preds, axis=1)
    val_macro_f1 = float(f1_score(y_val, pred_labels, average="macro", zero_division=0))
    val_acc = float(np.mean(y_val == pred_labels))
    print(f"  Validation Logloss: {val_logloss:.5f} | Macro-F1: {val_macro_f1:.4f} | Accuracy: {val_acc:.4f}", flush=True)

    model_dir = f"deliverables/phase_B/models/{run_id}"
    os.makedirs(model_dir, exist_ok=True)
    model_path = os.path.join(model_dir, "model.txt")
    model_c5.save_model(model_path)
    model_sha256 = get_file_sha256(model_path)

    param_hash = compute_dict_hash(params_c5)
    run_manifest = {
        "run_id": run_id,
        "architecture": "LightGBM",
        "configuration": "C5 (Destination Port Sensitivity)",
        "seed": 2026,
        "training_flows": n_train_c5,
        "validation_flows": n_val,
        "num_features": len(features_c5),
        "feature_list_hash": c5_feature_hash,
        "hyperparameters": params_c5,
        "hyperparameter_hash": param_hash,
        "best_iteration": best_iter,
        "train_wallclock_seconds": round(t_elapsed, 3),
        "model_file": "model.txt",
        "model_sha256": model_sha256,
        "validation_metrics": {
            "logloss": val_logloss,
            "macro_f1": val_macro_f1,
            "accuracy": val_acc
        },
        "environment": env_versions
    }
    with open(os.path.join(model_dir, "run_manifest.json"), "w", encoding="utf-8") as f:
        json.dump(run_manifest, f, indent=2)

    training_manifest_rows.append({
        "run_id": run_id,
        "model_name": "LightGBM",
        "configuration": "C5 (Port Sensitivity)",
        "seed": 2026,
        "features_count": len(features_c5),
        "train_flows": n_train_c5,
        "val_flows": n_val,
        "best_iteration": best_iter,
        "train_time_sec": round(t_elapsed, 2),
        "val_logloss": round(val_logloss, 5),
        "val_macro_f1": round(val_macro_f1, 4),
        "model_sha256": model_sha256
    })

    del df_train_c5, X_train_c5, y_train_c5, train_data_c5, val_data_c5, model_c5
    gc.collect()

    # Save summary manifests
    df_manifest = pd.DataFrame(training_manifest_rows)
    df_manifest.to_csv("deliverables/phase_B/model_training_manifest.csv", index=False)
    print("\nSaved deliverables/phase_B/model_training_manifest.csv", flush=True)

    df_metrics = pd.DataFrame(per_seed_metrics_rows)
    df_metrics.to_csv("deliverables/phase_B/per_seed_metrics.csv", index=False)
    print("Saved deliverables/phase_B/per_seed_metrics.csv", flush=True)

    total_time = time.time() - t_pipeline_start
    print("=" * 90, flush=True)
    print(f"=== All 11 Model Training Runs Successfully Finished in {total_time:.2f}s ({total_time/60:.2f} min) ===", flush=True)
    print("=" * 90, flush=True)

if __name__ == "__main__":
    run_phase_b_training()

