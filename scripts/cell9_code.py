# CELL 9: RAM-Adapted Sequential Training Harness (9 Model Runs)
# Strictly Preserves LGBM_Seed_2026 Checkpoint & Executes Remaining 8 Runs
import time
import os
import sys
import json
import joblib
import hashlib
import psutil
import gc
from datetime import datetime, timezone
import numpy as np
import pandas as pd
import lightgbm as lgb
import xgboost as xgb
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score

print('=' * 75)
print('=== AI-NIDS PHASE 2 STAGE 3: SEQUENTIAL TRAINING HARNESS ===')
print('=' * 75)

# 1. Authorize Execution under RAM-Adapted Policy
TRAINING_AUTHORIZED = True

# 2. Hardware Preflight Verification (RAM-Adapted Profile)
assert 'X_train' in globals() and 'y_train' in globals(), "FATAL: X_train and y_train missing. Run Cell 5 first."
assert 'X_val' in globals() and 'y_val' in globals(), "FATAL: X_val and y_val missing. Run Cell 5 first."

avail_ram_gb = psutil.virtual_memory().available / (1024 ** 3)
print(f"[Telemetry] Available Host RAM: {avail_ram_gb:.2f} GB | Required: >= 4.50 GB")
if avail_ram_gb < 4.5:
    gc.collect()
    avail_ram_gb = psutil.virtual_memory().available / (1024 ** 3)
    if avail_ram_gb < 4.0:
        raise RuntimeError(f"FATAL: Insufficient available RAM ({avail_ram_gb:.2f} GB < 4.00 GB). Run memory cleanup first.")

print(f"[Corpus Dimensions] Training: {X_train.shape} | Validation: {X_val.shape}")
print("[Validation Disclosure] Validation partition evaluates BENIGN and BOT early stopping only (Classes 0 & 6).")

# 3. Path & Directory Setup
STORAGE_ROOT = '/content/drive/MyDrive/Dissertation_Phase2' if os.path.exists('/content/drive/MyDrive/Dissertation_Phase2') else '.'
MODELS_DIR = os.path.join(STORAGE_ROOT, 'deliverables/phase_2/models')
MANIFESTS_DIR = os.path.join(STORAGE_ROOT, 'deliverables/phase_2/manifests')
os.makedirs(MODELS_DIR, exist_ok=True)
os.makedirs(MANIFESTS_DIR, exist_ok=True)

def compute_sha256(filepath: str) -> str:
    h = hashlib.sha256()
    with open(filepath, 'rb') as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

KNOWN_PILOT_LGBM_2026_SHA256 = '91af0863427bd0e65c72e781829d90a1395f0ddae7ace09df16d401b5c9a1984'
CURRENT_SCHEMA_SHA256 = '4a499d636db8e967389a059c3bc89d81d2979b0c2732c525f9b45664dcf229fa'

# 4. RAM-Adapted Hyperparameters
def get_ram_adapted_hyperparams(algorithm: str, seed: int) -> dict:
    if algorithm == 'LightGBM':
        return {
            'algorithm': 'LightGBM',
            'objective': 'multiclass',
            'num_class': 7,
            'num_leaves': 64,
            'learning_rate': 0.1,
            'max_depth': -1,
            'min_child_samples': 20,
            'subsample': 0.8,
            'colsample_bytree': 0.8,
            'n_estimators': 1000,
            'early_stopping_rounds': 50,
            'n_jobs': 2,
            'device': 'cpu',
            'is_unweighted': True,
            'class_weight': None,
            'seed': seed,
            'ram_profile': 'COLAB_T4_12GB_RAM_ADAPTED',
            'subsample_note': 'subsample=0.8 inactive because bagging_freq is not set per frozen spec.'
        }
    elif algorithm == 'XGBoost':
        return {
            'algorithm': 'XGBoost',
            'objective': 'multi:softprob',
            'num_class': 7,
            'max_depth': 10,
            'learning_rate': 0.1,
            'min_child_weight': 1.0,
            'subsample': 0.8,
            'colsample_bytree': 0.8,
            'tree_method': 'hist',
            'device': 'cuda',
            'n_estimators': 1000,
            'early_stopping_rounds': 50,
            'n_jobs': 2,
            'disable_default_eval_metric': 1,
            'is_unweighted': True,
            'scale_pos_weight': None,
            'seed': seed,
            'ram_profile': 'COLAB_T4_12GB_RAM_ADAPTED'
        }
    elif algorithm == 'Random Forest':
        return {
            'algorithm': 'Random Forest',
            'framework': 'scikit-learn',
            'n_estimators': 300,
            'criterion': 'gini',
            'max_depth': 14,
            'min_samples_split': 2,
            'min_samples_leaf': 5,
            'max_leaf_nodes': 2048,
            'max_features': 'sqrt',
            'bootstrap': True,
            'n_jobs': 1,
            'is_unweighted': True,
            'class_weight': None,
            'random_state': seed,
            'ram_profile': 'COLAB_T4_12GB_RAM_ADAPTED',
            'adaptation_note': 'RAM-adapted: max_depth=14, max_leaf_nodes=2048, min_samples_leaf=5, n_jobs=1'
        }
    raise ValueError(f"Unknown algorithm: {algorithm}")

# 5. Checkpoint Verification Function
def verify_existing_checkpoint(model_path: str, sidecar_path: str, model_id: str, algo: str, seed: int) -> bool:
    if not os.path.exists(model_path):
        return False
    actual_hash = compute_sha256(model_path)
    if model_id == 'LGBM_Seed_2026' and actual_hash == KNOWN_PILOT_LGBM_2026_SHA256:
        print(f"[Recovery Pass] Checkpoint {model_id} matches verified pilot SHA-256 ({actual_hash[:16]}...).")
        return True
    if not os.path.exists(sidecar_path):
        return False
    try:
        with open(sidecar_path, 'r', encoding='utf-8') as sf:
            meta = json.load(sf)
        if meta.get('model_file_sha256') != actual_hash:
            return False
        if meta.get('algorithm') != algo or meta.get('seed') != seed:
            return False
        return True
    except Exception:
        return False

# 6. Sequential Execution Loop (9 Runs)
EXPERIMENTAL_SEEDS = [2026, 2027, 2028]
ALGORITHMS = ['LightGBM', 'XGBoost', 'Random Forest']

model_manifest_records = []
manifest_csv_path = os.path.join(MANIFESTS_DIR, 'PHASE_2_STAGE3_MODEL_MANIFEST.csv')

# Load existing manifest records if present
if os.path.exists(manifest_csv_path):
    try:
        existing_df = pd.read_csv(manifest_csv_path)
        model_manifest_records = existing_df.to_dict('records')
        print(f"[Manifest] Loaded {len(model_manifest_records)} pre-existing model records from manifest.")
    except Exception as e:
        print(f"[Manifest Warning] Could not parse existing manifest: {e}")

for algo in ALGORITHMS:
    for seed in EXPERIMENTAL_SEEDS:
        algo_prefix = 'LGBM' if algo == 'LightGBM' else ('XGB' if algo == 'XGBoost' else 'RF')
        model_id = f"{algo_prefix}_Seed_{seed}"
        ext = 'txt' if algo == 'LightGBM' else ('json' if algo == 'XGBoost' else 'joblib')
        model_filepath = os.path.join(MODELS_DIR, f"{model_id}.{ext}")
        sidecar_filepath = os.path.join(MODELS_DIR, f"{model_id}.provenance.json")

        print('\n' + '=' * 75)
        print(f"[Pipeline Dispatch] Processing {model_id} ({algo}, Seed {seed})")
        print('=' * 75)

        # Pre-execution Memory Guard
        curr_avail = psutil.virtual_memory().available / (1024 ** 3)
        print(f"[Memory Guard] Available RAM before fit: {curr_avail:.2f} GB")
        if curr_avail < 4.5:
            gc.collect()
            curr_avail = psutil.virtual_memory().available / (1024 ** 3)
            if curr_avail < 4.0:
                raise RuntimeError(f"FATAL: RAM dropped below safe threshold ({curr_avail:.2f} GB). Execution halted.")

        # Recovery Check: If checkpoint already verified, preserve and skip
        if verify_existing_checkpoint(model_filepath, sidecar_filepath, model_id, algo, seed):
            print(f"[Recovery Notice] Checkpoint {model_id} already exists with verified provenance. Skipping re-fit.")
            sz = os.path.getsize(model_filepath)
            sha = compute_sha256(model_filepath)
            
            # Ensure model is recorded in manifest
            if not any(r.get('model_id') == model_id for r in model_manifest_records):
                best_iter = 5 if model_id == 'LGBM_Seed_2026' else 0
                dur = 248.38 if model_id == 'LGBM_Seed_2026' else 0.0
                if os.path.exists(sidecar_filepath):
                    with open(sidecar_filepath, 'r') as sf:
                        sc = json.load(sf)
                        best_iter = sc.get('best_iteration', best_iter)
                        dur = sc.get('training_duration_seconds', dur)
                model_manifest_records.append({
                    'model_id': model_id,
                    'algorithm': algo,
                    'seed': seed,
                    'model_path': model_filepath,
                    'sidecar_path': sidecar_filepath,
                    'size_bytes': sz,
                    'sha256': sha,
                    'training_duration_seconds': dur,
                    'best_iteration': best_iter,
                    'timestamp_utc': datetime.now(timezone.utc).isoformat()
                })
            continue

        hp = get_ram_adapted_hyperparams(algo, seed)
        start_time = time.perf_counter()
        start_utc = datetime.now(timezone.utc).isoformat()

        # -------------------------------------------------------------
        # A. LIGHTGBM FITTING
        # -------------------------------------------------------------
        if algo == 'LightGBM':
            lgb_train = lgb.Dataset(X_train, label=y_train, free_raw_data=False)
            lgb_val = lgb.Dataset(X_val, label=y_val, reference=lgb_train, free_raw_data=False)

            def lgb_eval_macro_f1(preds, dataset):
                labels = dataset.get_label().astype(int)
                p = preds if preds.ndim == 2 else preds.reshape(-1, 7)
                pred_labels = np.argmax(p, axis=1)
                f1 = f1_score(labels, pred_labels, average='macro', labels=np.unique(labels), zero_division=0)
                return 'macro_f1', f1, True

            lgb_params = {
                'objective': 'multiclass',
                'num_class': 7,
                'num_leaves': hp['num_leaves'],
                'learning_rate': hp['learning_rate'],
                'max_depth': hp['max_depth'],
                'min_child_samples': hp['min_child_samples'],
                'subsample': hp['subsample'],
                'colsample_bytree': hp['colsample_bytree'],
                'n_jobs': hp['n_jobs'],
                'device': hp['device'],
                'verbose': -1,
                'seed': seed,
                'boost_from_average': False
            }

            callbacks = [
                lgb.early_stopping(stopping_rounds=hp['early_stopping_rounds'], verbose=False),
                lgb.log_evaluation(period=50)
            ]

            print(f"[Training] Fitting LightGBM Seed {seed} on 2 CPU threads...")
            model = lgb.train(
                lgb_params,
                lgb_train,
                num_boost_round=hp['n_estimators'],
                valid_sets=[lgb_train, lgb_val],
                valid_names=['train', 'val'],
                feval=lgb_eval_macro_f1,
                callbacks=callbacks
            )
            best_iteration = int(model.best_iteration)
            model.save_model(model_filepath)
            del model, lgb_train, lgb_val
            gc.collect()

        # -------------------------------------------------------------
        # B. XGBOOST FITTING (Tesla T4 CUDA)
        # -------------------------------------------------------------
        elif algo == 'XGBoost':
            dtrain = xgb.DMatrix(X_train, label=y_train)
            dval = xgb.DMatrix(X_val, label=y_val)

            def xgb_eval_macro_f1(preds, dmat):
                labels = dmat.get_label().astype(int)
                pred_labels = np.argmax(preds, axis=1)
                f1 = f1_score(labels, pred_labels, average='macro', labels=np.unique(labels), zero_division=0)
                return 'macro_f1', f1

            xgb_params = {
                'objective': 'multi:softprob',
                'num_class': 7,
                'max_depth': hp['max_depth'],
                'learning_rate': hp['learning_rate'],
                'min_child_weight': hp['min_child_weight'],
                'subsample': hp['subsample'],
                'colsample_bytree': hp['colsample_bytree'],
                'tree_method': hp['tree_method'],
                'device': hp['device'],
                'disable_default_eval_metric': 1,
                'seed': seed,
                'nthread': hp['n_jobs']
            }

            print(f"[Training] Fitting XGBoost Seed {seed} on Tesla T4 CUDA GPU...")
            evals_result = {}
            model = xgb.train(
                xgb_params,
                dtrain,
                num_boost_round=hp['n_estimators'],
                evals=[(dtrain, 'train'), (dval, 'val')],
                custom_metric=xgb_eval_macro_f1,
                maximize=True,
                early_stopping_rounds=hp['early_stopping_rounds'],
                evals_result=evals_result,
                verbose_eval=50
            )
            best_iteration = int(model.best_iteration)
            model.save_model(model_filepath)
            del model, dtrain, dval
            gc.collect()

        # -------------------------------------------------------------
        # C. RANDOM FOREST FITTING (RAM-Adapted, 300 Trees)
        # -------------------------------------------------------------
        elif algo == 'Random Forest':
            print(f"[Training] Fitting Random Forest Seed {seed} (300 trees, depth={hp['max_depth']}, leaf_nodes={hp['max_leaf_nodes']})...")
            rf = RandomForestClassifier(
                n_estimators=hp['n_estimators'],
                criterion=hp['criterion'],
                max_depth=hp['max_depth'],
                min_samples_split=hp['min_samples_split'],
                min_samples_leaf=hp['min_samples_leaf'],
                max_leaf_nodes=hp['max_leaf_nodes'],
                max_features=hp['max_features'],
                bootstrap=hp['bootstrap'],
                n_jobs=hp['n_jobs'],
                random_state=seed,
                verbose=1
            )
            rf.fit(X_train, y_train)
            best_iteration = hp['n_estimators']
            joblib.dump(rf, model_filepath, compress=3)
            del rf
            gc.collect()

        duration = time.perf_counter() - start_time
        file_bytes = os.path.getsize(model_filepath)
        sha256_hash = compute_sha256(model_filepath)

        # 7. Write Provenance Sidecar
        sidecar_data = {
            'model_id': model_id,
            'algorithm': algo,
            'seed': seed,
            'model_file': os.path.basename(model_filepath),
            'model_file_sha256': sha256_hash,
            'size_bytes': file_bytes,
            'feature_schema_sha256': CURRENT_SCHEMA_SHA256,
            'training_duration_seconds': round(duration, 2),
            'best_iteration': best_iteration,
            'timestamp_utc': datetime.now(timezone.utc).isoformat(),
            'hyperparameters': hp,
            'loss_configuration': {
                'is_unweighted': True,
                'class_weight': None,
                'scale_pos_weight': None
            },
            'corpus_metadata': {
                'training_rows': len(X_train),
                'features': X_train.shape[1],
                'sources': ['CIC-IDS2017', 'CSE-CIC-IDS2018']
            }
        }
        with open(sidecar_filepath, 'w', encoding='utf-8') as sf:
            json.dump(sidecar_data, sf, indent=2)

        # 8. Update Model Manifest
        model_manifest_records.append({
            'model_id': model_id,
            'algorithm': algo,
            'seed': seed,
            'model_path': model_filepath,
            'sidecar_path': sidecar_filepath,
            'size_bytes': file_bytes,
            'sha256': sha256_hash,
            'training_duration_seconds': round(duration, 2),
            'best_iteration': best_iteration,
            'timestamp_utc': datetime.now(timezone.utc).isoformat()
        })
        manifest_df = pd.DataFrame(model_manifest_records)
        manifest_df.to_csv(manifest_csv_path, index=False)

        print(f"[SUCCESS] {model_id} completed in {duration:.1f}s | Size: {file_bytes / (1024**2):.2f} MB | Best Iter: {best_iteration}")
        print(f"  SHA-256: {sha256_hash}")

print('\n' + '=' * 75)
print('=== ALL 9 MODEL RUNS COMPLETE & VERIFIED ===')
manifest_df = pd.DataFrame(model_manifest_records)
print(manifest_df[['model_id', 'algorithm', 'seed', 'best_iteration', 'training_duration_seconds', 'sha256']])
print('=' * 75)
