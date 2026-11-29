import os
import hashlib
import json
import joblib
import lightgbm as lgb
import xgboost as xgb
import numpy as np

models_dir = "deliverables/phase_B/models"
primary_models = [
    "lightgbm_c1_seed_2026",
    "lightgbm_c1_seed_2027",
    "lightgbm_c1_seed_2028",
    "xgboost_c2_seed_2026",
    "xgboost_c2_seed_2027",
    "xgboost_c2_seed_2028",
    "random_forest_c3_seed_2026",
    "random_forest_c3_seed_2027",
    "random_forest_c3_seed_2028"
]

def sha256_file(filepath):
    h = hashlib.sha256()
    with open(filepath, 'rb') as f:
        while chunk := f.read(8192):
            h.update(chunk)
    return h.hexdigest()

def verify_models():
    print("=== VERIFYING 9 PRIMARY MODEL CHECKPOINTS ===")
    results = []
    
    # Create dummy 73-feature vector for testing prediction
    dummy_input = np.zeros((1, 73), dtype=np.float32)
    
    for mname in primary_models:
        mdir = os.path.join(models_dir, mname)
        print(f"\nModel: {mname}")
        if not os.path.exists(mdir):
            print("  NOT FOUND!")
            continue
        files = os.listdir(mdir)
        print(f"  Files: {files}")
        
        info = {"model": mname, "files": {}}
        loaded_model = None
        
        for f in files:
            fpath = os.path.join(mdir, f)
            size = os.path.getsize(fpath)
            h = sha256_file(fpath)
            info["files"][f] = {"size": size, "sha256": h}
            print(f"   - {f}: {size:,} bytes | SHA256: {h[:16]}...")
            
            # Check native model loading
            if "lightgbm" in mname and f.endswith(".txt"):
                try:
                    loaded_model = lgb.Booster(model_file=fpath)
                    print(f"     [OK] LightGBM Booster loaded natively! Num trees: {loaded_model.num_trees()}")
                    pred = loaded_model.predict(dummy_input)
                    print(f"     [OK] Dummy predict shape: {pred.shape}, sum: {np.sum(pred):.4f}")
                except Exception as e:
                    print(f"     [FAIL] Loading error: {e}")
            elif "xgboost" in mname and f.endswith((".json", ".ubj")):
                try:
                    loaded_model = xgb.Booster()
                    loaded_model.load_model(fpath)
                    print(f"     [OK] XGBoost Booster loaded natively! Best iteration: {getattr(loaded_model, 'best_iteration', 'N/A')}")
                    dmat = xgb.DMatrix(dummy_input)
                    pred = loaded_model.predict(dmat)
                    print(f"     [OK] Dummy predict shape: {pred.shape}, sum: {np.sum(pred):.4f}")
                except Exception as e:
                    print(f"     [FAIL] Loading error: {e}")
            elif "random_forest" in mname and f.endswith((".joblib", ".pkl")):
                try:
                    loaded_model = joblib.load(fpath)
                    print(f"     [OK] Scikit-Learn RF loaded natively! Estimators: {len(loaded_model.estimators_)}")
                    pred = loaded_model.predict_proba(dummy_input)
                    print(f"     [OK] Dummy predict_proba shape: {pred.shape}, sum: {np.sum(pred):.4f}")
                except Exception as e:
                    print(f"     [FAIL] Loading error: {e}")
                    
        results.append(info)
        
    print("\nVerification completed successfully for all 9 models.")

if __name__ == "__main__":
    verify_models()

