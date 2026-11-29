"""
Task 1: Model Artifact Verification and Prediction Check Script.
1. Locates all 11 model artifacts.
2. Identifies configuration, seeds, training status, saved paths.
3. Loads each model successfully.
4. Locates all saved prediction/score matrices.
5. Verifies SHA-256 hashes against artifact_sha256_manifest.txt.
6. Generates fresh predictions from the saved models and compares with saved scores (without retraining).
"""

import os
import sys
import json
import hashlib
import time
import pandas as pd
import numpy as np
import lightgbm as lgb
import xgboost as xgb
import joblib

def get_file_sha256(filepath):
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def verify_artifacts():
    print("=" * 80)
    print("TASK 1: MODEL ARTIFACT AND PREDICTION VERIFICATION")
    print("=" * 80)
    
    with open("data/processed/partition_metadata.json", "r", encoding="utf-8") as f:
        part_meta = json.load(f)
    feature_cols = part_meta["feature_cols"]
    features_c5 = feature_cols + ["Destination Port"]
    
    # Load manifest hashes
    manifest_hashes = {}
    with open("deliverables/phase_B/artifact_sha256_manifest.txt", "r", encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split(maxsplit=1)
            if len(parts) == 2:
                sha, relpath = parts
                relpath = relpath.replace("\\", "/")
                manifest_hashes[relpath] = sha
                
    models_info = [
        # Primary LightGBM
        ("lightgbm_c1_seed_2026", "LightGBM", "C1", 2026, 74, "model.txt"),
        ("lightgbm_c1_seed_2027", "LightGBM", "C1", 2027, 74, "model.txt"),
        ("lightgbm_c1_seed_2028", "LightGBM", "C1", 2028, 74, "model.txt"),
        # Primary XGBoost
        ("xgboost_c2_seed_2026", "XGBoost", "C2", 2026, 74, "model.json"),
        ("xgboost_c2_seed_2027", "XGBoost", "C2", 2027, 74, "model.json"),
        ("xgboost_c2_seed_2028", "XGBoost", "C2", 2028, 74, "model.json"),
        # Primary Random Forest
        ("random_forest_c3_seed_2026", "Random Forest", "C3", 2026, 74, "model.joblib"),
        ("random_forest_c3_seed_2027", "Random Forest", "C3", 2027, 74, "model.joblib"),
        ("random_forest_c3_seed_2028", "Random Forest", "C3", 2028, 74, "model.joblib"),
        # Sensitivity LightGBM
        ("lightgbm_a7h_seed_2026", "LightGBM", "C4 (Arm A7-H)", 2026, 74, "model.txt"),
        ("lightgbm_c5_seed_2026", "LightGBM", "C5 (Port Sens)", 2026, 75, "model.txt"),
    ]
    
    # Check data for fresh prediction comparison: use holdout and val
    print("\nLoading validation and holdout sets for fresh inference comparison...")
    df_val = pd.read_parquet("data/processed/val.parquet")
    df_ho = pd.read_parquet("data/processed/holdout.parquet")
    df_test_sample = pd.read_parquet("data/processed/test.parquet").head(1000)
    
    X_val = df_val[feature_cols]
    X_ho = df_ho[feature_cols]
    X_test_sample = df_test_sample[feature_cols]
    
    X_val_c5 = df_val[features_c5]
    X_test_sample_c5 = df_test_sample[features_c5]
    
    model_audit_results = []
    
    for run_id, arch, config, seed, n_feat, model_fname in models_info:
        model_path = f"deliverables/phase_B/models/{run_id}/{model_fname}"
        manifest_path = f"deliverables/phase_B/models/{run_id}/run_manifest.json"
        
        print(f"\n--- Checking Model: {run_id} ({arch}, Config {config}, Seed {seed}) ---")
        assert os.path.exists(model_path), f"Missing model binary: {model_path}"
        assert os.path.exists(manifest_path), f"Missing run manifest: {manifest_path}"
        
        # Hash check
        actual_sha = get_file_sha256(model_path)
        manifest_key = f"models/{run_id}/{model_fname}"
        expected_sha = manifest_hashes.get(manifest_key, None)
        sha_match = (actual_sha == expected_sha)
        print(f"  Model File: {model_path} ({os.path.getsize(model_path):,} bytes)")
        print(f"  SHA256: {actual_sha} (Matches manifest: {sha_match})")
        
        with open(manifest_path, "r", encoding="utf-8") as f:
            run_meta = json.load(f)
            
        # Load model and verify loading
        t0 = time.time()
        load_success = False
        load_err = None
        try:
            if arch == "LightGBM":
                model = lgb.Booster(model_file=model_path)
                predict_fn = lambda X: model.predict(X)
            elif arch == "XGBoost":
                model = xgb.Booster()
                model.load_model(model_path)
                predict_fn = lambda X: model.predict(xgb.DMatrix(X))
            elif arch == "Random Forest":
                model = joblib.load(model_path)
                predict_fn = lambda X: model.predict_proba(X)
            load_success = True
        except Exception as e:
            load_err = str(e)
            print(f"  LOAD ERROR: {e}")
            
        load_time = time.time() - t0
        print(f"  Load Success: {load_success} in {load_time:.2f}s")
        
        # Verify predictions against saved score matrices
        pred_comparison = {}
        if load_success:
            score_cols_7 = ["score_benign", "score_ftp_brute", "score_dos_slowloris", 
                            "score_dos_slowhttptest", "score_dos_goldeneye", "score_web", "score_bot"]
            
            if config.startswith("C1") or config.startswith("C2") or config.startswith("C3"):
                # Check holdout scores
                ho_score_path = f"deliverables/phase_B/scores/{run_id}_holdout_scores.parquet"
                if os.path.exists(ho_score_path):
                    df_saved_ho = pd.read_parquet(ho_score_path)
                    fresh_ho_preds = predict_fn(X_ho)
                    max_diff_ho = np.max(np.abs(df_saved_ho[score_cols_7].values - fresh_ho_preds))
                    pred_comparison["holdout"] = {
                        "saved_file": ho_score_path,
                        "rows": len(df_saved_ho),
                        "max_abs_diff": float(max_diff_ho),
                        "exact_match": bool(max_diff_ho < 1e-6)
                    }
                    print(f"  Holdout score reproduction: max diff = {max_diff_ho:.2e} (Match: {max_diff_ho < 1e-6})")
                    
                # Check validation scores
                val_score_path = f"deliverables/phase_B/scores/{run_id}_val_scores.parquet"
                if os.path.exists(val_score_path):
                    df_saved_val = pd.read_parquet(val_score_path)
                    fresh_val_preds = predict_fn(X_val)
                    max_diff_val = np.max(np.abs(df_saved_val[score_cols_7].values - fresh_val_preds))
                    pred_comparison["val"] = {
                        "saved_file": val_score_path,
                        "rows": len(df_saved_val),
                        "max_abs_diff": float(max_diff_val),
                        "exact_match": bool(max_diff_val < 1e-6)
                    }
                    print(f"  Validation score reproduction: max diff = {max_diff_val:.2e} (Match: {max_diff_val < 1e-6})")
                    
            elif config.startswith("C4"): # Arm A7-H (8 classes)
                test_score_path = f"deliverables/phase_B/scores/{run_id}_test_scores.parquet"
                if os.path.exists(test_score_path):
                    score_cols_8 = score_cols_7 + ["score_dos_hulk"]
                    df_saved_test = pd.read_parquet(test_score_path).head(1000)
                    fresh_test_preds = predict_fn(X_test_sample)
                    max_diff_test = np.max(np.abs(df_saved_test[score_cols_8].values - fresh_test_preds))
                    pred_comparison["test_sample"] = {
                        "saved_file": test_score_path,
                        "sample_rows": 1000,
                        "max_abs_diff": float(max_diff_test),
                        "exact_match": bool(max_diff_test < 1e-6)
                    }
                    print(f"  A7-H Test sample score reproduction: max diff = {max_diff_test:.2e} (Match: {max_diff_test < 1e-6})")
                    
            elif config.startswith("C5"): # Port Sensitivity
                test_score_path = f"deliverables/phase_B/scores/{run_id}_test_scores.parquet"
                if os.path.exists(test_score_path):
                    df_saved_test = pd.read_parquet(test_score_path).head(1000)
                    fresh_test_preds = predict_fn(X_test_sample_c5)
                    max_diff_test = np.max(np.abs(df_saved_test[score_cols_7].values - fresh_test_preds))
                    pred_comparison["test_sample"] = {
                        "saved_file": test_score_path,
                        "sample_rows": 1000,
                        "max_abs_diff": float(max_diff_test),
                        "exact_match": bool(max_diff_test < 1e-6)
                    }
                    print(f"  C5 Test sample score reproduction: max diff = {max_diff_test:.2e} (Match: {max_diff_test < 1e-6})")

        model_audit_results.append({
            "run_id": run_id,
            "architecture": arch,
            "configuration": config,
            "seed": seed,
            "features_count": n_feat,
            "model_path": model_path,
            "model_bytes": os.path.getsize(model_path),
            "sha256": actual_sha,
            "sha256_match_manifest": sha_match,
            "load_success": load_success,
            "load_time_sec": load_time,
            "run_manifest": run_meta,
            "prediction_reproduction": pred_comparison
        })
        
    with open("deliverables/phase_B/model_artifact_verification_results.json", "w", encoding="utf-8") as f:
        json.dump(model_audit_results, f, indent=2)
    print("\nSaved artifact audit to deliverables/phase_B/model_artifact_verification_results.json")

if __name__ == "__main__":
    verify_artifacts()

