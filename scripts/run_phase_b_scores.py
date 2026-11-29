import os
import sys
sys.path.insert(0, os.path.abspath("."))
import json
import time
import hashlib
import gc
import pandas as pd
import numpy as np
import lightgbm as lgb
import xgboost as xgb
import joblib

sys.stdout.reconfigure(line_buffering=True)

def get_file_sha256(filepath):
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def generate_scores():
    print("=" * 90, flush=True)
    print("=== NIDS Phase B: Score Matrix Generation Pipeline ===", flush=True)
    print("=" * 90, flush=True)
    t0 = time.time()

    os.makedirs("deliverables/phase_B/scores", exist_ok=True)

    with open("data/processed/partition_metadata.json", "r", encoding="utf-8") as f:
        part_meta = json.load(f)
    feature_cols = part_meta["feature_cols"]
    features_c5 = feature_cols + ["Destination Port"]

    primary_classes = part_meta["primary_classes"]
    class_names_7 = [k for k, v in sorted(primary_classes.items(), key=lambda x: x[1])]
    col_names_7 = [f"score_{c.lower().replace('-', '_')}" for c in class_names_7]
    col_names_8 = col_names_7 + ["score_dos_hulk"]

    score_manifest_rows = []

    # 1. Load Partitions
    print("Loading Validation set...", flush=True)
    df_val = pd.read_parquet("data/processed/val.parquet")
    X_val = df_val[feature_cols]
    X_val_c5 = df_val[features_c5]

    print("Loading Calibration set...", flush=True)
    df_cal = pd.read_parquet("data/processed/cal.parquet")
    X_cal = df_cal[feature_cols]
    X_cal_c5 = df_cal[features_c5]

    print("Loading Test set...", flush=True)
    df_test = pd.read_parquet("data/processed/test.parquet")
    X_test = df_test[feature_cols]
    X_test_c5 = df_test[features_c5]

    print("Loading Holdout set...", flush=True)
    df_ho = pd.read_parquet("data/processed/holdout.parquet")
    X_ho = df_ho[feature_cols]
    X_ho_c5 = df_ho[features_c5]

    # Models list
    primary_models = [
        ("lightgbm_c1_seed_2026", "LightGBM", "model.txt"),
        ("lightgbm_c1_seed_2027", "LightGBM", "model.txt"),
        ("lightgbm_c1_seed_2028", "LightGBM", "model.txt"),
        ("xgboost_c2_seed_2026", "XGBoost", "model.json"),
        ("xgboost_c2_seed_2027", "XGBoost", "model.json"),
        ("xgboost_c2_seed_2028", "XGBoost", "model.json"),
        ("random_forest_c3_seed_2026", "Random Forest", "model.joblib"),
        ("random_forest_c3_seed_2027", "Random Forest", "model.joblib"),
        ("random_forest_c3_seed_2028", "Random Forest", "model.joblib")
    ]

    # ---------------------------------------------------------
    # SCORE GENERATION: PRIMARY MODELS (9 RUNS)
    # ---------------------------------------------------------
    for run_id, arch, model_filename in primary_models:
        model_dir = f"deliverables/phase_B/models/{run_id}"
        model_path = os.path.join(model_dir, model_filename)
        assert os.path.exists(model_path), f"Missing model at {model_path}"
        print(f"\n[Scoring] Run: {run_id} ({arch})...", flush=True)
        t_model_start = time.time()

        # Load model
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

        # 1. Validation Scores
        val_preds = predict_fn(X_val)
        df_val_scores = pd.DataFrame(val_preds, columns=col_names_7, index=df_val.index)
        df_val_scores["true_label"] = df_val["norm_label"]
        df_val_scores["class_id"] = df_val["class_id"]
        df_val_scores["window_id"] = df_val["window_id"]
        df_val_scores["day"] = df_val["day"]
        val_out = f"deliverables/phase_B/scores/{run_id}_val_scores.parquet"
        df_val_scores.to_parquet(val_out, index=False)
        val_sha = get_file_sha256(val_out)
        del df_val_scores

        # 2. Calibration Scores
        cal_preds = predict_fn(X_cal)
        df_cal_scores = pd.DataFrame(cal_preds, columns=col_names_7, index=df_cal.index)
        df_cal_scores["true_label"] = df_cal["norm_label"]
        df_cal_scores["class_id"] = df_cal["class_id"]
        df_cal_scores["window_id"] = df_cal["window_id"]
        df_cal_scores["day"] = df_cal["day"]
        cal_out = f"deliverables/phase_B/scores/{run_id}_cal_scores.parquet"
        df_cal_scores.to_parquet(cal_out, index=False)
        cal_sha = get_file_sha256(cal_out)
        del df_cal_scores

        # 3. Test Scores
        test_preds = predict_fn(X_test)
        df_test_scores = pd.DataFrame(test_preds, columns=col_names_7, index=df_test.index)
        df_test_scores["true_label"] = df_test["norm_label"]
        df_test_scores["class_id"] = df_test["class_id"]
        df_test_scores["window_id"] = df_test["window_id"]
        df_test_scores["day"] = df_test["day"]
        test_out = f"deliverables/phase_B/scores/{run_id}_test_scores.parquet"
        df_test_scores.to_parquet(test_out, index=False)
        test_sha = get_file_sha256(test_out)
        del df_test_scores

        # 4. Holdout Scores
        ho_preds = predict_fn(X_ho)
        df_ho_scores = pd.DataFrame(ho_preds, columns=col_names_7, index=df_ho.index)
        df_ho_scores["true_label"] = df_ho["norm_label"]
        df_ho_scores["class_id"] = df_ho["class_id"]
        df_ho_scores["window_id"] = df_ho["window_id"]
        df_ho_scores["day"] = df_ho["day"]
        ho_out = f"deliverables/phase_B/scores/{run_id}_holdout_scores.parquet"
        df_ho_scores.to_parquet(ho_out, index=False)
        ho_sha = get_file_sha256(ho_out)
        del df_ho_scores

        del model
        gc.collect()

        t_elapsed = time.time() - t_model_start
        print(f"  Scored val, cal, test, holdout in {t_elapsed:.2f}s", flush=True)

        score_manifest_rows.append({
            "run_id": run_id,
            "architecture": arch,
            "partition": "VALIDATION",
            "rows": len(df_val),
            "score_file": os.path.basename(val_out),
            "sha256": val_sha
        })
        score_manifest_rows.append({
            "run_id": run_id,
            "architecture": arch,
            "partition": "CALIBRATION",
            "rows": len(df_cal),
            "score_file": os.path.basename(cal_out),
            "sha256": cal_sha
        })
        score_manifest_rows.append({
            "run_id": run_id,
            "architecture": arch,
            "partition": "TEST",
            "rows": len(df_test),
            "score_file": os.path.basename(test_out),
            "sha256": test_sha
        })
        score_manifest_rows.append({
            "run_id": run_id,
            "architecture": arch,
            "partition": "HOLDOUT",
            "rows": len(df_ho),
            "score_file": os.path.basename(ho_out),
            "sha256": ho_sha
        })

    # ---------------------------------------------------------
    # SCORE GENERATION: SENSITIVITY RUN 10 (ARM A7-H)
    # ---------------------------------------------------------
    print("\n[Scoring] Run: lightgbm_a7h_seed_2026 (Arm A7-H, 8 Classes)...", flush=True)
    t_model_start = time.time()
    m_a7h = lgb.Booster(model_file="deliverables/phase_B/models/lightgbm_a7h_seed_2026/model.txt")
    test_preds_a7h = m_a7h.predict(X_test)
    df_test_a7h = pd.DataFrame(test_preds_a7h, columns=col_names_8, index=df_test.index)
    df_test_a7h["true_label"] = df_test["norm_label"]
    df_test_a7h["window_id"] = df_test["window_id"]
    df_test_a7h["day"] = df_test["day"]
    a7h_out = "deliverables/phase_B/scores/lightgbm_a7h_seed_2026_test_scores.parquet"
    df_test_a7h.to_parquet(a7h_out, index=False)
    a7h_sha = get_file_sha256(a7h_out)
    del df_test_a7h, m_a7h
    gc.collect()
    print(f"  Scored Arm A7-H test in {time.time()-t_model_start:.2f}s", flush=True)
    score_manifest_rows.append({
        "run_id": "lightgbm_a7h_seed_2026",
        "architecture": "LightGBM",
        "partition": "TEST",
        "rows": len(df_test),
        "score_file": os.path.basename(a7h_out),
        "sha256": a7h_sha
    })

    # ---------------------------------------------------------
    # SCORE GENERATION: SENSITIVITY RUN 11 (ARM C5)
    # ---------------------------------------------------------
    print("\n[Scoring] Run: lightgbm_c5_seed_2026 (Arm C5, 75 Features)...", flush=True)
    t_model_start = time.time()
    m_c5 = lgb.Booster(model_file="deliverables/phase_B/models/lightgbm_c5_seed_2026/model.txt")
    test_preds_c5 = m_c5.predict(X_test_c5)
    df_test_c5 = pd.DataFrame(test_preds_c5, columns=col_names_7, index=df_test.index)
    df_test_c5["true_label"] = df_test["norm_label"]
    df_test_c5["window_id"] = df_test["window_id"]
    df_test_c5["day"] = df_test["day"]
    c5_out = "deliverables/phase_B/scores/lightgbm_c5_seed_2026_test_scores.parquet"
    df_test_c5.to_parquet(c5_out, index=False)
    c5_sha = get_file_sha256(c5_out)
    del df_test_c5, m_c5
    gc.collect()
    print(f"  Scored Arm C5 test in {time.time()-t_model_start:.2f}s", flush=True)
    score_manifest_rows.append({
        "run_id": "lightgbm_c5_seed_2026",
        "architecture": "LightGBM",
        "partition": "TEST",
        "rows": len(df_test),
        "score_file": os.path.basename(c5_out),
        "sha256": c5_sha
    })

    # Save manifest
    df_score_manifest = pd.DataFrame(score_manifest_rows)
    manifest_csv = "deliverables/phase_B/score_manifest.csv"
    df_score_manifest.to_csv(manifest_csv, index=False)
    print(f"\nSaved score manifest ({len(df_score_manifest)} entries) at {manifest_csv}", flush=True)
    print(f"=== Score Matrix Generation Pipeline Completed in {time.time()-t0:.2f}s ===", flush=True)

if __name__ == "__main__":
    generate_scores()

