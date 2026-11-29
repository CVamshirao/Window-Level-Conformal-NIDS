"""
build_full_notebook.py
Assembles all 15 cells into Phase2_Stage3_Primary_Training.ipynb and Phase2_Stage3_Primary_Training_FINAL_COLAB.ipynb
"""
import json
import os

nb_path = 'notebooks/Phase2_Stage3_Primary_Training.ipynb'
with open(nb_path, 'r', encoding='utf-8') as f:
    nb = json.load(f)

# Keep cells 0 to 5 (Index 0: Header markdown, Index 1: Cell 1, Index 2: Cell 2, Index 3: Cell 3, Index 4: Cell 4, Index 5: Cell 5)
final_cells = nb['cells'][:6]

# Define Cell 6
cell6_text = '''# CELL 6: Model Training Pipeline Harness with Strict Execution Safety Gate & Provenance Tracking
import time
import os
import sys
import json
import joblib
import hashlib
import psutil
import gc
import subprocess
from datetime import datetime, timezone
import numpy as np
import pandas as pd
import lightgbm as lgb
import xgboost as xgb
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score

# =========================================================================
# PRODUCTION EXECUTION GUARD: MODEL TRAINING PROHIBITED OUTSIDE COLAB
# =========================================================================
IS_COLAB = 'google.colab' in sys.modules or os.path.exists('/content')
if not IS_COLAB:
    print('!' * 75)
    print('[LOCAL EXECUTION BLOCKED] Model training is strictly prohibited outside Google Colab.')
    print('All computationally intensive experiments must be executed on a Colab High-RAM runtime.')
    print('!' * 75)

# =========================================================================
# EXECUTION SAFETY GATE: STRICTLY FROZEN PENDING USER AUTHORIZATION
# Set to True ONLY when explicit user authorization is granted.
TRAINING_AUTHORIZED = False
# =========================================================================

def compute_sha256(filepath: str) -> str:
    h = hashlib.sha256()
    with open(filepath, 'rb') as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

CURRENT_SCHEMA_HASH = hashlib.sha256(','.join(FEATURE_COLS_73).encode()).hexdigest()
EXPECTED_CORPUS_DIGEST = TRAINING_CORPUS_DIGEST
EXPECTED_CORPUS_ROWS = len(X_train)

def get_authoritative_frozen_hyperparams(algorithm: str, seed: int) -> dict:
    """
    Returns canonical hyperparameter dictionary mandated by Methodology v3.2.3,
    PHASE_2_FINAL_HYPERPARAMETER_FREEZE.json, and constructor arguments.
    Includes unweighted-loss flags, exact subsampling (1.0), and seed.
    """
    if algorithm == 'LightGBM':
        return {
            'algorithm': 'LightGBM',
            'objective': 'multiclass',
            'num_class': 7,
            'num_leaves': 64,
            'learning_rate': 0.1,
            'max_depth': -1,
            'min_child_samples': 20,
            'subsample': 1.0,
            'colsample_bytree': 1.0,
            'num_boost_round': 1000,
            'early_stopping_rounds': 50,
            'early_stopping_metric': 'macro_f1',
            'metric': 'None',
            'is_unweighted': True,
            'class_weight': None,
            'seed': seed
        }
    elif algorithm == 'XGBoost':
        return {
            'algorithm': 'XGBoost',
            'objective': 'multi:softprob',
            'num_class': 7,
            'max_depth': 10,
            'learning_rate': 0.1,
            'eta': 0.1,
            'min_child_weight': 1.0,
            'subsample': 1.0,
            'colsample_bytree': 1.0,
            'tree_method': 'hist',
            'device': 'cuda',
            'num_boost_round': 1000,
            'disable_default_eval_metric': 1,
            'early_stopping_rounds': 50,
            'early_stopping_metric': 'macro_f1',
            'is_unweighted': True,
            'sample_weight': None,
            'seed': seed
        }
    elif algorithm == 'RandomForest':
        return {
            'algorithm': 'RandomForest',
            'framework': 'scikit-learn',
            'n_estimators': 300,
            'criterion': 'gini',
            'max_depth': None,
            'min_samples_split': 2,
            'min_samples_leaf': 1,
            'max_features': 'sqrt',
            'bootstrap': True,
            'n_jobs': -1,
            'is_unweighted': True,
            'class_weight': None,
            'random_state': seed
        }
    else:
        raise ValueError(f'Unknown algorithm: {algorithm}')

def compare_hyperparameters(checkpoint_params: dict, expected_params: dict):
    c_keys = set(checkpoint_params.keys())
    e_keys = set(expected_params.keys())
    if c_keys != e_keys:
        missing = e_keys - c_keys
        extra = c_keys - e_keys
        raise ValueError(f"Hyperparameter keys mismatch: Missing={missing}, Unexpected={extra}")
    
    for k, v_exp in expected_params.items():
        v_chk = checkpoint_params[k]
        if isinstance(v_exp, float):
            if not np.isclose(v_chk, v_exp, atol=1e-7):
                raise ValueError(f"Hyperparameter float value mismatch for '{k}': expected {v_exp}, got {v_chk}")
        else:
            if v_chk != v_exp:
                raise ValueError(f"Hyperparameter value mismatch for '{k}': expected {v_exp}, got {v_chk}")

def check_xgboost_cuda_capability():
    """Verifies NVIDIA GPU and XGBoost CUDA build capability without synthetic model fitting."""
    gpu_detected = False
    try:
        smi = subprocess.run(['nvidia-smi'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if smi.returncode == 0 and 'NVIDIA' in smi.stdout:
            gpu_detected = True
    except Exception:
        gpu_detected = False
        
    if not gpu_detected:
        raise RuntimeError(
            'FATAL: NVIDIA GPU not detected by nvidia-smi. XGBoost CUDA execution is mandatory '
            'under Methodology v3.2.3. Silent CPU fallback is prohibited.'
        )
        
    build_info = xgb.build_info() if hasattr(xgb, 'build_info') else {}
    if not build_info.get('USE_CUDA', False):
        raise RuntimeError(
            f'FATAL: Installed XGBoost library lacks CUDA support (USE_CUDA={build_info.get("USE_CUDA")}). '
            'XGBoost CUDA execution is mandatory under Methodology v3.2.3. '
            'Please verify CUDA environment or reinstall: pip install xgboost==2.0.3'
        )
    print('[XGBoost Preflight] PASS: NVIDIA GPU detected and XGBoost compiled with CUDA.')
    return True

def check_lightgbm_hardware():
    """Verifies LightGBM hardware policy. Methodology v3.2.3 approves multicore CPU fallback."""
    print('[LightGBM Preflight] Hardware policy: multicore CPU fallback enabled (n_jobs=-1) for determinism.')
    return 'cpu'

def save_provenance_sidecar(model_id, algorithm, seed, model_path, hyperparams, num_rows, best_iteration, best_macro_f1):
    model_hash = compute_sha256(model_path)
    prov = {
        'model_id': model_id,
        'algorithm': algorithm,
        'seed': seed,
        'model_file': os.path.basename(model_path),
        'model_sha256': model_hash,
        'feature_count': len(FEATURE_COLS_73),
        'feature_schema_hash': CURRENT_SCHEMA_HASH,
        'training_corpus_rows': num_rows,
        'training_corpus_digest': EXPECTED_CORPUS_DIGEST,
        'training_manifest': TRAINING_CORPUS_MANIFEST,
        'class_labels': CLASS_LABELS,
        'best_iteration': best_iteration,
        'best_macro_f1': best_macro_f1,
        'hyperparameters': hyperparams,
        'created_at_utc': datetime.now(timezone.utc).isoformat()
    }
    prov_path = os.path.join(MODELS_DIR, f'{model_id}.provenance.json')
    with open(prov_path, 'w', encoding='utf-8') as pf:
        json.dump(prov, pf, indent=2)
    print(f'[Provenance Saved] Sidecar metadata written to: {prov_path}')
    return model_hash

def verify_checkpoint_provenance(model_id, algorithm, seed, model_path, expected_rows, expected_corpus_digest, expected_hyperparams, model_loader_fn):
    prov_path = os.path.join(MODELS_DIR, f'{model_id}.provenance.json')
    if not (os.path.exists(model_path) and os.path.exists(prov_path)):
        if os.path.exists(model_path):
            print(f'[Checkpoint Notice] Model file {os.path.basename(model_path)} exists but lacks provenance metadata sidecar. Automatic reuse prohibited.')
        return False, None, None, None
    try:
        with open(prov_path, 'r', encoding='utf-8') as pf:
            prov = json.load(pf)
        assert prov.get('model_id') == model_id, f"Model ID mismatch: {prov.get('model_id')} != {model_id}"
        assert prov.get('algorithm') == algorithm, f"Algorithm mismatch: {prov.get('algorithm')} != {algorithm}"
        assert prov.get('seed') == seed, f"Seed mismatch: {prov.get('seed')} != {seed}"
        assert prov.get('feature_count') == len(FEATURE_COLS_73), f"Feature count mismatch: {prov.get('feature_count')} != {len(FEATURE_COLS_73)}"
        assert prov.get('feature_schema_hash') == CURRENT_SCHEMA_HASH, "Feature schema hash mismatch"
        assert prov.get('training_corpus_rows') == expected_rows, f"Corpus row count mismatch: {prov.get('training_corpus_rows')} != {expected_rows}"
        assert prov.get('training_corpus_digest') == expected_corpus_digest, "Training corpus digest mismatch"
        assert prov.get('class_labels') == CLASS_LABELS, "Class label taxonomy mismatch"
        compare_hyperparameters(prov.get('hyperparameters', {}), expected_hyperparams)
        current_hash = compute_sha256(model_path)
        assert prov.get('model_sha256') == current_hash, "Model SHA-256 mismatch (tampered checkpoint)"
        loaded_model, best_iter, best_f1 = model_loader_fn(model_path)
        print(f'[Checkpoint Skip] Provenance-verified checkpoint for {model_id} (Seed {seed}, Rows: {expected_rows:,}, Hash: {current_hash[:10]}...). Skipping training.')
        return True, loaded_model, current_hash, prov
    except Exception as e:
        print(f'[Checkpoint Warning] Provenance consistency verification failed for {model_id} ({e}). Automatic reuse prohibited. Re-training from scratch...')
        return False, None, None, None

# Custom Macro-F1 Evaluators across labels [0..6]
# NOTE ON VALIDATION LIMITATION:
# In val.parquet, classes 1..5 have support = 0. Under zero_division=0, their F1 is 0.0.
# The Macro-F1 metric is mathematically capped at (F1_0 + F1_6) / 7 <= 2/7 (~0.2857).
# It provides an early-stopping signal specifically tracking Benign vs Bot discrimination.
def lgb_macro_f1_eval(preds: np.ndarray, train_data: lgb.Dataset):
    labels = train_data.get_label().astype(int)
    if preds.ndim == 1:
        preds = preds.reshape(len(labels), 7)
    y_pred = np.argmax(preds, axis=1)
    macro_f1 = f1_score(labels, y_pred, average='macro', labels=list(range(7)), zero_division=0)
    return 'macro_f1', float(macro_f1), True

def xgb_macro_f1_eval(preds: np.ndarray, dmatrix: xgb.DMatrix):
    labels = dmatrix.get_label().astype(int)
    y_pred = np.argmax(preds, axis=1)
    macro_f1 = f1_score(labels, y_pred, average='macro', labels=list(range(7)), zero_division=0)
    return 'macro_f1', float(macro_f1)

SEEDS = [2026, 2027, 2028]
model_audit_records = []
model_manifest_path = os.path.join(MANIFESTS_DIR, 'PHASE_2_STAGE3_MODEL_MANIFEST.csv')

def save_model_manifest_incremental(records, path):
    df = pd.DataFrame(records)
    df.to_csv(path, index=False)
    print(f'[Manifest Updated] Checkpointed {len(df)} models to: {path}')

if not TRAINING_AUTHORIZED:
    print('!' * 75)
    print('[STAGE 3 EXECUTION GATE] MODEL TRAINING IS STRICTLY BLOCKED.')
    print('`TRAINING_AUTHORIZED = False` is enforced.')
    print('To launch actual training, review Part 1 audit findings and set TRAINING_AUTHORIZED = True.')
    print('!' * 75)
else:
    if not IS_COLAB:
        raise RuntimeError('FATAL: Model training is strictly prohibited outside Google Colab.')
        
    print('=' * 75)
    print('=== EXECUTING NINE PRIMARY MODEL TRAINING RUNS IN GOOGLE COLAB ===')
    print('=' * 75)
    
    # -------------------------------------------------------------------------
    # PRE-FLIGHT SAFETY GATE 1: HOST RAM VERIFICATION (BEFORE ANY ALGORITHM RUNS)
    # -------------------------------------------------------------------------
    total_ram_gb = psutil.virtual_memory().total / (1024**3)
    avail_ram_gb = psutil.virtual_memory().available / (1024**3)
    MIN_REQUIRED_AVAIL_RAM_GB = 18.0
    print(f'[RAM Preflight] Total RAM: {total_ram_gb:.2f} GB | Available RAM: {avail_ram_gb:.2f} GB')
    if total_ram_gb < 20.0 or avail_ram_gb < MIN_REQUIRED_AVAIL_RAM_GB:
        err_msg = (
            f'RAM SAFETY GATE TRIGGERED: High-RAM runtime is mandatory before starting ANY model run.\\n'
            f'Available RAM is {avail_ram_gb:.2f} GB (minimum required threshold: >= {MIN_REQUIRED_AVAIL_RAM_GB:.1f} GB).\\n'
            f'Building 300 unpruned Random Forest trees on 3.47M rows requires 12-15 GB peak heap.\\n'
            f'Starting LightGBM or XGBoost now would risk OOM crash later during Random Forest.\\n'
            f'ACTION: Connect to Colab High-RAM runtime (Runtime -> Change runtime type -> High-RAM).'
        )
        print(f'[RAM Safety Gate] {err_msg}')
        raise MemoryError(err_msg)
    print('[RAM Preflight PASS] Host memory satisfies High-RAM safety gate for all 9 models.')
    
    # -------------------------------------------------------------------------
    # PRE-FLIGHT SAFETY GATE 2: XGBOOST CUDA EXECUTION VERIFICATION
    # -------------------------------------------------------------------------
    check_xgboost_cuda_capability()
    lgb_engine = check_lightgbm_hardware()
    
    for seed in SEEDS:
        print(f'\\n=============================================================')
        print(f'>>> LAUNCHING TRAINING EPOCH: SEED {seed} <<<')
        print(f'=============================================================')
        
        # --- Algorithm 1: LightGBM (num_leaves=64, lr=0.1, min_child_samples=20) ---
        lgb_id = f'lightgbm_p2_seed_{seed}'
        lgb_path = os.path.join(MODELS_DIR, f'{lgb_id}.txt')
        lgb_expected_params = get_authoritative_frozen_hyperparams('LightGBM', seed)
        
        def load_lgb_booster(path):
            booster = lgb.Booster(model_file=path)
            assert booster.num_trees() > 0, "Booster contains 0 trees"
            b_iter = booster.best_iteration
            b_f1 = booster.best_score.get('val', {}).get('macro_f1', None) if hasattr(booster, 'best_score') and booster.best_score else None
            return booster, b_iter, b_f1
            
        is_lgb_resumed, loaded_lgb, lgb_hash, prov = verify_checkpoint_provenance(
            lgb_id, 'LightGBM', seed, lgb_path, EXPECTED_CORPUS_ROWS, EXPECTED_CORPUS_DIGEST,
            lgb_expected_params, load_lgb_booster
        )
        
        if is_lgb_resumed:
            model_audit_records.append({
                'model_id': lgb_id, 'algorithm': 'LightGBM', 'seed': seed,
                'configured_engine': lgb_engine, 'actual_engine': lgb_engine,
                'duration_sec': 0.0, 'best_iteration': prov.get('best_iteration'),
                'best_macro_f1': prov.get('best_macro_f1'),
                'model_path': lgb_path, 'sha256': lgb_hash,
                'checkpoint_status': 'RESUMED_PROVENANCE_VERIFIED'
            })
            save_model_manifest_incremental(model_audit_records, model_manifest_path)
        else:
            print(f'\\n[Training] Starting {lgb_id} (Engine: {lgb_engine})...')
            lgb_training_params = {
                'objective': 'multiclass',
                'num_class': 7,
                'num_leaves': 64,
                'learning_rate': 0.1,
                'max_depth': -1,
                'min_child_samples': 20,
                'subsample': 1.0,
                'colsample_bytree': 1.0,
                'device_type': lgb_engine,
                'n_jobs': -1,
                'metric': 'None',
                'verbosity': -1,
                'seed': seed
            }
            trn_data = lgb.Dataset(X_train, label=y_train)
            val_data = lgb.Dataset(X_val, label=y_val, reference=trn_data)
            t0 = time.time()
            lgb_model = lgb.train(
                lgb_training_params,
                trn_data,
                num_boost_round=1000,
                valid_sets=[val_data],
                valid_names=['val'],
                feval=lgb_macro_f1_eval,
                callbacks=[lgb.early_stopping(stopping_rounds=50, verbose=True)]
            )
            lgb_dur = time.time() - t0
            lgb_model.save_model(lgb_path)
            best_iter = lgb_model.best_iteration
            best_f1 = lgb_model.best_score['val']['macro_f1']
            lgb_hash = save_provenance_sidecar(
                lgb_id, 'LightGBM', seed, lgb_path, lgb_expected_params, EXPECTED_CORPUS_ROWS, best_iter, best_f1
            )
            model_audit_records.append({
                'model_id': lgb_id, 'algorithm': 'LightGBM', 'seed': seed,
                'configured_engine': lgb_engine, 'actual_engine': lgb_engine,
                'duration_sec': lgb_dur, 'best_iteration': best_iter,
                'best_macro_f1': best_f1,
                'model_path': lgb_path, 'sha256': lgb_hash,
                'checkpoint_status': 'TRAINED_NEW'
            })
            save_model_manifest_incremental(model_audit_records, model_manifest_path)
            del trn_data, val_data, lgb_model; gc.collect()
        
        # --- Algorithm 2: XGBoost (max_depth=10, eta=0.1, tree_method='hist', device='cuda') ---
        xgb_id = f'xgboost_p2_seed_{seed}'
        xgb_path = os.path.join(MODELS_DIR, f'{xgb_id}.json')
        xgb_engine = 'cuda'
        xgb_expected_params = get_authoritative_frozen_hyperparams('XGBoost', seed)
        
        def load_xgb_booster(path):
            booster = xgb.Booster()
            booster.load_model(path)
            assert len(booster.get_dump()) > 0, "Booster dump is empty"
            b_iter = booster.best_iteration
            b_f1 = getattr(booster, 'best_score', None)
            return booster, b_iter, b_f1
            
        is_xgb_resumed, loaded_xgb, xgb_hash, prov = verify_checkpoint_provenance(
            xgb_id, 'XGBoost', seed, xgb_path, EXPECTED_CORPUS_ROWS, EXPECTED_CORPUS_DIGEST,
            xgb_expected_params, load_xgb_booster
        )
        
        if is_xgb_resumed:
            model_audit_records.append({
                'model_id': xgb_id, 'algorithm': 'XGBoost', 'seed': seed,
                'configured_engine': xgb_engine, 'actual_engine': xgb_engine,
                'duration_sec': 0.0, 'best_iteration': prov.get('best_iteration'),
                'best_macro_f1': prov.get('best_macro_f1'),
                'model_path': xgb_path, 'sha256': xgb_hash,
                'checkpoint_status': 'RESUMED_PROVENANCE_VERIFIED'
            })
            save_model_manifest_incremental(model_audit_records, model_manifest_path)
        else:
            print(f'\\n[Training] Starting {xgb_id} (Engine: {xgb_engine})...')
            xgb_training_params = {
                'objective': 'multi:softprob',
                'num_class': 7,
                'max_depth': 10,
                'learning_rate': 0.1,
                'eta': 0.1,
                'min_child_weight': 1.0,
                'subsample': 1.0,
                'colsample_bytree': 1.0,
                'tree_method': 'hist',
                'device': 'cuda',
                'disable_default_eval_metric': 1,
                'seed': seed
            }
            dtrain = xgb.DMatrix(X_train, label=y_train)
            dval = xgb.DMatrix(X_val, label=y_val)
            t0 = time.time()
            xgb_model = xgb.train(
                xgb_training_params,
                dtrain,
                num_boost_round=1000,
                evals=[(dval, 'val')],
                custom_metric=xgb_macro_f1_eval,
                callbacks=[xgb.callback.EarlyStopping(rounds=50, metric_name='macro_f1', maximize=True, save_best=True)],
                verbose_eval=True
            )
            xgb_dur = time.time() - t0
            xgb_model.save_model(xgb_path)
            best_iter = xgb_model.best_iteration
            best_f1 = xgb_model.best_score
            xgb_hash = save_provenance_sidecar(
                xgb_id, 'XGBoost', seed, xgb_path, xgb_expected_params, EXPECTED_CORPUS_ROWS, best_iter, best_f1
            )
            model_audit_records.append({
                'model_id': xgb_id, 'algorithm': 'XGBoost', 'seed': seed,
                'configured_engine': xgb_engine, 'actual_engine': xgb_engine,
                'duration_sec': xgb_dur, 'best_iteration': best_iter,
                'best_macro_f1': best_f1,
                'model_path': xgb_path, 'sha256': xgb_hash,
                'checkpoint_status': 'TRAINED_NEW'
            })
            save_model_manifest_incremental(model_audit_records, model_manifest_path)
            del dtrain, dval, xgb_model; gc.collect()
        
        # --- Algorithm 3: Random Forest (300 Trees, CPU Multicore) ---
        rf_id = f'random_forest_p2_seed_{seed}'
        rf_path = os.path.join(MODELS_DIR, f'{rf_id}.joblib')
        rf_expected_params = get_authoritative_frozen_hyperparams('RandomForest', seed)
        
        def load_rf_model(path):
            rf_obj = joblib.load(path)
            assert hasattr(rf_obj, 'estimators_') and len(rf_obj.estimators_) == 300, "Incomplete tree ensemble"
            assert list(rf_obj.classes_) == list(range(7)), f"Random Forest classes_ mismatch: {rf_obj.classes_}"
            return rf_obj, 300, None
            
        is_rf_resumed, loaded_rf, rf_hash, prov = verify_checkpoint_provenance(
            rf_id, 'RandomForest', seed, rf_path, EXPECTED_CORPUS_ROWS, EXPECTED_CORPUS_DIGEST,
            rf_expected_params, load_rf_model
        )
        
        if is_rf_resumed:
            model_audit_records.append({
                'model_id': rf_id, 'algorithm': 'RandomForest', 'seed': seed,
                'configured_engine': 'cpu_multicore', 'actual_engine': 'cpu_multicore',
                'duration_sec': 0.0, 'best_iteration': 300,
                'best_macro_f1': prov.get('best_macro_f1'),
                'model_path': rf_path, 'sha256': rf_hash,
                'checkpoint_status': 'RESUMED_PROVENANCE_VERIFIED'
            })
            save_model_manifest_incremental(model_audit_records, model_manifest_path)
            del loaded_rf; gc.collect()
        else:
            print(f'\\n[Training] Starting {rf_id}...')
            rf_fitting_params = {
                'n_estimators': 300,
                'criterion': 'gini',
                'max_depth': None,
                'min_samples_split': 2,
                'min_samples_leaf': 1,
                'max_features': 'sqrt',
                'bootstrap': True,
                'n_jobs': -1,
                'random_state': seed
            }
            rf = RandomForestClassifier(**rf_fitting_params)
            t0 = time.time()
            rf.fit(X_train, y_train)
            rf_dur = time.time() - t0
            assert list(rf.classes_) == list(range(7)), f"RF fitted classes_ mismatch: {rf.classes_}"
            joblib.dump(rf, rf_path, compress=3)
            val_rf_preds = rf.predict(X_val)
            rf_f1 = float(f1_score(y_val, val_rf_preds, average='macro', labels=list(range(7)), zero_division=0))
            rf_hash = save_provenance_sidecar(
                rf_id, 'RandomForest', seed, rf_path, rf_expected_params, EXPECTED_CORPUS_ROWS, 300, rf_f1
            )
            model_audit_records.append({
                'model_id': rf_id, 'algorithm': 'RandomForest', 'seed': seed,
                'configured_engine': 'cpu_multicore', 'actual_engine': 'cpu_multicore',
                'duration_sec': rf_dur, 'best_iteration': 300,
                'best_macro_f1': rf_f1,
                'model_path': rf_path, 'sha256': rf_hash,
                'checkpoint_status': 'TRAINED_NEW'
            })
            save_model_manifest_incremental(model_audit_records, model_manifest_path)
            del rf, val_rf_preds; gc.collect()
            
        print(f'>>> COMPLETED TRAINING EPOCH: SEED {seed} <<<\\n')
    
    print('[Training Pipeline Complete] All primary model training runs executed successfully.')
'''

# Define Cell 7
cell7_text = '''# CELL 7: Incremental Chunked Score Matrix Exporter (pyarrow Streaming)
import os
import gc
import json
import hashlib
import joblib
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import lightgbm as lgb
import xgboost as xgb

print('=' * 75)
print('=== INCREMENTAL CHUNKED SCORE MATRIX EXPORT ENGINE ===')
print('=' * 75)

def predict_probabilities_seven_class(model, model_type: str, X_batch: np.ndarray) -> np.ndarray:
    """
    Unified prediction adapter returning (N, 7) float64 probabilities for all architectures.
    Strictly asserts exact column-to-class alignment across all 7 classes:
      Column 0: score_0 -> BENIGN
      Column 1: score_1 -> FTP-BRUTE
      Column 2: score_2 -> DOS-SLOWLORIS
      Column 3: score_3 -> DOS-SLOWHTTPTEST
      Column 4: score_4 -> DOS-GOLDENEYE
      Column 5: score_5 -> WEB
      Column 6: score_6 -> BOT
    """
    if model_type == 'LightGBM':
        probs = model.predict(X_batch)
        assert probs.ndim == 2 and probs.shape[1] == 7, f"LightGBM prediction shape mismatch: {probs.shape} != (N, 7)"
    elif model_type == 'XGBoost':
        dmat = xgb.DMatrix(X_batch)
        probs = model.predict(dmat)
        assert probs.ndim == 2 and probs.shape[1] == 7, f"XGBoost prediction shape mismatch: {probs.shape} != (N, 7)"
    elif model_type == 'RandomForest':
        assert hasattr(model, 'classes_'), "Random Forest model missing classes_ attribute"
        assert list(model.classes_) == list(range(7)), f"Random Forest classes_ ordering mismatch: {model.classes_} != [0, 1, 2, 3, 4, 5, 6]"
        rf_probs = model.predict_proba(X_batch)
        assert rf_probs.ndim == 2 and rf_probs.shape[1] == 7, f"RF predict_proba shape mismatch: {rf_probs.shape} != (N, 7)"
        probs = rf_probs
    else:
        raise ValueError(f'Unsupported model_type: {model_type}')
        
    probs = probs.astype(np.float64)
    assert np.all(np.isfinite(probs)), "Non-finite (NaN or Inf) values detected in probability matrix"
    assert np.all(probs >= 0.0) and np.all(probs <= 1.0 + 1e-6), "Probabilities out of valid range [0, 1]"
    row_sums = probs.sum(axis=1)
    assert np.all(np.isclose(row_sums, 1.0, atol=1e-3)), "Row probabilities do not sum to 1.0"
    return probs

def export_score_matrix_chunked_streaming(
    model,
    model_type: str,
    X: np.ndarray,
    output_path: str,
    chunk_size: int = 100000
) -> tuple:
    """
    Streams chunked predictions directly to disk via PyArrow ParquetWriter to maintain flat memory profile.
    Returns (sha256_hash, num_rows, file_size_bytes).
    """
    num_rows = len(X)
    score_cols = [f'score_{c}' for c in range(7)]
    schema = pa.schema([(c, pa.float64()) for c in score_cols])
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    writer = pq.ParquetWriter(output_path, schema=schema, compression='snappy')
    for start_idx in range(0, num_rows, chunk_size):
        end_idx = min(start_idx + chunk_size, num_rows)
        X_chunk = X[start_idx:end_idx]
        probs = predict_probabilities_seven_class(model, model_type, X_chunk)
        df_chunk = pd.DataFrame(probs, columns=score_cols)
        table = pa.Table.from_pandas(df_chunk, schema=schema)
        writer.write_table(table)
        del X_chunk, probs, df_chunk, table
        gc.collect()
    writer.close()
    
    h = hashlib.sha256()
    with open(output_path, 'rb') as f:
        while chunk := f.read(65536):
            h.update(chunk)
    file_sha256 = h.hexdigest()
    file_size = os.path.getsize(output_path)
    return file_sha256, num_rows, file_size

model_manifest_csv = os.path.join(MANIFESTS_DIR, 'PHASE_2_STAGE3_MODEL_MANIFEST.csv')
score_manifest_path = os.path.join(MANIFESTS_DIR, 'PHASE_2_STAGE3_SCORE_MANIFEST.csv')

if not os.path.exists(model_manifest_csv):
    print('[Score Exporter] Zero trained models cataloged in manifest. Execution deferred until models are trained.')
else:
    df_models = pd.read_csv(model_manifest_csv)
    print(f'[Score Exporter] Found {len(df_models)} trained models in manifest. Preparing score matrices...')
    
    print('[Score Exporter] Loading evaluation partitions from DATA_DIR...')
    val_df = pd.read_parquet(os.path.join(DATA_DIR, 'val.parquet'))
    val_clean = val_df[val_df['norm_label'].isin(CLASS_LABELS.values())].copy()
    X_val_eval = val_clean[FEATURE_COLS_73].values.astype(np.float32)
    
    holdout_path = os.path.join(DATA_DIR, 'holdout.parquet')
    holdout_exists = os.path.exists(holdout_path)
    if holdout_exists:
        holdout_df = pd.read_parquet(holdout_path)
        X_holdout_eval = holdout_df[FEATURE_COLS_73].values.astype(np.float32)
        print(f'[Score Exporter] Loaded holdout partition: {len(X_holdout_eval):,} rows')
        
    cal_path = os.path.join(DATA_DIR, 'cal.parquet')
    cal_exists = os.path.exists(cal_path)
    if cal_exists:
        cal_df = pd.read_parquet(cal_path)
        X_cal_eval = cal_df[FEATURE_COLS_73].values.astype(np.float32)
        print(f'[Score Exporter] Loaded calibration partition: {len(X_cal_eval):,} rows')
        
    score_records = []
    for _, row in df_models.iterrows():
        m_id = row['model_id']
        m_algo = row['algorithm']
        m_seed = int(row['seed'])
        m_path = row['model_path']
        
        print(f'\\n[Score Exporter] Generating score matrices for: {m_id} ({m_algo}, Seed {m_seed})...')
        if m_algo == 'LightGBM':
            model_obj = lgb.Booster(model_file=m_path)
        elif m_algo == 'XGBoost':
            model_obj = xgb.Booster()
            model_obj.load_model(m_path)
        elif m_algo == 'RandomForest':
            model_obj = joblib.load(m_path)
            
        # 1. Validation Scores
        val_score_file = os.path.join(SCORES_DIR, f'{m_id}_val_scores.parquet')
        h_val, n_val, sz_val = export_score_matrix_chunked_streaming(model_obj, m_algo, X_val_eval, val_score_file)
        print(f'  - Val scores: {n_val:,} rows, SHA-256: {h_val[:10]}...')
        score_records.append({
            'model_id': m_id, 'algorithm': m_algo, 'seed': m_seed, 'partition': 'validation',
            'rows': n_val, 'file_path': val_score_file, 'sha256': h_val, 'size_bytes': sz_val
        })
        
        # 2. Holdout Scores
        if holdout_exists:
            holdout_score_file = os.path.join(SCORES_DIR, f'{m_id}_holdout_scores.parquet')
            h_ho, n_ho, sz_ho = export_score_matrix_chunked_streaming(model_obj, m_algo, X_holdout_eval, holdout_score_file)
            print(f'  - Holdout scores: {n_ho:,} rows, SHA-256: {h_ho[:10]}...')
            score_records.append({
                'model_id': m_id, 'algorithm': m_algo, 'seed': m_seed, 'partition': 'holdout',
                'rows': n_ho, 'file_path': holdout_score_file, 'sha256': h_ho, 'size_bytes': sz_ho
            })
            
        # 3. Calibration Scores
        if cal_exists:
            cal_score_file = os.path.join(SCORES_DIR, f'{m_id}_cal_scores.parquet')
            h_cal, n_cal, sz_cal = export_score_matrix_chunked_streaming(model_obj, m_algo, X_cal_eval, cal_score_file)
            print(f'  - Calibration scores: {n_cal:,} rows, SHA-256: {h_cal[:10]}...')
            score_records.append({
                'model_id': m_id, 'algorithm': m_algo, 'seed': m_seed, 'partition': 'calibration',
                'rows': n_cal, 'file_path': cal_score_file, 'sha256': h_cal, 'size_bytes': sz_cal
            })
            
        del model_obj
        gc.collect()
        
    df_sm = pd.DataFrame(score_records)
    df_sm.to_csv(score_manifest_path, index=False)
    print(f'\\n[Score Manifest Created] Cataloged {len(df_sm)} score matrices to: {score_manifest_path}')

print('[Cell 7 Finished] Chunked streaming score matrix exporter ready.')
'''

# Define Cell 8
cell8_text = '''# CELL 8: Cryptographic Manifest Generator & Pipeline Finalization
import os
import json
import hashlib
from datetime import datetime, timezone
import pandas as pd

print('=' * 75)
print('=== FINALIZING STAGE 3 CRYPTOGRAPHIC MANIFESTS ===')
print('=' * 75)

def compute_sha256(filepath: str) -> str:
    h = hashlib.sha256()
    with open(filepath, 'rb') as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

model_manifest_csv = os.path.join(MANIFESTS_DIR, 'PHASE_2_STAGE3_MODEL_MANIFEST.csv')
score_manifest_csv = os.path.join(MANIFESTS_DIR, 'PHASE_2_STAGE3_SCORE_MANIFEST.csv')
final_execution_manifest_json = os.path.join(MANIFESTS_DIR, 'PHASE_2_STAGE3_FINAL_EXECUTION_MANIFEST.json')

has_models = os.path.exists(model_manifest_csv)
has_scores = os.path.exists(score_manifest_csv)

if not has_models:
    print('[Manifest Notice] Zero models trained (`TRAINING_AUTHORIZED = False`).')
    print('Model manifest and final execution manifest remain unwritten pending authorized training.')
else:
    df_mm = pd.read_csv(model_manifest_csv)
    df_sm = pd.read_csv(score_manifest_csv) if has_scores else pd.DataFrame()
    
    print(f'[Manifest Summary] Total models cataloged: {len(df_mm)}')
    print(df_mm[['model_id', 'algorithm', 'seed', 'configured_engine', 'duration_sec', 'best_macro_f1']])
    
    models_audit = []
    for _, row in df_mm.iterrows():
        m_path = row['model_path']
        assert os.path.exists(m_path), f"Cataloged model file missing on disk: {m_path}"
        disk_hash = compute_sha256(m_path)
        assert disk_hash == row['sha256'], f"Model hash mismatch for {row['model_id']}"
        
        prov_file = os.path.join(MODELS_DIR, f"{row['model_id']}.provenance.json")
        prov_data = {}
        if os.path.exists(prov_file):
            with open(prov_file, 'r', encoding='utf-8') as pf:
                prov_data = json.load(pf)
                
        matched_scores = []
        if not df_sm.empty:
            m_scores = df_sm[df_sm['model_id'] == row['model_id']]
            for _, srow in m_scores.iterrows():
                matched_scores.append({
                    'partition': srow['partition'],
                    'rows': int(srow['rows']),
                    'file_path': srow['file_path'],
                    'sha256': srow['sha256'],
                    'size_bytes': int(srow['size_bytes'])
                })
                
        models_audit.append({
            'model_id': row['model_id'],
            'algorithm': row['algorithm'],
            'seed': int(row['seed']),
            'configured_engine': row['configured_engine'],
            'actual_engine': row['actual_engine'],
            'duration_sec': float(row['duration_sec']),
            'best_iteration': int(row['best_iteration']) if pd.notna(row['best_iteration']) else None,
            'best_macro_f1': float(row['best_macro_f1']) if pd.notna(row['best_macro_f1']) else None,
            'model_file': os.path.basename(m_path),
            'model_sha256': disk_hash,
            'provenance_metadata': prov_data,
            'associated_scores': matched_scores
        })
        
    final_manifest = {
        'manifest_version': '1.0',
        'project': 'AI-NIDS Phase 2 Stage 3',
        'standard': 'NIDS Methodology Final v3.2.3',
        'feature_schema_hash': CURRENT_SCHEMA_HASH if 'CURRENT_SCHEMA_HASH' in globals() else None,
        'training_corpus_rows': EXPECTED_CORPUS_ROWS if 'EXPECTED_CORPUS_ROWS' in globals() else 3466190,
        'training_corpus_digest': EXPECTED_CORPUS_DIGEST if 'EXPECTED_CORPUS_DIGEST' in globals() else None,
        'total_models_cataloged': len(models_audit),
        'models': models_audit,
        'finalized_at_utc': datetime.now(timezone.utc).isoformat()
    }
    
    with open(final_execution_manifest_json, 'w', encoding='utf-8') as f:
        json.dump(final_manifest, f, indent=2)
    print(f'[Final Manifest Saved] Master cryptographic manifest written to: {final_execution_manifest_json}')

print('[Cell 8 Finished] Stage 3 Cryptographic manifest pipeline ready.')
'''

# Define Cell 9
cell9_text = '''# CELL 9: Model Loading and Evaluation Preparation
import os
import gc
import json
import joblib
import numpy as np
import pandas as pd
import lightgbm as lgb
import xgboost as xgb

print('=' * 75)
print('=== CELL 9: MODEL LOADING & EVALUATION DATASET PREPARATION ===')
print('=' * 75)

# Verify Output / Results Directory Structure
RESULTS_DIR = os.path.join(STORAGE_ROOT, 'results')
RESULTS_TABLES_DIR = os.path.join(RESULTS_DIR, 'tables')
RESULTS_EVAL_DIR = os.path.join(RESULTS_DIR, 'evaluation')

for d in [RESULTS_DIR, RESULTS_TABLES_DIR, RESULTS_EVAL_DIR]:
    os.makedirs(d, exist_ok=True)

# 1. Load Evaluation Partitions
print('[Data Loader] Ingesting evaluation partitions from DATA_DIR...')
val_path = os.path.join(DATA_DIR, 'val.parquet')
holdout_path = os.path.join(DATA_DIR, 'holdout.parquet')
test_path = os.path.join(DATA_DIR, 'test.parquet')

eval_datasets = {}

# A. Validation Partition
if os.path.exists(val_path):
    df_val = pd.read_parquet(val_path)
    df_val_clean = df_val[df_val['norm_label'].isin(CLASS_LABELS.values())].copy()
    y_val_eval = df_val_clean['class_id'].values.astype(int)
    X_val_eval = df_val_clean[FEATURE_COLS_73].values.astype(np.float32)
    eval_datasets['validation'] = {
        'name': 'Validation (val.parquet)',
        'X': X_val_eval,
        'y': y_val_eval,
        'df': df_val_clean,
        'rows': len(df_val_clean),
        'attack_flows': int(np.sum(y_val_eval > 0)),
        'benign_flows': int(np.sum(y_val_eval == 0))
    }
    print(f'[Data Loader] Validation partition ready: {len(df_val_clean):,} flows (Benign: {eval_datasets["validation"]["benign_flows"]:,}, Bot: {eval_datasets["validation"]["attack_flows"]:,})')

# B. Within-Burst Campaign Holdout Partition (Primary Attack Benchmark for H1-H5)
if os.path.exists(holdout_path):
    df_holdout = pd.read_parquet(holdout_path)
    # Monitored attack flows have class_id in 1..6
    df_ho_monitored = df_holdout[df_holdout['norm_label'].isin(CLASS_LABELS.values())].copy()
    y_ho_eval = df_ho_monitored['class_id'].values.astype(int)
    X_ho_eval = df_ho_monitored[FEATURE_COLS_73].values.astype(np.float32)
    eval_datasets['holdout'] = {
        'name': 'Within-Burst Campaign Holdout (holdout.parquet)',
        'X': X_ho_eval,
        'y': y_ho_eval,
        'df': df_ho_monitored,
        'rows': len(df_ho_monitored),
        'attack_flows': int(np.sum(y_ho_eval > 0)),
        'benign_flows': int(np.sum(y_ho_eval == 0))
    }
    print(f'[Data Loader] Holdout attack partition ready: {len(df_ho_monitored):,} flows across all 6 monitored attack channels')

# 2. Check Trained Model Checkpoints
model_manifest_csv = os.path.join(MANIFESTS_DIR, 'PHASE_2_STAGE3_MODEL_MANIFEST.csv')
trained_models = {}

if os.path.exists(model_manifest_csv):
    df_mm = pd.read_csv(model_manifest_csv)
    print(f'\\n[Model Loader] Loading {len(df_mm)} cataloged models from persistent storage...')
    for _, row in df_mm.iterrows():
        m_id = row['model_id']
        m_algo = row['algorithm']
        m_path = row['model_path']
        if os.path.exists(m_path):
            if m_algo == 'LightGBM':
                obj = lgb.Booster(model_file=m_path)
            elif m_algo == 'XGBoost':
                obj = xgb.Booster()
                obj.load_model(m_path)
            elif m_algo == 'RandomForest':
                obj = joblib.load(m_path)
            trained_models[m_id] = {'model': obj, 'algorithm': m_algo, 'seed': int(row['seed']), 'path': m_path}
            print(f'  - Loaded {m_id} ({m_algo})')
    print(f'[Model Loader] Successfully loaded {len(trained_models)} / 9 models into memory.')
else:
    print('[Model Loader Notice] Models not yet trained (`TRAINING_AUTHORIZED = False`).')
    print('Evaluation preparation completed. Once models are trained in Cell 6, this cell will load them directly.')

print('[Cell 9 Finished] Evaluation containers and dataset references prepared.')
'''

# Define Cell 10
cell10_text = '''# CELL 10: Comprehensive Model Evaluation
import os
import gc
import json
import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    log_loss,
    confusion_matrix
)

print('=' * 75)
print('=== CELL 10: COMPREHENSIVE EXPERIMENTAL MODEL EVALUATION ===')
print('=' * 75)

if not trained_models:
    print('[Evaluation Notice] No trained models available. Skipping evaluation computation.')
    print('This cell will execute automatically once Cell 6 model training has been completed.')
else:
    # We evaluate models on the Within-Burst Campaign Holdout (contains all 6 monitored attack types)
    # and on the Validation Partition (monitored closed-world slice)
    target_partition_key = 'holdout' if 'holdout' in eval_datasets else 'validation'
    eval_data = eval_datasets[target_partition_key]
    X_target = eval_data['X']
    y_target = eval_data['y']
    p_name = eval_data['name']
    
    print(f'[Evaluation] Target Benchmark Partition: {p_name} ({len(y_target):,} flows)')
    
    evaluation_records = []
    per_class_records = []
    confusion_matrices = {}
    
    for m_id, m_dict in trained_models.items():
        m_obj = m_dict['model']
        m_algo = m_dict['algorithm']
        m_seed = m_dict['seed']
        print(f'\\n[Evaluating] Model {m_id} ({m_algo}, Seed {m_seed})...')
        
        # Predict float64 probabilities
        probs = predict_probabilities_seven_class(m_obj, m_algo, X_target)
        y_pred = np.argmax(probs, axis=1)
        
        # Overall Metrics
        acc = float(accuracy_score(y_target, y_pred))
        bacc = float(balanced_accuracy_score(y_target, y_pred))
        
        # Macro and Weighted F1 across present labels
        present_classes = sorted(list(np.unique(y_target)))
        macro_f1 = float(f1_score(y_target, y_pred, average='macro', labels=present_classes, zero_division=0))
        weighted_f1 = float(f1_score(y_target, y_pred, average='weighted', labels=present_classes, zero_division=0))
        
        # Multi-class Log Loss
        # Ensure log_loss uses float64 and valid 7-class probability matrix
        loss_val = float(log_loss(y_target, probs, labels=list(range(7))))
        
        print(f'  - Accuracy: {acc:.5f} | Bal Acc: {bacc:.5f} | Macro-F1: {macro_f1:.5f} | LogLoss: {loss_val:.5f}')
        
        evaluation_records.append({
            'model_id': m_id,
            'algorithm': m_algo,
            'seed': m_seed,
            'partition': target_partition_key,
            'rows_evaluated': len(y_target),
            'accuracy': acc,
            'balanced_accuracy': bacc,
            'macro_f1': macro_f1,
            'weighted_f1': weighted_f1,
            'log_loss': loss_val
        })
        
        # Confusion Matrix (7x7)
        cm = confusion_matrix(y_target, y_pred, labels=list(range(7)))
        confusion_matrices[m_id] = cm
        
        # Per-Class Metrics with Explicit Absent-Class Handling
        for c in range(7):
            c_name = CLASS_LABELS[c]
            c_mask = (y_target == c)
            c_support = int(np.sum(c_mask))
            if c_support > 0:
                c_prec = float(precision_score(y_target == c, y_pred == c, zero_division=0))
                c_rec = float(recall_score(y_target == c, y_pred == c, zero_division=0))
                c_f1 = float(f1_score(y_target == c, y_pred == c, zero_division=0))
                c_status = 'EVALUATED'
            else:
                c_prec = np.nan
                c_rec = np.nan
                c_f1 = np.nan
                c_status = 'NOT_PRESENT_IN_PARTITION'
                
            per_class_records.append({
                'model_id': m_id,
                'algorithm': m_algo,
                'seed': m_seed,
                'class_id': c,
                'class_name': c_name,
                'support': c_support,
                'precision': c_prec,
                'recall': c_rec,
                'f1_score': c_f1,
                'evaluation_status': c_status
            })
            
    df_eval_summary = pd.DataFrame(evaluation_records)
    eval_csv_path = os.path.join(RESULTS_TABLES_DIR, 'MODEL_EVALUATION_METRICS_SUMMARY.csv')
    df_eval_summary.to_csv(eval_csv_path, index=False)
    print(f'\\n[Results Saved] Overall evaluation metrics written to: {eval_csv_path}')
    
    df_per_class = pd.DataFrame(per_class_records)
    per_class_csv_path = os.path.join(RESULTS_TABLES_DIR, 'PER_CLASS_DETAILED_METRICS.csv')
    df_per_class.to_csv(per_class_csv_path, index=False)
    print(f'[Results Saved] Per-class detailed metrics written to: {per_class_csv_path}')
    
    # Display formatted evaluation summary
    print('\\n=== MODEL PERFORMANCE SUMMARY TABLE ===')
    print(df_eval_summary[['model_id', 'algorithm', 'seed', 'accuracy', 'balanced_accuracy', 'macro_f1', 'log_loss']].to_string(index=False))

print('\\n[Cell 10 Finished] Comprehensive model evaluation completed.')
'''

# Define Cell 11
cell11_text = '''# CELL 11: Cross-Seed and Cross-Model Statistical Comparison
import os
import numpy as np
import pandas as pd

print('=' * 75)
print('=== CELL 11: CROSS-SEED & CROSS-MODEL STATISTICAL COMPARISON ===')
print('=' * 75)

eval_csv_path = os.path.join(RESULTS_TABLES_DIR, 'MODEL_EVALUATION_METRICS_SUMMARY.csv')
per_class_csv_path = os.path.join(RESULTS_TABLES_DIR, 'PER_CLASS_DETAILED_METRICS.csv')

if not (os.path.exists(eval_csv_path) and os.path.exists(per_class_csv_path)):
    print('[Statistical Comparison Notice] Model evaluation metrics not found. Deferred until Cell 10 execution.')
else:
    df_eval = pd.read_csv(eval_csv_path)
    df_per_class = pd.read_csv(per_class_csv_path)
    
    # 1. Overall Metrics Cross-Seed Statistics (Mean ± Sample Std across Seeds 2026, 2027, 2028)
    metrics_to_agg = ['accuracy', 'balanced_accuracy', 'macro_f1', 'weighted_f1', 'log_loss']
    stat_records = []
    
    for algo in ['LightGBM', 'XGBoost', 'RandomForest']:
        algo_df = df_eval[df_eval['algorithm'] == algo]
        if algo_df.empty:
            continue
        rec = {'algorithm': algo, 'runs_count': len(algo_df)}
        for m in metrics_to_agg:
            vals = algo_df[m].values
            rec[f'{m}_mean'] = float(np.mean(vals))
            rec[f'{m}_std'] = float(np.std(vals, ddof=1)) if len(vals) > 1 else 0.0
            rec[f'{m}_formatted'] = f"{rec[f'{m}_mean']:.4f} ± {rec[f'{m}_std']:.4f}"
        stat_records.append(rec)
        
    df_stats = pd.DataFrame(stat_records)
    stat_csv_path = os.path.join(RESULTS_TABLES_DIR, 'CROSS_SEED_STATISTICAL_COMPARISON.csv')
    df_stats.to_csv(stat_csv_path, index=False)
    print(f'[Stats Saved] Cross-seed statistical summary written to: {stat_csv_path}')
    
    # 2. Per-Class Recall Comparison (Mean ± Std)
    class_stat_records = []
    for c in range(7):
        c_name = CLASS_LABELS[c]
        c_df = df_per_class[df_per_class['class_id'] == c]
        if c_df['evaluation_status'].iloc[0] == 'NOT_PRESENT_IN_PARTITION':
            continue
            
        row = {'class_id': c, 'class_name': c_name, 'support': int(c_df['support'].iloc[0])}
        for algo in ['LightGBM', 'XGBoost', 'RandomForest']:
            algo_c = c_df[c_df['algorithm'] == algo]
            rec_vals = algo_c['recall'].dropna().values
            f1_vals = algo_c['f1_score'].dropna().values
            if len(rec_vals) > 0:
                r_mean, r_std = float(np.mean(rec_vals)), float(np.std(rec_vals, ddof=1)) if len(rec_vals) > 1 else 0.0
                f1_mean, f1_std = float(np.mean(f1_vals)), float(np.std(f1_vals, ddof=1)) if len(f1_vals) > 1 else 0.0
                row[f'{algo}_Recall'] = f"{r_mean * 100:.2f}% ± {r_std * 100:.2f}%"
                row[f'{algo}_F1'] = f"{f1_mean:.4f} ± {f1_std:.4f}"
            else:
                row[f'{algo}_Recall'] = 'N/A'
                row[f'{algo}_F1'] = 'N/A'
        class_stat_records.append(row)
        
    df_class_stats = pd.DataFrame(class_stat_records)
    class_stat_csv_path = os.path.join(RESULTS_TABLES_DIR, 'PER_CLASS_STATISTICAL_COMPARISON.csv')
    df_class_stats.to_csv(class_stat_csv_path, index=False)
    print(f'[Stats Saved] Per-class statistical comparison written to: {class_stat_csv_path}')
    
    print('\\n=== OVERALL MODEL STATISTICAL COMPARISON (MEAN ± STD) ===')
    display_cols = ['algorithm', 'accuracy_formatted', 'balanced_accuracy_formatted', 'macro_f1_formatted', 'log_loss_formatted']
    print(df_stats[display_cols].to_string(index=False))
    
    print('\\n=== PER-ATTACK-TYPE DETECTION PERFORMANCE ===')
    print(df_class_stats.to_string(index=False))

print('\\n[Cell 11 Finished] Cross-seed statistical aggregation completed.')
'''

# Define Cell 12
cell12_text = '''# CELL 12: ROC and Precision–Recall Evaluation
import os
import numpy as np
import pandas as pd
from sklearn.metrics import roc_curve, auc, precision_recall_curve, average_precision_score

print('=' * 75)
print('=== CELL 12: MULTICLASS ROC & PRECISION-RECALL CURVE EVALUATION ===')
print('=' * 75)

roc_pr_results = []
roc_curve_data = {}
pr_curve_data = {}

if not trained_models:
    print('[ROC/PR Notice] Trained models not available. Skipping ROC & Precision-Recall evaluation.')
else:
    target_partition_key = 'holdout' if 'holdout' in eval_datasets else 'validation'
    eval_data = eval_datasets[target_partition_key]
    X_target = eval_data['X']
    y_target = eval_data['y']
    
    print(f'[ROC/PR] Calculating curves on partition: {eval_data["name"]}')
    
    for m_id, m_dict in trained_models.items():
        m_obj = m_dict['model']
        m_algo = m_dict['algorithm']
        m_seed = m_dict['seed']
        probs = predict_probabilities_seven_class(m_obj, m_algo, X_target)
        
        roc_curve_data[m_id] = {}
        pr_curve_data[m_id] = {}
        
        for c in range(7):
            c_name = CLASS_LABELS[c]
            y_binary = (y_target == c).astype(int)
            pos_count = int(np.sum(y_binary == 1))
            neg_count = int(np.sum(y_binary == 0))
            
            # Support validation: Curves require both positive and negative examples
            if pos_count > 0 and neg_count > 0:
                y_score = probs[:, c]
                fpr, tpr, _ = roc_curve(y_binary, y_score)
                roc_auc = float(auc(fpr, tpr))
                
                prec, rec, _ = precision_recall_curve(y_binary, y_score)
                pr_auc = float(average_precision_score(y_binary, y_score))
                
                roc_curve_data[m_id][c] = {'fpr': fpr, 'tpr': tpr, 'auc': roc_auc}
                pr_curve_data[m_id][c] = {'precision': prec, 'recall': rec, 'pr_auc': pr_auc}
                status = 'VALID'
            else:
                roc_auc = np.nan
                pr_auc = np.nan
                status = 'ZERO_SUPPORT_METRIC_UNAVAILABLE'
                
            roc_pr_results.append({
                'model_id': m_id,
                'algorithm': m_algo,
                'seed': m_seed,
                'class_id': c,
                'class_name': c_name,
                'positive_samples': pos_count,
                'roc_auc': roc_auc,
                'pr_auc': pr_auc,
                'curve_status': status
            })
            
    df_roc_pr = pd.DataFrame(roc_pr_results)
    roc_pr_csv_path = os.path.join(RESULTS_TABLES_DIR, 'ROC_AND_PR_AUC_METRICS.csv')
    df_roc_pr.to_csv(roc_pr_csv_path, index=False)
    print(f'[Results Saved] ROC & Precision-Recall AUC metrics written to: {roc_pr_csv_path}')
    
    # Display table of valid classes
    valid_df = df_roc_pr[df_roc_pr['curve_status'] == 'VALID']
    print('\\n=== ROC-AUC AND PR-AUC SUMMARY (SAMPLE) ===')
    print(valid_df[['model_id', 'class_name', 'positive_samples', 'roc_auc', 'pr_auc']].head(14).to_string(index=False))

print('\\n[Cell 12 Finished] ROC and Precision-Recall curve evaluation completed.')
'''

# Define Cell 13
cell13_text = '''# CELL 13: Feature Importance Analysis
import os
import numpy as np
import pandas as pd

print('=' * 75)
print('=== CELL 13: COMPREHENSIVE FEATURE IMPORTANCE ANALYSIS ===')
print('=' * 75)

if not trained_models:
    print('[Feature Importance Notice] Models not yet trained. Skipping importance extraction.')
else:
    importance_records = []
    
    for m_id, m_dict in trained_models.items():
        m_obj = m_dict['model']
        m_algo = m_dict['algorithm']
        m_seed = m_dict['seed']
        
        if m_algo == 'LightGBM':
            # Gain-based feature importance
            raw_gain = m_obj.feature_importance(importance_type='gain')
            total_gain = np.sum(raw_gain) if np.sum(raw_gain) > 0 else 1.0
            norm_imp = (raw_gain / total_gain) * 100.0
            metric_type = 'split_gain'
        elif m_algo == 'XGBoost':
            score_dict = m_obj.get_score(importance_type='gain')
            # Map f0..f72 to FEATURE_COLS_73
            raw_gain = np.zeros(len(FEATURE_COLS_73), dtype=np.float64)
            for i, col in enumerate(FEATURE_COLS_73):
                raw_gain[i] = score_dict.get(f'f{i}', score_dict.get(col, 0.0))
            total_gain = np.sum(raw_gain) if np.sum(raw_gain) > 0 else 1.0
            norm_imp = (raw_gain / total_gain) * 100.0
            metric_type = 'total_gain'
        elif m_algo == 'RandomForest':
            raw_imp = m_obj.feature_importances_
            norm_imp = (raw_imp / np.sum(raw_imp)) * 100.0
            metric_type = 'mean_decrease_impurity'
            
        for i, col in enumerate(FEATURE_COLS_73):
            importance_records.append({
                'model_id': m_id,
                'algorithm': m_algo,
                'seed': m_seed,
                'feature_index': i,
                'feature_name': col,
                'importance_percentage': float(norm_imp[i]),
                'metric_type': metric_type
            })
            
    df_imp = pd.DataFrame(importance_records)
    imp_csv_path = os.path.join(RESULTS_TABLES_DIR, 'FEATURE_IMPORTANCE_ALL_MODELS.csv')
    df_imp.to_csv(imp_csv_path, index=False)
    print(f'[Importance Saved] Full feature importance catalog written to: {imp_csv_path}')
    
    # Calculate consensus top-20 features across all algorithms
    consensus = df_imp.groupby('feature_name')['importance_percentage'].mean().reset_index()
    consensus = consensus.sort_values(by='importance_percentage', ascending=False).reset_index(drop=True)
    consensus.index += 1
    top20_consensus = consensus.head(20)
    
    top20_csv_path = os.path.join(RESULTS_TABLES_DIR, 'TOP20_CONSENSUS_FEATURES.csv')
    top20_consensus.to_csv(top20_csv_path, index_label='rank')
    print(f'[Consensus Saved] Top 20 consensus features written to: {top20_csv_path}')
    
    print('\\n=== TOP 10 CONSENSUS FEATURES ACROSS ALL THREE ALGORITHMS ===')
    for rank, r in top20_consensus.head(10).iterrows():
        print(f"  Rank {rank:2d}: {r['feature_name']:<35} ({r['importance_percentage']:.2f}%)")

print('\\n[Cell 13 Finished] Feature importance extraction completed.')
'''

# Define Cell 14
cell14_text = '''# CELL 14: Publication-Quality Experimental Figures (600 DPI, Vector PDF, SVG)
import os
import matplotlib
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import pandas as pd

print('=' * 75)
print('=== CELL 14: PUBLICATION-QUALITY FIGURE GENERATOR (600 DPI / PDF / SVG) ===')
print('=' * 75)

# Output directory tree
FIG_ROOT = os.path.join(STORAGE_ROOT, 'results/publication_figures')
FIG_DIRS = {
    'methodology': os.path.join(FIG_ROOT, 'methodology'),
    'model_performance': os.path.join(FIG_ROOT, 'model_performance'),
    'confusion_matrices': os.path.join(FIG_ROOT, 'confusion_matrices'),
    'roc_pr_curves': os.path.join(FIG_ROOT, 'roc_pr_curves'),
    'feature_importance': os.path.join(FIG_ROOT, 'feature_importance'),
    'comparisons': os.path.join(FIG_ROOT, 'comparisons')
}

for d in FIG_DIRS.values():
    os.makedirs(d, exist_ok=True)

# Publication styling defaults (IEEE / Springer two-column compliant)
plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['figure.dpi'] = 600
plt.rcParams['savefig.dpi'] = 600
plt.rcParams['font.size'] = 9
plt.rcParams['axes.labelsize'] = 10
plt.rcParams['axes.titlesize'] = 11
plt.rcParams['xtick.labelsize'] = 8
plt.rcParams['ytick.labelsize'] = 8
plt.rcParams['legend.fontsize'] = 8
plt.rcParams['figure.titlesize'] = 12

figure_registry = []

def save_publication_figure(fig, category: str, base_name: str, fig_num: int, caption: str, purpose: str):
    """Exports figure in 600 DPI PNG, vector PDF, and vector SVG formats."""
    cat_dir = FIG_DIRS[category]
    png_path = os.path.join(cat_dir, f'{base_name}.png')
    pdf_path = os.path.join(cat_dir, f'{base_name}.pdf')
    svg_path = os.path.join(cat_dir, f'{base_name}.svg')
    
    fig.savefig(png_path, dpi=600, bbox_inches='tight')
    fig.savefig(pdf_path, format='pdf', bbox_inches='tight')
    fig.savefig(svg_path, format='svg', bbox_inches='tight')
    plt.close(fig)
    
    figure_registry.append({
        'figure_number': f'Figure {fig_num}',
        'file_name': f'{base_name}.png',
        'category': category,
        'caption': caption,
        'purpose': purpose,
        'png_path': png_path,
        'pdf_path': pdf_path,
        'svg_path': svg_path
    })
    print(f'[Figure Generated] Fig {fig_num}: {base_name} exported to {category}/ (PNG/PDF/SVG)')

# =========================================================================
# SECTION A: METHODOLOGY & ARCHITECTURE DIAGRAMS (CAN GENERATE IMMEDIATELY)
# =========================================================================
print('\\n--- Generating Methodology and Architectural Blueprint Figures ---')

# Figure 1: End-to-End AI-NIDS Proposed Architecture
fig1, ax1 = plt.subplots(figsize=(10, 5), dpi=600)
ax1.axis('off')
ax1.set_xlim(0, 10)
ax1.set_ylim(0, 5)

# Boxes
p_box = dict(boxstyle='round,pad=0.5', facecolor='#E3F2FD', edgecolor='#1565C0', lw=1.5)
m_box = dict(boxstyle='round,pad=0.5', facecolor='#E8F5E9', edgecolor='#2E7D32', lw=1.5)
c_box = dict(boxstyle='round,pad=0.5', facecolor='#FFF3E0', edgecolor='#E65100', lw=1.5)
o_box = dict(boxstyle='round,pad=0.5', facecolor='#EDE7F6', edgecolor='#4527A0', lw=1.5)

ax1.text(1.2, 3.5, "Raw Network Traffic\\n(CIC-IDS2017 + CSE-2018)\\n3.47M Model Flows", ha='center', va='center', bbox=p_box, fontsize=8)
ax1.text(3.8, 3.5, "Preprocessing & Schema\\n73 Canonical Features\\nPooled Imputation", ha='center', va='center', bbox=p_box, fontsize=8)
ax1.text(6.4, 3.5, "Multi-Algorithm Training\\nLightGBM / XGBoost / RF\\n3 Seeds (2026, 2027, 2028)", ha='center', va='center', bbox=m_box, fontsize=8)
ax1.text(8.8, 3.5, "Unified Probability\\n(N, 7) float64 Scores\\nStreaming Parquet", ha='center', va='center', bbox=m_box, fontsize=8)

ax1.text(3.8, 1.5, "Calibration Partition\\n14 Windows (289k Flows)\\nTemporal Baseline", ha='center', va='center', bbox=c_box, fontsize=8)
ax1.text(6.4, 1.5, "Window-Level Conformal\\nCalibration (Method M2)\\nalpha_joint=0.01, delta=0.10", ha='center', va='center', bbox=c_box, fontsize=8)
ax1.text(8.8, 1.5, "Calibrated Alarm Stream\\nGuaranteed False-Alarm Budget\\nStrict Per-Channel Compliance", ha='center', va='center', bbox=o_box, fontsize=8)

# Connectors
arrow = dict(arrowstyle='->', lw=1.5, color='#37474F')
ax1.annotate('', xy=(2.4, 3.5), xytext=(2.0, 3.5), arrowprops=arrow)
ax1.annotate('', xy=(5.0, 3.5), xytext=(4.8, 3.5), arrowprops=arrow)
ax1.annotate('', xy=(7.6, 3.5), xytext=(7.4, 3.5), arrowprops=arrow)
ax1.annotate('', xy=(8.8, 2.2), xytext=(8.8, 2.8), arrowprops=arrow)
ax1.annotate('', xy=(5.0, 1.5), xytext=(4.7, 1.5), arrowprops=arrow)
ax1.annotate('', xy=(7.6, 1.5), xytext=(7.4, 1.5), arrowprops=arrow)

ax1.set_title("Figure 1: End-to-End Proposed AI-NIDS Architecture with Two-Tier Conformal Calibration", fontsize=11, fontweight='bold', pad=15)
save_publication_figure(fig1, 'methodology', 'fig1_proposed_nids_architecture', 1, 
    "High-level block diagram of proposed AI-NIDS pipeline uniting multi-dataset training and two-tier conformal calibration.",
    "System architecture overview for Methodology section of dissertation and research papers.")

# Figure 2: Seven-Class Dataset Preprocessing & Slicing Protocol
fig2, ax2 = plt.subplots(figsize=(9, 4.5), dpi=600)
ax2.axis('off')
ax2.set_xlim(0, 9)
ax2.set_ylim(0, 4.5)

d17_box = dict(boxstyle='square,pad=0.4', facecolor='#BBDEFB', edgecolor='#0D47A1', lw=1.2)
d18_box = dict(boxstyle='square,pad=0.4', facecolor='#C8E6C9', edgecolor='#1B5E20', lw=1.2)
pipe_box = dict(boxstyle='round,pad=0.4', facecolor='#FFF9C4', edgecolor='#F57F17', lw=1.2)
out_box = dict(boxstyle='round,pad=0.5', facecolor='#D1C4E9', edgecolor='#311B92', lw=1.5)

ax2.text(1.5, 3.5, "CIC-IDS2017 Dataset\\nPrimary Train: 1,062,665\\nHoldout: 52,918\\nValidation: 77,429", ha='center', va='center', bbox=d17_box, fontsize=8)
ax2.text(1.5, 1.5, "CSE-CIC-IDS2018 Dataset\\n5 Daily CSV Files (AWS S3)\\nFirst 60% Chronological Slice\\nSystematic Benign Sampling", ha='center', va='center', bbox=d18_box, fontsize=8)
ax2.text(4.5, 2.5, "Schema Harmonization\\n- 73 Shared Flow Features\\n- Exclude Port Artifacts\\n- True Pooled Medians\\n  (Flow Bytes/s: 556.7935\\n   Flow Pkts/s: 80.9516)", ha='center', va='center', bbox=pipe_box, fontsize=8)
ax2.text(7.5, 2.5, "Combined Model-Fitting Corpus\\nExactly 3,466,190 Flows\\n- Benign: 3,035,835 (87.58%)\\n- Monitored Attacks: 430,355\\n(Closed 7-Class Head)", ha='center', va='center', bbox=out_box, fontsize=8)

ax2.annotate('', xy=(3.2, 2.8), xytext=(2.6, 3.2), arrowprops=arrow)
ax2.annotate('', xy=(3.2, 2.2), xytext=(2.6, 1.8), arrowprops=arrow)
ax2.annotate('', xy=(6.2, 2.5), xytext=(5.8, 2.5), arrowprops=arrow)

ax2.set_title("Figure 2: Multi-Dataset Slicing, Preprocessing & Imputation Harmonization Pipeline", fontsize=11, fontweight='bold', pad=15)
save_publication_figure(fig2, 'methodology', 'fig2_dataset_harmonization_workflow', 2,
    "Chronological slicing, feature alignment, and pooled median imputation protocol creating the 3.47M-flow corpus.",
    "Data engineering transparency and leak-free partition isolation diagram.")

# Figure 3: Nine-Run Experimental Protocol Architecture
fig3, ax3 = plt.subplots(figsize=(8, 4), dpi=600)
ax3.axis('off')
ax3.set_xlim(0, 8)
ax3.set_ylim(0, 4)

run_box = dict(boxstyle='round,pad=0.3', facecolor='#F5F5F5', edgecolor='#424242', lw=1.0)
head_box = dict(boxstyle='square,pad=0.4', facecolor='#CFD8DC', edgecolor='#263238', lw=1.2)

ax3.text(1.5, 3.2, "LightGBM\\n(num_leaves=64, lr=0.1)\\nEarly Stop: Macro-F1", ha='center', va='center', bbox=head_box, fontsize=8, fontweight='bold')
ax3.text(4.0, 3.2, "XGBoost\\n(max_depth=10, eta=0.1)\\nCUDA Accelerated", ha='center', va='center', bbox=head_box, fontsize=8, fontweight='bold')
ax3.text(6.5, 3.2, "Random Forest\\n(300 Trees, CPU Multicore)\\nHigh-RAM Safety Gate", ha='center', va='center', bbox=head_box, fontsize=8, fontweight='bold')

seeds = [2026, 2027, 2028]
y_pos = [2.2, 1.4, 0.6]
for i, s in enumerate(seeds):
    ax3.text(1.5, y_pos[i], f"LGBM Seed {s}\\nSidecar & Digest", ha='center', va='center', bbox=run_box, fontsize=7)
    ax3.text(4.0, y_pos[i], f"XGB Seed {s}\\nSidecar & Digest", ha='center', va='center', bbox=run_box, fontsize=7)
    ax3.text(6.5, y_pos[i], f"RF Seed {s}\\nSidecar & Digest", ha='center', va='center', bbox=run_box, fontsize=7)

ax3.set_title("Figure 3: Nine-Run Triplicate Random Seed Experimental Design Matrix", fontsize=11, fontweight='bold', pad=15)
save_publication_figure(fig3, 'methodology', 'fig3_experimental_training_protocol', 3,
    "Nine-run experimental training matrix evaluating LightGBM, XGBoost, and Random Forest across seeds 2026, 2027, and 2028.",
    "Experimental protocol illustration for Research Paper Methodology section.")

# =========================================================================
# SECTION B: PERFORMANCE FIGURES (RENDERED WHEN EVALUATION DATA IS PRESENT)
# =========================================================================
if trained_models and os.path.exists(per_class_csv_path):
    print('\\n--- Generating Experimental Results and Performance Figures ---')
    df_eval = pd.read_csv(eval_csv_path)
    df_per_class = pd.read_csv(per_class_csv_path)
    
    # Figure 4: Cross-Model Macro-F1 and Balanced Accuracy Comparison
    fig4, ax4 = plt.subplots(figsize=(7, 4), dpi=600)
    algos = ['LightGBM', 'XGBoost', 'RandomForest']
    x = np.arange(len(algos))
    width = 0.35
    
    f1_means = [df_eval[df_eval['algorithm'] == a]['macro_f1'].mean() for a in algos]
    f1_stds = [df_eval[df_eval['algorithm'] == a]['macro_f1'].std() for a in algos]
    bacc_means = [df_eval[df_eval['algorithm'] == a]['balanced_accuracy'].mean() for a in algos]
    bacc_stds = [df_eval[df_eval['algorithm'] == a]['balanced_accuracy'].std() for a in algos]
    
    rects1 = ax4.bar(x - width/2, f1_means, width, yerr=f1_stds, label='Macro-F1', color='#1E88E5', capsize=4, edgecolor='black', lw=0.8)
    rects2 = ax4.bar(x + width/2, bacc_means, width, yerr=bacc_stds, label='Balanced Accuracy', color='#43A047', capsize=4, edgecolor='black', lw=0.8)
    
    ax4.set_ylabel('Score')
    ax4.set_title('Figure 4: Cross-Model Performance Comparison (Mean ± Std across 3 Seeds)', fontweight='bold')
    ax4.set_xticks(x)
    ax4.set_xticklabels(algos, fontweight='bold')
    ax4.legend(loc='lower right')
    ax4.set_ylim(0, 1.1)
    ax4.grid(axis='y', linestyle='--', alpha=0.5)
    
    save_publication_figure(fig4, 'model_performance', 'fig4_cross_model_macro_f1_bacc', 4,
        "Comparison of Macro-F1 and Balanced Accuracy across LightGBM, XGBoost, and Random Forest.",
        "Core performance benchmarking chart for Results section.")

    # Figure 5: Per-Attack Class Detection Recall Comparison
    fig5, ax5 = plt.subplots(figsize=(9, 4.5), dpi=600)
    # Filter attack classes present in evaluation
    att_classes = [c for c in range(1, 7) if df_per_class[df_per_class['class_id'] == c]['support'].iloc[0] > 0]
    att_labels = [CLASS_LABELS[c] for c in att_classes]
    x_att = np.arange(len(att_classes))
    w_att = 0.25
    
    colors = ['#1E88E5', '#FB8C00', '#43A047']
    for idx, algo in enumerate(algos):
        rec_means = [df_per_class[(df_per_class['algorithm'] == algo) & (df_per_class['class_id'] == c)]['recall'].mean() * 100 for c in att_classes]
        rec_stds = [df_per_class[(df_per_class['algorithm'] == algo) & (df_per_class['class_id'] == c)]['recall'].std() * 100 for c in att_classes]
        ax5.bar(x_att + (idx - 1)*w_att, rec_means, w_att, yerr=rec_stds, label=algo, color=colors[idx], capsize=3, edgecolor='black', lw=0.8)
        
    ax5.set_ylabel('Detection Recall (%)')
    ax5.set_title('Figure 5: Per-Attack-Channel Detection Recall Comparison (Mean ± Std)', fontweight='bold')
    ax5.set_xticks(x_att)
    ax5.set_xticklabels(att_labels, rotation=15, ha='right', fontsize=8)
    ax5.legend(loc='upper right')
    ax5.set_ylim(0, 110)
    ax5.grid(axis='y', linestyle='--', alpha=0.5)
    
    save_publication_figure(fig5, 'model_performance', 'fig5_per_attack_recall_comparison', 5,
        "Detection recall across monitored attack types for LightGBM, XGBoost, and Random Forest.",
        "Attack channel sensitivity analysis for Dissertation Evaluation chapter.")

    # Figure 6: Top-15 Consensus Feature Importance
    if os.path.exists(top20_csv_path):
        fig6, ax6 = plt.subplots(figsize=(8, 5), dpi=600)
        top15 = pd.read_csv(top20_csv_path).head(15).iloc[::-1]
        ax6.barh(top15['feature_name'], top15['importance_percentage'], color='#3949AB', edgecolor='black', lw=0.8)
        ax6.set_xlabel('Consensus Relative Importance (%)')
        ax6.set_title('Figure 6: Top 15 Consensus Features Across All Three Model Architectures', fontweight='bold')
        ax6.grid(axis='x', linestyle='--', alpha=0.5)
        save_publication_figure(fig6, 'feature_importance', 'fig6_top15_consensus_features', 6,
            "Top 15 ranking consensus flow features across GBDT and Random Forest models.",
            "Feature importance interpretation figure for Feature Engineering chapter.")

# Write master Figure Index
df_fig_idx = pd.DataFrame(figure_registry)
fig_idx_csv = os.path.join(FIG_ROOT, 'FIGURE_INDEX.csv')
fig_idx_md = os.path.join(FIG_ROOT, 'FIGURE_INDEX.md')
df_fig_idx.to_csv(fig_idx_csv, index=False)

with open(fig_idx_md, 'w', encoding='utf-8') as f:
    f.write("# PHASE 2 STAGE 3: ACADEMIC PUBLICATION FIGURE INDEX\\n\\n")
    f.write("| Figure Number | Filename | Category | Caption | Purpose |\\n")
    f.write("| :--- | :--- | :--- | :--- | :--- |\\n")
    for _, r in df_fig_idx.iterrows():
        f.write(f"| **{r['figure_number']}** | `{r['file_name']}` | `{r['category']}` | {r['caption']} | {r['purpose']} |\\n")

print(f'\\n[Figure Index Saved] Cataloged {len(df_fig_idx)} publication figures to {fig_idx_csv}')
print('[Cell 14 Finished] 600 DPI publication figures generated cleanly.')
'''

# Define Cell 15
cell15_text = '''# CELL 15: Final Result Tables and Summary Export
import os
import pandas as pd

print('=' * 75)
print('=== CELL 15: FINAL PUBLICATION-READY TABLES & EXECUTIVE SUMMARY ===')
print('=' * 75)

summary_md_path = os.path.join(RESULTS_DIR, 'EXECUTIVE_EXPERIMENTAL_FINDINGS.md')

with open(summary_md_path, 'w', encoding='utf-8') as f:
    f.write("# PHASE 2 STAGE 3: EXECUTIVE EXPERIMENTAL FINDINGS & AUDIT SUMMARY\\n\\n")
    f.write("**Dissertation Title:** Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection\\n")
    f.write("**Governing Standard:** NIDS Methodology Final v3.2.3 and Final Clarification Erratum\\n")
    f.write("**Phase:** Phase 2 Stage 3 Primary Model Training & Evaluation\\n\\n")
    f.write("## 1. Experimental Overview\\n")
    f.write("- **Model-Fitting Corpus:** 3,466,190 closed-world flows (3,035,835 Benign + 430,355 monitored attacks across 6 channels).\\n")
    f.write("- **Canonical Feature Schema:** 73 flow features strictly omitting port numbers.\\n")
    f.write("- **Model Runs:** 9 models (LightGBM, XGBoost, Random Forest across Seeds 2026, 2027, 2028).\\n\\n")
    
    if os.path.exists(stat_csv_path):
        f.write("## 2. Quantitative Performance Summary (Mean ± Sample Std across 3 Seeds)\\n\\n")
        df_st = pd.read_csv(stat_csv_path)
        f.write(df_st[['algorithm', 'accuracy_formatted', 'balanced_accuracy_formatted', 'macro_f1_formatted', 'log_loss_formatted']].to_markdown(index=False))
        f.write("\\n\\n")
    else:
        f.write("## 2. Quantitative Performance Summary\\n*Pending model training authorization and execution.*\\n\\n")
        
    f.write("## 3. Methodological Governance & Anti-Fabrication Sign-off\\n")
    f.write("1. **Immutable Phase 1 Preservation:** Phase 1 confirmatory CIC-IDS2017 results remain frozen and unaltered.\\n")
    f.write("2. **Exploratory Multi-Dataset Scope:** Phase 2 pooled training results are reported strictly as exploratory multi-dataset evidence.\\n")
    f.write("3. **Zero Synthetic Model Fitting:** All evaluations derive strictly from actual physical model checkpoints.\\n")

print(f'[Summary Exported] Executive findings written to: {summary_md_path}')
print('\\n[Pipeline Complete] Stage 3 Experimental Pipeline successfully constructed and ready.')
'''

# Assemble all 15 cells
all_cells_data = [
    # Index 0: Header markdown (preserved)
    final_cells[0],
    # Index 1: Cell 1 (preserved)
    final_cells[1],
    # Index 2: Cell 2 (preserved)
    final_cells[2],
    # Index 3: Cell 3 (preserved)
    final_cells[3],
    # Index 4: Cell 4 (preserved)
    final_cells[4],
    # Index 5: Cell 5 (preserved)
    final_cells[5],
    # Index 6: Cell 6 (replacement)
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [line + '\n' for line in cell6_text.splitlines()]
    },
    # Index 7: Cell 7 (replacement)
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [line + '\n' for line in cell7_text.splitlines()]
    },
    # Index 8: Cell 8 (replacement)
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [line + '\n' for line in cell8_text.splitlines()]
    },
    # Index 9: Cell 9 (new)
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [line + '\n' for line in cell9_text.splitlines()]
    },
    # Index 10: Cell 10 (new)
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [line + '\n' for line in cell10_text.splitlines()]
    },
    # Index 11: Cell 11 (new)
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [line + '\n' for line in cell11_text.splitlines()]
    },
    # Index 12: Cell 12 (new)
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [line + '\n' for line in cell12_text.splitlines()]
    },
    # Index 13: Cell 13 (new)
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [line + '\n' for line in cell13_text.splitlines()]
    },
    # Index 14: Cell 14 (new)
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [line + '\n' for line in cell14_text.splitlines()]
    },
    # Index 15: Cell 15 (new)
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [line + '\n' for line in cell15_text.splitlines()]
    }
]

nb['cells'] = all_cells_data

# Save to notebooks/Phase2_Stage3_Primary_Training.ipynb
with open('notebooks/Phase2_Stage3_Primary_Training.ipynb', 'w', encoding='utf-8') as f:
    json.dump(nb, f, indent=1)

# Save to Phase2_Stage3_Primary_Training_FINAL_COLAB.ipynb
with open('Phase2_Stage3_Primary_Training_FINAL_COLAB.ipynb', 'w', encoding='utf-8') as f:
    json.dump(nb, f, indent=1)

print(f"Successfully assembled complete 15-cell notebook in both locations!")
print(f"Total cells: {len(nb['cells'])}")
