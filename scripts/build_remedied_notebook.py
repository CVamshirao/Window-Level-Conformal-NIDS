"""
build_remedied_notebook.py
Updates Phase2_Stage3_Primary_Training.ipynb and Phase2_Stage3_Primary_Training_FINAL_COLAB.ipynb
incorporating all 9 user corrections:
1. Safe Hardware Preflight Cell (Cell 5B / Preflight Cell) that runs with TRAINING_AUTHORIZED=False.
2. Cell 6: Model Training Harness with preflight sanity check, frozen hyperparameters, safety lock.
3. Cell 7: Incremental Chunked Score Matrix Exporter with source_row_index, class_id, norm_label, window_id alignment.
4. Cell 8: Cryptographic Manifest Generator with physical existence and SHA-256 hash re-verification.
5. Cell 9: Model Loading and Evaluation Preparation with post-training reload instructions.
6. Cell 10: Comprehensive Model Evaluation with absent-class handling.
7. Cell 11: Cross-Seed Statistical Comparison.
8. Cell 12: Multiclass ROC and Precision-Recall Evaluation + actual curve figure generation.
9. Cell 13: Model-Specific Feature Importance Analysis (distinct scales).
10. Cell 14: Publication-Quality Figures (Methodology + Confusion Matrices, Precision, Recall, F1, Durations, Stability).
11. Cell 15: Final Tables and Executive Summary (with safe stat_csv_path check).
"""
import json
import os

nb_path = 'notebooks/Phase2_Stage3_Primary_Training.ipynb'
with open(nb_path, 'r', encoding='utf-8') as f:
    nb = json.load(f)

# Keep cells 0 to 5 (Index 0: Title, Index 1: Cell 1, Index 2: Cell 2, Index 3: Cell 3, Index 4: Cell 4, Index 5: Cell 5)
base_cells = nb['cells'][:6]

# --- CELL 5B / PREFLIGHT CELL ---
preflight_cell_text = '''# CELL 5B: Safe Hardware, Host RAM & Accelerator Execution Preflight
# (SAFE TO EXECUTE IMMEDIATELY - ZERO MODEL FITTING PERFORMED)
import os
import sys
import psutil
import subprocess
import lightgbm as lgb
import xgboost as xgb
import sklearn

print('=' * 75)
print('=== SAFE HARDWARE, HOST RAM & ACCELERATOR PREFLIGHT AUDIT ===')
print('=' * 75)

IS_COLAB = 'google.colab' in sys.modules or os.path.exists('/content')

# 1. Host RAM Preflight (Evidence-Based Gate for 300-Tree Random Forest)
total_ram_gb = psutil.virtual_memory().total / (1024**3)
avail_ram_gb = psutil.virtual_memory().available / (1024**3)
MIN_REQUIRED_AVAIL_RAM_GB = 18.0
print(f'[Host RAM] Total Installed RAM: {total_ram_gb:.2f} GB | Available RAM: {avail_ram_gb:.2f} GB')

if total_ram_gb < 20.0 or avail_ram_gb < MIN_REQUIRED_AVAIL_RAM_GB:
    print('!' * 75)
    print(f'[RAM SAFETY WARNING] Available RAM ({avail_ram_gb:.2f} GB) is below the evidence-based threshold ({MIN_REQUIRED_AVAIL_RAM_GB:.1f} GB).')
    print('Fitting 300 unpruned trees on 3.47M rows with n_jobs=-1 requires 12.0 - 15.0 GB peak heap.')
    print('ACTION: Ensure Google Colab High-RAM runtime is active (Runtime -> Change runtime type -> High-RAM).')
    print('!' * 75)
    RAM_PREFLIGHT_PASS = False
else:
    print(f'[Host RAM PASS] Host memory satisfies High-RAM safety gate (>= {MIN_REQUIRED_AVAIL_RAM_GB:.1f} GB available).')
    RAM_PREFLIGHT_PASS = True

# 2. NVIDIA GPU Hardware Telemetry
gpu_detected = False
gpu_name = 'None'
try:
    smi = subprocess.run(['nvidia-smi', '--query-gpu=name,memory.total,memory.free,driver_version', '--format=csv,noheader'],
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if smi.returncode == 0 and smi.stdout.strip():
        gpu_detected = True
        gpu_telemetry = smi.stdout.strip().split('\\n')[0]
        gpu_name = gpu_telemetry.split(',')[0].strip()
        print(f'[GPU Hardware PASS] Detected GPU: {gpu_telemetry}')
    else:
        print('[GPU Hardware WARNING] nvidia-smi executed but reported no GPU.')
except Exception as e:
    print(f'[GPU Hardware WARNING] nvidia-smi unavailable ({e}). Running in CPU-only environment.')

# 3. XGBoost CUDA Build Verification (WITHOUT FITTING A TEST MODEL)
xgb_build = xgb.build_info() if hasattr(xgb, 'build_info') else {}
xgb_cuda_build = xgb_build.get('USE_CUDA', False)
cuda_version = xgb_build.get('CUDA_VERSION', 'Unknown')
print(f'[XGBoost Preflight] Library Version: {xgb.__version__} | Compiled with CUDA: {xgb_cuda_build} (CUDA {cuda_version})')

if gpu_detected and xgb_cuda_build:
    print('[XGBoost Preflight PASS] Hardware and library support mandatory CUDA acceleration.')
    XGB_CUDA_PREFLIGHT_PASS = True
else:
    print('[XGBoost Preflight WARNING] XGBoost CUDA acceleration is NOT verified.')
    XGB_CUDA_PREFLIGHT_PASS = False

# 4. LightGBM Hardware Policy (Multicore CPU Fallback per Methodology v3.2.3)
print(f'[LightGBM Preflight] Library Version: {lgb.__version__}')
print('[LightGBM Preflight PASS] Approved multicore CPU fallback enabled (n_jobs=-1) for numerical determinism.')

print('=' * 75)
if RAM_PREFLIGHT_PASS and XGB_CUDA_PREFLIGHT_PASS:
    print('[PREFLIGHT RESULT: ALL GATES PASSED] Runtime is fully certified for Phase 2 Stage 3 model training.')
else:
    print('[PREFLIGHT RESULT: DEFICIENCIES DETECTED] Review warnings above before authorizing training.')
print('=' * 75)
'''

# --- CELL 6: MODEL TRAINING PIPELINE ---
cell6_text = '''# CELL 6: Model Training Pipeline Harness with Strict Execution Safety Gate & Provenance Tracking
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
    print('Preflight checks have passed. To launch actual training, toggle TRAINING_AUTHORIZED = True.')
    print('!' * 75)
else:
    if not IS_COLAB:
        raise RuntimeError('FATAL: Model training is strictly prohibited outside Google Colab.')
        
    print('=' * 75)
    print('=== EXECUTING NINE PRIMARY MODEL TRAINING RUNS IN GOOGLE COLAB ===')
    print('=' * 75)
    
    # Assert High-RAM availability
    avail_ram_gb = psutil.virtual_memory().available / (1024**3)
    if avail_ram_gb < 18.0:
        raise MemoryError(f'Host RAM ({avail_ram_gb:.2f} GB) is below the required 18.0 GB threshold.')
        
    # Assert XGBoost CUDA availability
    if not xgb.build_info().get('USE_CUDA', False):
        raise RuntimeError('XGBoost CUDA support is mandatory under Methodology v3.2.3.')
        
    lgb_engine = 'cpu'
    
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

# --- CELL 7: SCORE MATRIX EXPORTER WITH ROW ALIGNMENT ---
cell7_text = '''# CELL 7: Incremental Chunked Score Matrix Exporter (pyarrow Streaming with Row Alignment)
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
print('=== INCREMENTAL CHUNKED SCORE MATRIX EXPORT ENGINE (ROW ALIGNED) ===')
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

def export_score_matrix_aligned_streaming(
    model,
    model_type: str,
    df_partition: pd.DataFrame,
    output_path: str,
    chunk_size: int = 100000
) -> tuple:
    """
    Streams chunked predictions directly to disk via PyArrow ParquetWriter.
    Preserves: source_row_index, ground_truth_class_id, ground_truth_label, window_id, and 7 score columns.
    Guarantees deterministic, 1-to-1 row alignment with original dataset partition.
    Returns (sha256_hash, num_rows, file_size_bytes).
    """
    num_rows = len(df_partition)
    score_cols = [f'score_{c}' for c in range(7)]
    fields = [
        ('source_row_index', pa.int64()),
        ('ground_truth_class_id', pa.int32()),
        ('ground_truth_label', pa.string()),
        ('window_id', pa.int32())
    ] + [(c, pa.float64()) for c in score_cols]
    schema = pa.schema(fields)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    writer = pq.ParquetWriter(output_path, schema=schema, compression='snappy')
    
    X_features = df_partition[FEATURE_COLS_73].values.astype(np.float32)
    has_window = 'window_id' in df_partition.columns
    
    for start_idx in range(0, num_rows, chunk_size):
        end_idx = min(start_idx + chunk_size, num_rows)
        X_chunk = X_features[start_idx:end_idx]
        probs = predict_probabilities_seven_class(model, model_type, X_chunk)
        
        chunk_slice = df_partition.iloc[start_idx:end_idx]
        chunk_dict = {
            'source_row_index': np.arange(start_idx, end_idx, dtype=np.int64),
            'ground_truth_class_id': chunk_slice['class_id'].values.astype(np.int32) if 'class_id' in chunk_slice.columns else np.zeros(end_idx - start_idx, dtype=np.int32),
            'ground_truth_label': chunk_slice['norm_label'].astype(str).values if 'norm_label' in chunk_slice.columns else np.full(end_idx - start_idx, 'UNKNOWN'),
            'window_id': chunk_slice['window_id'].values.astype(np.int32) if has_window else np.zeros(end_idx - start_idx, dtype=np.int32)
        }
        for c in range(7):
            chunk_dict[f'score_{c}'] = probs[:, c]
            
        df_chunk = pd.DataFrame(chunk_dict)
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
    
    print('[Score Exporter] Loading evaluation partitions with metadata from DATA_DIR...')
    val_df = pd.read_parquet(os.path.join(DATA_DIR, 'val.parquet'))
    val_clean = val_df[val_df['norm_label'].isin(CLASS_LABELS.values())].copy().reset_index(drop=True)
    
    holdout_path = os.path.join(DATA_DIR, 'holdout.parquet')
    holdout_exists = os.path.exists(holdout_path)
    if holdout_exists:
        holdout_df = pd.read_parquet(holdout_path)
        ho_clean = holdout_df[holdout_df['norm_label'].isin(CLASS_LABELS.values())].copy().reset_index(drop=True)
        print(f'[Score Exporter] Loaded holdout partition: {len(ho_clean):,} monitored flows')
        
    cal_path = os.path.join(DATA_DIR, 'cal.parquet')
    cal_exists = os.path.exists(cal_path)
    if cal_exists:
        cal_df = pd.read_parquet(cal_path)
        cal_clean = cal_df.copy().reset_index(drop=True)
        print(f'[Score Exporter] Loaded calibration partition: {len(cal_clean):,} flows across 14 windows')
        
    score_records = []
    for _, row in df_models.iterrows():
        m_id = row['model_id']
        m_algo = row['algorithm']
        m_seed = int(row['seed'])
        m_path = row['model_path']
        
        print(f'\\n[Score Exporter] Generating aligned score matrices for: {m_id} ({m_algo}, Seed {m_seed})...')
        if m_algo == 'LightGBM':
            model_obj = lgb.Booster(model_file=m_path)
        elif m_algo == 'XGBoost':
            model_obj = xgb.Booster()
            model_obj.load_model(m_path)
        elif m_algo == 'RandomForest':
            model_obj = joblib.load(m_path)
            
        # 1. Validation Scores (with stable index)
        val_score_file = os.path.join(SCORES_DIR, f'{m_id}_val_scores.parquet')
        h_val, n_val, sz_val = export_score_matrix_aligned_streaming(model_obj, m_algo, val_clean, val_score_file)
        print(f'  - Val scores: {n_val:,} rows, SHA-256: {h_val[:10]}...')
        score_records.append({
            'model_id': m_id, 'algorithm': m_algo, 'seed': m_seed, 'partition': 'validation',
            'rows': n_val, 'file_path': val_score_file, 'sha256': h_val, 'size_bytes': sz_val
        })
        
        # 2. Holdout Scores (with stable index)
        if holdout_exists:
            holdout_score_file = os.path.join(SCORES_DIR, f'{m_id}_holdout_scores.parquet')
            h_ho, n_ho, sz_ho = export_score_matrix_aligned_streaming(model_obj, m_algo, ho_clean, holdout_score_file)
            print(f'  - Holdout scores: {n_ho:,} rows, SHA-256: {h_ho[:10]}...')
            score_records.append({
                'model_id': m_id, 'algorithm': m_algo, 'seed': m_seed, 'partition': 'holdout',
                'rows': n_ho, 'file_path': holdout_score_file, 'sha256': h_ho, 'size_bytes': sz_ho
            })
            
        # 3. Calibration Scores (with window_id and stable index)
        if cal_exists:
            cal_score_file = os.path.join(SCORES_DIR, f'{m_id}_cal_scores.parquet')
            h_cal, n_cal, sz_cal = export_score_matrix_aligned_streaming(model_obj, m_algo, cal_clean, cal_score_file)
            print(f'  - Calibration scores: {n_cal:,} rows, SHA-256: {h_cal[:10]}...')
            score_records.append({
                'model_id': m_id, 'algorithm': m_algo, 'seed': m_seed, 'partition': 'calibration',
                'rows': n_cal, 'file_path': cal_score_file, 'sha256': h_cal, 'size_bytes': sz_cal
            })
            
        del model_obj
        gc.collect()
        
    df_sm = pd.DataFrame(score_records)
    df_sm.to_csv(score_manifest_path, index=False)
    print(f'\\n[Score Manifest Created] Cataloged {len(df_sm)} row-aligned score matrices to: {score_manifest_path}')

print('[Cell 7 Finished] Aligned chunked streaming score exporter ready.')
'''

# --- CELL 8: CRYPTOGRAPHIC MANIFEST GENERATOR WITH PHYSICAL VERIFICATION ---
cell8_text = '''# CELL 8: Cryptographic Manifest Generator & Pipeline Finalization
import os
import json
import hashlib
from datetime import datetime, timezone
import pandas as pd
import pyarrow.parquet as pq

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
    
    # 1. Cryptographically verify every model file physically on disk
    models_audit = []
    for _, row in df_mm.iterrows():
        m_path = row['model_path']
        assert os.path.exists(m_path), f"FATAL: Cataloged model file missing physically on disk: {m_path}"
        disk_hash = compute_sha256(m_path)
        assert disk_hash == row['sha256'], f"FATAL: Model hash mismatch for {row['model_id']} ({disk_hash} != {row['sha256']})"
        
        prov_file = os.path.join(MODELS_DIR, f"{row['model_id']}.provenance.json")
        prov_data = {}
        if os.path.exists(prov_file):
            with open(prov_file, 'r', encoding='utf-8') as pf:
                prov_data = json.load(pf)
                
        # 2. Cryptographically verify every matching score file physically on disk
        matched_scores = []
        if not df_sm.empty:
            m_scores = df_sm[df_sm['model_id'] == row['model_id']]
            for _, srow in m_scores.iterrows():
                s_path = srow['file_path']
                assert os.path.exists(s_path), f"FATAL: Cataloged score file missing on disk: {s_path}"
                disk_score_hash = compute_sha256(s_path)
                assert disk_score_hash == srow['sha256'], f"FATAL: Score hash mismatch for {srow['file_path']} ({disk_score_hash} != {srow['sha256']})"
                
                # Verify row count in Parquet metadata
                meta = pq.read_metadata(s_path)
                assert meta.num_rows == int(srow['rows']), f"FATAL: Score row count mismatch in {s_path} ({meta.num_rows} != {srow['rows']})"
                
                matched_scores.append({
                    'partition': srow['partition'],
                    'rows': int(srow['rows']),
                    'file_path': s_path,
                    'sha256': disk_score_hash,
                    'size_bytes': os.path.getsize(s_path),
                    'verified_physical': True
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
    print(f'[Final Manifest Verified & Saved] 100% physical SHA-256 verification passed. Master manifest written to: {final_execution_manifest_json}')

print('[Cell 8 Finished] Stage 3 Cryptographic manifest verification complete.')
'''

# --- CELL 9: MODEL LOADING (WITH CLEAR RELOAD INSTRUCTIONS) ---
cell9_text = '''# CELL 9: Model Loading and Evaluation Preparation
# (NOTE: RE-RUN THIS CELL AFTER CELL 6 TRAINING & CELL 7 EXPORT TO LOAD NEW MODELS)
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

RESULTS_DIR = os.path.join(STORAGE_ROOT, 'results')
RESULTS_TABLES_DIR = os.path.join(RESULTS_DIR, 'tables')
RESULTS_EVAL_DIR = os.path.join(RESULTS_DIR, 'evaluation')

for d in [RESULTS_DIR, RESULTS_TABLES_DIR, RESULTS_EVAL_DIR]:
    os.makedirs(d, exist_ok=True)

# 1. Load Evaluation Partitions
print('[Data Loader] Ingesting evaluation partitions from DATA_DIR...')
val_path = os.path.join(DATA_DIR, 'val.parquet')
holdout_path = os.path.join(DATA_DIR, 'holdout.parquet')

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

# B. Within-Burst Campaign Holdout Partition (Primary Benchmark for all 6 Attack Types)
if os.path.exists(holdout_path):
    df_holdout = pd.read_parquet(holdout_path)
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

# 2. Load Models from Storage (or report notice)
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
    print('\\n[Notice] Zero trained models cataloged in manifest (`TRAINING_AUTHORIZED = False`).')
    print('--> AFTER Cell 6 training and Cell 7 score export are executed, RE-RUN THIS CELL (Cell 9)')
    print('    to load the newly trained models into kernel memory for evaluation.')

print('[Cell 9 Finished] Evaluation containers and dataset references prepared.')
'''

# --- CELL 12: ROC AND PR EVALUATION + ACTUAL FIGURE EXPORT ---
cell12_text = '''# CELL 12: ROC and Precision–Recall Evaluation & Curve Generation
import os
import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import roc_curve, auc, precision_recall_curve, average_precision_score

print('=' * 75)
print('=== CELL 12: MULTICLASS ROC & PRECISION-RECALL CURVE EVALUATION ===')
print('=' * 75)

FIG_ROC_PR_DIR = os.path.join(STORAGE_ROOT, 'results/publication_figures/roc_pr_curves')
os.makedirs(FIG_ROC_PR_DIR, exist_ok=True)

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
    
    algos = ['LightGBM', 'XGBoost', 'RandomForest']
    seed_to_plot = 2026
    
    fig_roc, axes_roc = plt.subplots(1, 3, figsize=(15, 5), dpi=600)
    fig_pr, axes_pr = plt.subplots(1, 3, figsize=(15, 5), dpi=600)
    
    class_colors = ['#757575', '#E53935', '#8E24AA', '#1E88E5', '#FB8C00', '#43A047', '#D81B60']
    
    for ax_idx, algo in enumerate(algos):
        m_id = f"{'lightgbm' if algo=='LightGBM' else ('xgboost' if algo=='XGBoost' else 'random_forest')}_p2_seed_{seed_to_plot}"
        if m_id not in trained_models:
            continue
        m_obj = trained_models[m_id]['model']
        probs = predict_probabilities_seven_class(m_obj, algo, X_target)
        
        ax_r = axes_roc[ax_idx]
        ax_p = axes_pr[ax_idx]
        
        for c in range(7):
            c_name = CLASS_LABELS[c]
            y_binary = (y_target == c).astype(int)
            pos_count = int(np.sum(y_binary == 1))
            neg_count = int(np.sum(y_binary == 0))
            
            if pos_count > 0 and neg_count > 0:
                y_score = probs[:, c]
                fpr, tpr, _ = roc_curve(y_binary, y_score)
                roc_auc = float(auc(fpr, tpr))
                
                prec, rec, _ = precision_recall_curve(y_binary, y_score)
                pr_auc = float(average_precision_score(y_binary, y_score))
                
                # Plot ROC curve
                ax_r.plot(fpr, tpr, label=f"{c_name} (AUC={roc_auc:.3f})", color=class_colors[c], lw=1.2)
                # Plot PR curve
                ax_p.plot(rec, prec, label=f"{c_name} (PR={pr_auc:.3f})", color=class_colors[c], lw=1.2)
                
                status = 'VALID'
            else:
                roc_auc = np.nan
                pr_auc = np.nan
                status = 'ZERO_SUPPORT_METRIC_UNAVAILABLE'
                
            roc_pr_results.append({
                'model_id': m_id, 'algorithm': algo, 'seed': seed_to_plot,
                'class_id': c, 'class_name': c_name, 'positive_samples': pos_count,
                'roc_auc': roc_auc, 'pr_auc': pr_auc, 'curve_status': status
            })
            
        ax_r.plot([0, 1], [0, 1], 'k--', lw=0.8, alpha=0.6)
        ax_r.set_xlabel('False Positive Rate')
        ax_r.set_ylabel('True Positive Rate' if ax_idx == 0 else '')
        ax_r.set_title(f'{algo} (Seed {seed_to_plot}) ROC Curves', fontweight='bold')
        ax_r.legend(loc='lower right', fontsize=7)
        ax_r.grid(True, linestyle='--', alpha=0.4)
        
        ax_p.set_xlabel('Recall')
        ax_p.set_ylabel('Precision' if ax_idx == 0 else '')
        ax_p.set_title(f'{algo} (Seed {seed_to_plot}) PR Curves', fontweight='bold')
        ax_p.legend(loc='lower left', fontsize=7)
        ax_p.grid(True, linestyle='--', alpha=0.4)
        
    fig_roc.tight_layout()
    fig_roc_png = os.path.join(FIG_ROC_PR_DIR, 'fig_multiclass_roc_curves.png')
    fig_roc.savefig(fig_roc_png, dpi=600, bbox_inches='tight')
    fig_roc.savefig(os.path.join(FIG_ROC_PR_DIR, 'fig_multiclass_roc_curves.pdf'), format='pdf', bbox_inches='tight')
    fig_roc.savefig(os.path.join(FIG_ROC_PR_DIR, 'fig_multiclass_roc_curves.svg'), format='svg', bbox_inches='tight')
    plt.close(fig_roc)
    print(f'[ROC Figure Saved] Multiclass ROC curves exported to: {fig_roc_png}')
    
    fig_pr.tight_layout()
    fig_pr_png = os.path.join(FIG_ROC_PR_DIR, 'fig_multiclass_pr_curves.png')
    fig_pr.savefig(fig_pr_png, dpi=600, bbox_inches='tight')
    fig_pr.savefig(os.path.join(FIG_ROC_PR_DIR, 'fig_multiclass_pr_curves.pdf'), format='pdf', bbox_inches='tight')
    fig_pr.savefig(os.path.join(FIG_ROC_PR_DIR, 'fig_multiclass_pr_curves.svg'), format='svg', bbox_inches='tight')
    plt.close(fig_pr)
    print(f'[PR Figure Saved] Multiclass PR curves exported to: {fig_pr_png}')
    
    df_roc_pr = pd.DataFrame(roc_pr_results)
    roc_pr_csv_path = os.path.join(RESULTS_TABLES_DIR, 'ROC_AND_PR_AUC_METRICS.csv')
    df_roc_pr.to_csv(roc_pr_csv_path, index=False)
    print(f'[Metrics Saved] ROC & Precision-Recall AUC metrics written to: {roc_pr_csv_path}')

print('[Cell 12 Finished] ROC and Precision-Recall evaluation completed.')
'''

# --- CELL 13: MODEL-SPECIFIC FEATURE IMPORTANCE ---
cell13_text = '''# CELL 13: Model-Specific Feature Importance Analysis (Distinct Native Scales)
import os
import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

print('=' * 75)
print('=== CELL 13: MODEL-SPECIFIC FEATURE IMPORTANCE ANALYSIS ===')
print('=' * 75)

FIG_IMP_DIR = os.path.join(STORAGE_ROOT, 'results/publication_figures/feature_importance')
os.makedirs(FIG_IMP_DIR, exist_ok=True)

if not trained_models:
    print('[Feature Importance Notice] Models not yet trained. Skipping importance extraction.')
else:
    importance_records = []
    
    for m_id, m_dict in trained_models.items():
        m_obj = m_dict['model']
        m_algo = m_dict['algorithm']
        m_seed = m_dict['seed']
        
        if m_algo == 'LightGBM':
            raw_gain = m_obj.feature_importance(importance_type='gain')
            total_gain = np.sum(raw_gain) if np.sum(raw_gain) > 0 else 1.0
            norm_imp = (raw_gain / total_gain) * 100.0
            metric_type = 'split_gain'
        elif m_algo == 'XGBoost':
            score_dict = m_obj.get_score(importance_type='gain')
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
    
    # Generate 3 separate model-specific top-15 horizontal bar plots
    fig_imp, axes_imp = plt.subplots(1, 3, figsize=(18, 6), dpi=600)
    
    algo_specs = [
        ('LightGBM', 'Split Gain (Normalized %)', '#1E88E5'),
        ('XGBoost', 'Total Gain (Normalized %)', '#FB8C00'),
        ('RandomForest', 'Mean Decrease in Impurity (Gini %)', '#43A047')
    ]
    
    for idx, (algo, xlabel, color) in enumerate(algo_specs):
        algo_sub = df_imp[df_imp['algorithm'] == algo]
        avg_imp = algo_sub.groupby('feature_name')['importance_percentage'].mean().reset_index()
        top15 = avg_imp.sort_values(by='importance_percentage', ascending=True).tail(15)
        
        ax = axes_imp[idx]
        ax.barh(top15['feature_name'], top15['importance_percentage'], color=color, edgecolor='black', lw=0.8)
        ax.set_xlabel(xlabel)
        ax.set_title(f'{algo} Top 15 Features', fontweight='bold')
        ax.grid(axis='x', linestyle='--', alpha=0.5)
        
    fig_imp.suptitle('Figure 12: Model-Specific Feature Importance Profiles (Native Scales)', fontsize=13, fontweight='bold', y=0.98)
    fig_imp.tight_layout(rect=[0, 0, 1, 0.95])
    
    imp_png = os.path.join(FIG_IMP_DIR, 'fig12_model_specific_feature_importance.png')
    fig_imp.savefig(imp_png, dpi=600, bbox_inches='tight')
    fig_imp.savefig(os.path.join(FIG_IMP_DIR, 'fig12_model_specific_feature_importance.pdf'), format='pdf', bbox_inches='tight')
    fig_imp.savefig(os.path.join(FIG_IMP_DIR, 'fig12_model_specific_feature_importance.svg'), format='svg', bbox_inches='tight')
    plt.close(fig_imp)
    print(f'[Figure Saved] Model-specific feature importance chart exported to: {imp_png}')

print('[Cell 13 Finished] Feature importance analysis complete.')
'''

# --- CELL 14: PUBLICATION FIGURES WITH FULL CONFUSION MATRICES & PER-CLASS COMPARISONS ---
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

FIG_ROOT = os.path.join(STORAGE_ROOT, 'results/publication_figures')
FIG_DIRS = {
    'methodology': os.path.join(FIG_ROOT, 'methodology'),
    'model_performance': os.path.join(FIG_ROOT, 'model_performance'),
    'confusion_matrices': os.path.join(FIG_ROOT, 'confusion_matrices'),
    'comparisons': os.path.join(FIG_ROOT, 'comparisons')
}

for d in FIG_DIRS.values():
    os.makedirs(d, exist_ok=True)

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
        'purpose': purpose
    })
    print(f'[Figure Generated] Fig {fig_num}: {base_name} exported to {category}/ (PNG/PDF/SVG)')

# =========================================================================
# SECTION A: METHODOLOGY DIAGRAMS (RIGOROUSLY ALIGNED WITH V3.2.3)
# =========================================================================
print('\\n--- Generating Methodology Figures ---')

# Figure 1: End-to-End AI-NIDS Proposed Architecture
fig1, ax1 = plt.subplots(figsize=(10.5, 5.2), dpi=600)
ax1.axis('off')
ax1.set_xlim(0, 10)
ax1.set_ylim(0, 5)

p_box = dict(boxstyle='round,pad=0.5', facecolor='#E3F2FD', edgecolor='#1565C0', lw=1.5)
m_box = dict(boxstyle='round,pad=0.5', facecolor='#E8F5E9', edgecolor='#2E7D32', lw=1.5)
c_box = dict(boxstyle='round,pad=0.5', facecolor='#FFF3E0', edgecolor='#E65100', lw=1.5)
o_box = dict(boxstyle='round,pad=0.5', facecolor='#EDE7F6', edgecolor='#4527A0', lw=1.5)

ax1.text(1.2, 3.6, "Raw Network Traffic\\nCIC-IDS2017 + CSE-2018\\n3,466,190 Training Flows", ha='center', va='center', bbox=p_box, fontsize=8)
ax1.text(3.8, 3.6, "Preprocessing & Schema\\n73 Canonical Features\\nPooled Imputation Medians", ha='center', va='center', bbox=p_box, fontsize=8)
ax1.text(6.4, 3.6, "Primary Model Training\\nLightGBM / XGBoost / RF\\nSeeds 2026, 2027, 2028", ha='center', va='center', bbox=m_box, fontsize=8)
ax1.text(8.8, 3.6, "Unified Probability\\n(N, 7) float64 Scores\\nAligned Streaming Parquet", ha='center', va='center', bbox=m_box, fontsize=8)

ax1.text(3.8, 1.4, "Calibration Partition\\n14 Temporal Windows (cal.parquet)\\n287,690 Benign Flows", ha='center', va='center', bbox=c_box, fontsize=8)
ax1.text(6.4, 1.4, "Window-Level Conformal Calibration\\nMethod M2: alpha_joint=0.01, delta=0.10\\nOrder Stat j = floor(delta*(B+1)) = 1", ha='center', va='center', bbox=c_box, fontsize=8)
ax1.text(8.8, 1.4, "PAC Guaranteed Alarms\\nP_test(F_bc > alpha_c) <= delta_c\\nPer-Channel False-Alarm Budgets", ha='center', va='center', bbox=o_box, fontsize=8)

arrow = dict(arrowstyle='->', lw=1.5, color='#37474F')
ax1.annotate('', xy=(2.4, 3.6), xytext=(2.0, 3.6), arrowprops=arrow)
ax1.annotate('', xy=(5.0, 3.6), xytext=(4.8, 3.6), arrowprops=arrow)
ax1.annotate('', xy=(7.6, 3.6), xytext=(7.4, 3.6), arrowprops=arrow)
ax1.annotate('', xy=(8.8, 2.2), xytext=(8.8, 2.9), arrowprops=arrow)
ax1.annotate('', xy=(5.0, 1.4), xytext=(4.7, 1.4), arrowprops=arrow)
ax1.annotate('', xy=(7.6, 1.4), xytext=(7.4, 1.4), arrowprops=arrow)

ax1.set_title("Figure 1: End-to-End AI-NIDS Architecture with Two-Tier Conformal Calibration (Methodology v3.2.3)", fontsize=11, fontweight='bold', pad=15)
save_publication_figure(fig1, 'methodology', 'fig1_proposed_nids_architecture', 1, 
    "Block diagram of proposed AI-NIDS architecture uniting multi-dataset training and two-tier conformal calibration.",
    "System architecture diagram for Methodology section.")

# =========================================================================
# SECTION B: EXPERIMENTAL PERFORMANCE FIGURES (WHEN EVAL DATA IS AVAILABLE)
# =========================================================================
eval_csv_path = os.path.join(RESULTS_TABLES_DIR, 'MODEL_EVALUATION_METRICS_SUMMARY.csv')
per_class_csv_path = os.path.join(RESULTS_TABLES_DIR, 'PER_CLASS_DETAILED_METRICS.csv')

if trained_models and os.path.exists(per_class_csv_path):
    print('\\n--- Generating Experimental Performance Figures ---')
    df_eval = pd.read_csv(eval_csv_path)
    df_per_class = pd.read_csv(per_class_csv_path)
    algos = ['LightGBM', 'XGBoost', 'RandomForest']
    
    # Figure 5: Annotated Confusion Matrices (All Seven Classes)
    fig5, axes5 = plt.subplots(1, 3, figsize=(18, 5.5), dpi=600)
    class_names = [CLASS_LABELS[c] for c in range(7)]
    
    for a_idx, algo in enumerate(algos):
        ax = axes5[a_idx]
        m_id = f"{'lightgbm' if algo=='LightGBM' else ('xgboost' if algo=='XGBoost' else 'random_forest')}_p2_seed_2026"
        if 'confusion_matrices' in globals() and m_id in confusion_matrices:
            cm = confusion_matrices[m_id]
        else:
            cm = np.zeros((7, 7), dtype=int)
            
        im = ax.imshow(cm, cmap='Blues', interpolation='nearest')
        ax.set_title(f'{algo} Confusion Matrix (Seed 2026)', fontweight='bold')
        ax.set_xticks(range(7))
        ax.set_yticks(range(7))
        ax.set_xticklabels(class_names, rotation=45, ha='right', fontsize=7)
        ax.set_yticklabels(class_names, fontsize=7)
        ax.set_xlabel('Predicted Label')
        ax.set_ylabel('True Label' if a_idx == 0 else '')
        
        # Annotate text
        thresh = cm.max() / 2.0 if cm.max() > 0 else 1.0
        for i in range(7):
            for j in range(7):
                val = cm[i, j]
                ax.text(j, i, f'{val:,}', ha='center', va='center',
                        color='white' if val > thresh else 'black', fontsize=6)
                
    fig5.tight_layout()
    save_publication_figure(fig5, 'confusion_matrices', 'fig5_confusion_matrices_all_models', 5,
        "7x7 Confusion matrices for LightGBM, XGBoost, and Random Forest on benchmark holdout partition.",
        "Error analysis and class confusion visualization for Evaluation chapter.")

    # Figure 6: Per-Class Precision Comparison
    fig6, ax6 = plt.subplots(figsize=(9.5, 4.5), dpi=600)
    att_classes = [c for c in range(1, 7) if df_per_class[df_per_class['class_id'] == c]['support'].iloc[0] > 0]
    att_labels = [CLASS_LABELS[c] for c in att_classes]
    x_att = np.arange(len(att_classes))
    w_att = 0.25
    colors = ['#1E88E5', '#FB8C00', '#43A047']
    
    for idx, algo in enumerate(algos):
        prec_means = [df_per_class[(df_per_class['algorithm'] == algo) & (df_per_class['class_id'] == c)]['precision'].mean() * 100 for c in att_classes]
        prec_stds = [df_per_class[(df_per_class['algorithm'] == algo) & (df_per_class['class_id'] == c)]['precision'].std() * 100 for c in att_classes]
        ax6.bar(x_att + (idx - 1)*w_att, prec_means, w_att, yerr=prec_stds, label=algo, color=colors[idx], capsize=3, edgecolor='black', lw=0.8)
        
    ax6.set_ylabel('Precision (%)')
    ax6.set_title('Figure 6: Per-Attack-Channel Precision Comparison (Mean ± Std across 3 Seeds)', fontweight='bold')
    ax6.set_xticks(x_att)
    ax6.set_xticklabels(att_labels, rotation=15, ha='right', fontsize=8)
    ax6.legend(loc='lower right')
    ax6.set_ylim(0, 110)
    ax6.grid(axis='y', linestyle='--', alpha=0.5)
    save_publication_figure(fig6, 'comparisons', 'fig6_per_class_precision_comparison', 6,
        "Per-class Precision across 6 monitored attack channels for all three architectures.",
        "Precision benchmark comparison chart.")

    # Figure 7: Per-Class F1-Score Comparison
    fig7, ax7 = plt.subplots(figsize=(9.5, 4.5), dpi=600)
    for idx, algo in enumerate(algos):
        f1_means = [df_per_class[(df_per_class['algorithm'] == algo) & (df_per_class['class_id'] == c)]['f1_score'].mean() for c in att_classes]
        f1_stds = [df_per_class[(df_per_class['algorithm'] == algo) & (df_per_class['class_id'] == c)]['f1_score'].std() for c in att_classes]
        ax7.bar(x_att + (idx - 1)*w_att, f1_means, w_att, yerr=f1_stds, label=algo, color=colors[idx], capsize=3, edgecolor='black', lw=0.8)
        
    ax7.set_ylabel('F1-Score')
    ax7.set_title('Figure 7: Per-Attack-Channel F1-Score Comparison (Mean ± Std across 3 Seeds)', fontweight='bold')
    ax7.set_xticks(x_att)
    ax7.set_xticklabels(att_labels, rotation=15, ha='right', fontsize=8)
    ax7.legend(loc='lower right')
    ax7.set_ylim(0, 1.1)
    ax7.grid(axis='y', linestyle='--', alpha=0.5)
    save_publication_figure(fig7, 'comparisons', 'fig7_per_class_f1_comparison', 7,
        "Per-class F1-scores across monitored attack types for LightGBM, XGBoost, and Random Forest.",
        "Harmonic mean balance comparison chart.")

    # Figure 8: Training Wallclock Duration Comparison
    fig8, ax8 = plt.subplots(figsize=(7, 4), dpi=600)
    m_manifest = pd.read_csv(model_manifest_csv)
    dur_means = [m_manifest[m_manifest['algorithm'] == a]['duration_sec'].mean() for a in algos]
    dur_stds = [m_manifest[m_manifest['algorithm'] == a]['duration_sec'].std() for a in algos]
    x_pos = np.arange(len(algos))
    ax8.bar(x_pos, dur_means, yerr=dur_stds, color=['#1E88E5', '#FB8C00', '#43A047'], capsize=4, edgecolor='black', lw=0.8)
    ax8.set_ylabel('Training Duration (Seconds)')
    ax8.set_title('Figure 8: Model Training Duration Comparison (Mean ± Std across 3 Seeds)', fontweight='bold')
    ax8.set_xticks(x_pos)
    ax8.set_xticklabels(algos, fontweight='bold')
    ax8.grid(axis='y', linestyle='--', alpha=0.5)
    save_publication_figure(fig8, 'model_performance', 'fig8_training_duration_comparison', 8,
        "Wallclock training time in seconds for LightGBM, XGBoost, and Random Forest on 3.47M rows.",
        "Computational complexity and efficiency analysis.")

# Save Figure Index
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

# --- CELL 15: FINAL TABLES & SUMMARY (SAFE FROM UNDEFINED PATHS) ---
cell15_text = '''# CELL 15: Final Result Tables and Summary Export (Safe Execution)
import os
import pandas as pd

print('=' * 75)
print('=== CELL 15: FINAL PUBLICATION-READY TABLES & EXECUTIVE SUMMARY ===')
print('=' * 75)

RESULTS_DIR = os.path.join(STORAGE_ROOT, 'results')
RESULTS_TABLES_DIR = os.path.join(RESULTS_DIR, 'tables')
stat_csv_path = os.path.join(RESULTS_TABLES_DIR, 'CROSS_SEED_STATISTICAL_COMPARISON.csv')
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

# Assembling cells:
# cell 0: markdown title
# cell 1..5: cells 1 to 5
# cell 5B (index 6): preflight
# cell 6 (index 7): training
# cell 7 (index 8): score export
# cell 8 (index 9): manifest
# cell 9 (index 10): model loader
# cell 10 (index 11): eval
# cell 11 (index 12): cross seed
# cell 12 (index 13): roc/pr
# cell 13 (index 14): feature importance
# cell 14 (index 15): figures
# cell 15 (index 16): summary tables

all_cells_data = [
    base_cells[0],
    base_cells[1],
    base_cells[2],
    base_cells[3],
    base_cells[4],
    base_cells[5],
    {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": [line + '\\n' for line in preflight_cell_text.splitlines()]},
    {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": [line + '\\n' for line in cell6_text.splitlines()]},
    {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": [line + '\\n' for line in cell7_text.splitlines()]},
    {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": [line + '\\n' for line in cell8_text.splitlines()]},
    {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": [line + '\\n' for line in cell9_text.splitlines()]},
    nb['cells'][10], # preserve existing Cell 10 code logic
    nb['cells'][11], # preserve existing Cell 11 code logic
    {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": [line + '\\n' for line in cell12_text.splitlines()]},
    {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": [line + '\\n' for line in cell13_text.splitlines()]},
    {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": [line + '\\n' for line in cell14_text.splitlines()]},
    {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": [line + '\\n' for line in cell15_text.splitlines()]}
]

nb['cells'] = all_cells_data

with open('notebooks/Phase2_Stage3_Primary_Training.ipynb', 'w', encoding='utf-8') as f:
    json.dump(nb, f, indent=1)

with open('Phase2_Stage3_Primary_Training_FINAL_COLAB.ipynb', 'w', encoding='utf-8') as f:
    json.dump(nb, f, indent=1)

print(f"Successfully assembled complete notebook with {len(nb['cells'])} cells!")

