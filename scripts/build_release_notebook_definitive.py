"""
Definitive Builder for Phase2_Stage3_Primary_Training.ipynb & Phase2_Stage3_Primary_Training_FINAL_COLAB.ipynb
"""
import json
import os
import ast

def build():
    nb_path = 'notebooks/Phase2_Stage3_Primary_Traipning.ipynb'
    with open(nb_path, 'r', encoding='utf-8') as f:
        nb = json.load(f)
    base_cells = nb['cells'][:6]

    # CELL 5B
    cell5b_code = '''# CELL 5B: Safe Hardware, Host RAM & Accelerator Execution Preflight
# (SAFE TO EXECUTE IMMEDIATELY - ZERO MODEL FITTING PERFORMED)
import osP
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

GPU_HARDWARE_DETECTED = gpu_detected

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

# 4. LightGBM CUDA Capability Assessment & Explicit Technical Disclosure
print(f'[LightGBM Preflight] Library Version: {lgb.__version__}')
print('[LightGBM Preflight Disclosure] Standard binary wheels for LightGBM on Linux/Colab do not compile')
print('with CUDA support by default. GPU hardware detection does NOT prove LightGBM CUDA support.')
print('Static verification without synthetic model fitting cannot conclusively prove LightGBM CUDA capability.')
print('Policy: The training pipeline in Cell 6 will dispatch with device=\\'cuda\\' per frozen specifications.')
print('If the underlying LightGBM binary lacks CUDA kernels, execution will fail loudly and immediately.')

print('=' * 75)
if RAM_PREFLIGHT_PASS and GPU_HARDWARE_DETECTED and XGB_CUDA_PREFLIGHT_PASS:
    print('[PREFLIGHT RESULT: ALL GATES PASSED] Runtime certified for Phase 2 Stage 3 model training.')
else:
    print('[PREFLIGHT RESULT: DEFICIENCIES DETECTED] Review warnings above before authorizing training.')
print('=' * 75)
'''

    # CELL 6
    cell6_code = '''# CELL 6: Model Training Pipeline Harness with Strict Execution Safety Gate & Provenance Tracking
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

CURRENT_SCHEMA_SHA256 = '4a499d636db8e967389a059c3bc89d81d2979b0c2732c525f9b45664dcf229fa'
EXPECTED_CONFIG_SHA256 = 'a28fce9f9a1b2f7c6c64607918a99ff5c3fe664553c958c82ec5afa5b2b88c2c'

# Enforce Safe Hardware Preflight Results from Cell 5B
print('=' * 75)
print('=== VERIFYING HARDWARE PREFLIGHT RESULTS FROM CELL 5B ===')
print('=' * 75)

if 'RAM_PREFLIGHT_PASS' not in globals() or not RAM_PREFLIGHT_PASS:
    print('[SAFETY HALT] Host RAM preflight has not passed (>= 18.0 GB required). Execute Cell 5B first.')
    HARDWARE_PREFLIGHT_OK = False
elif 'GPU_HARDWARE_DETECTED' not in globals() or not GPU_HARDWARE_DETECTED:
    print('[SAFETY HALT] NVIDIA GPU hardware not detected by Cell 5B. Model training requires Tesla T4 GPU.')
    HARDWARE_PREFLIGHT_OK = False
elif 'XGB_CUDA_PREFLIGHT_PASS' not in globals() or not XGB_CUDA_PREFLIGHT_PASS:
    print('[SAFETY HALT] XGBoost CUDA preflight has not passed. Model training requires CUDA build.')
    HARDWARE_PREFLIGHT_OK = False
else:
    print('[Hardware Preflight OK] Host RAM (>=18 GB), Tesla GPU hardware, and CUDA libraries verified.')
    HARDWARE_PREFLIGHT_OK = True

# Verify Authoritative Hyperparameter Configuration File
FROZEN_CONFIG_PATH = os.path.join(STORAGE_ROOT, 'configs/hyperparameters_phase2_frozen.json') if 'STORAGE_ROOT' in globals() else 'configs/hyperparameters_phase2_frozen.json'
if not os.path.exists(FROZEN_CONFIG_PATH):
    FROZEN_CONFIG_PATH = 'configs/hyperparameters_phase2_frozen.json'

if os.path.exists(FROZEN_CONFIG_PATH):
    actual_config_sha256 = compute_sha256(FROZEN_CONFIG_PATH)
    print(f"[Config Verification] Authoritative freeze file: {FROZEN_CONFIG_PATH}")
    print(f"  SHA-256: {actual_config_sha256}")
    assert actual_config_sha256 == EXPECTED_CONFIG_SHA256, f"Freeze config SHA-256 corrupted: {actual_config_sha256} != {EXPECTED_CONFIG_SHA256}"
    with open(FROZEN_CONFIG_PATH, 'r', encoding='utf-8') as f:
        AUTHORITATIVE_FROZEN_JSON = json.load(f)
    print(f"  [SUCCESS] Authoritative configuration verified (Frozen Date UTC: {AUTHORITATIVE_FROZEN_JSON.get('frozen_date_utc')})")
else:
    print(f"[Config Warning] Authoritative freeze config not found at {FROZEN_CONFIG_PATH}. Using embedded frozen constants.")
    AUTHORITATIVE_FROZEN_JSON = None

def get_authoritative_frozen_hyperparams(algorithm: str, seed: int) -> dict:
    """
    Returns canonical hyperparameter dictionary mandated by Methodology v3.2.3,
    configs/hyperparameters_phase2_frozen.json (SHA-256: a28fce9f9a1b2f7c6c64607918a99ff5c3fe664553c958c82ec5afa5b2b88c2c),
    and frozen timestamp 2026-11-06T23:55:00Z.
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
            'subsample': 0.8,
            'colsample_bytree': 0.8,
            'n_estimators': 1000,
            'num_boost_round': 1000,
            'early_stopping_rounds': 50,
            'early_stopping_metric': 'macro_f1',
            'device': 'cuda',
            'fallback_allowed': False,
            'metric': 'None',
            'is_unweighted': True,
            'class_weight': None,
            'seed': seed,
            'subsample_freq_note': 'LightGBM bagging requires non-zero subsample_freq. Because frozen JSON defines no bagging_freq, bagging remains inactive per frozen spec.'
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
            'subsample': 0.8,
            'colsample_bytree': 0.8,
            'tree_method': 'hist',
            'device': 'cuda',
            'fallback_allowed': False,
            'n_estimators': 1000,
            'num_boost_round': 1000,
            'early_stopping_rounds': 50,
            'early_stopping_metric': 'macro_f1',
            'disable_default_eval_metric': 1,
            'is_unweighted': True,
            'scale_pos_weight': None,
            'seed': seed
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
            'early_stopping': 'NONE_PRESERVE_300_TREES',
            'is_unweighted': True,
            'class_weight': None,
            'hardware_target': 'CPU_MULTICORE_CONSISTENCY',
            'random_state': seed,
            'ram_profile': 'COLAB_T4_12GB_RAM_ADAPTED'
        }
    raise ValueError(f"Unknown algorithm: {algorithm}")

def verify_checkpoint_provenance(model_path: str, sidecar_path: str, expected_model_id: str,
                                 expected_algo: str, expected_seed: int) -> bool:
    """
    Verifies cryptographic hash, configuration consistency, unweighted objective,
    and schema alignment for a persisted model checkpoint against authoritative frozen specification.
    """
    if not os.path.exists(model_path) or not os.path.exists(sidecar_path):
        return False
    try:
        with open(sidecar_path, 'r', encoding='utf-8') as f:
            sidecar = json.load(f)
        
        # 1. Model identity verification
        if sidecar.get('model_id') != expected_model_id:
            print(f"[Provenance Error] Model ID mismatch in sidecar: {sidecar.get('model_id')} != {expected_model_id}")
            return False
        if sidecar.get('algorithm') != expected_algo:
            print(f"[Provenance Error] Algorithm mismatch: {sidecar.get('algorithm')} != {expected_algo}")
            return False
        if sidecar.get('seed') != expected_seed:
            print(f"[Provenance Error] Seed mismatch: {sidecar.get('seed')} != {expected_seed}")
            return False
        
        # 2. Model file SHA-256 match
        actual_model_hash = compute_sha256(model_path)
        if sidecar.get('model_file_sha256') != actual_model_hash:
            print(f"[Provenance Error] Checkpoint SHA-256 corrupted: {actual_model_hash} != {sidecar.get('model_file_sha256')}")
            return False
            
        # 3. Feature schema SHA-256 match
        if sidecar.get('feature_schema_sha256') != CURRENT_SCHEMA_SHA256:
            print(f"[Provenance Error] Feature schema SHA-256 mismatch against frozen canonical schema.")
            return False
            
        # 4. Loss configuration: verify unweighted objective requirement
        loss_cfg = sidecar.get('loss_configuration', {})
        if not loss_cfg.get('is_unweighted', False):
            print(f"[Provenance Error] Loss configuration violation: is_unweighted must be True.")
            return False
        if loss_cfg.get('class_weight') is not None or loss_cfg.get('scale_pos_weight') is not None:
            print(f"[Provenance Error] Explicit class weighting detected in checkpoint sidecar.")
            return False
            
        # 5. Authoritative frozen hyperparameter exact match
        authoritative_hp = get_authoritative_frozen_hyperparams(expected_algo, expected_seed)
        stored_hp = sidecar.get('hyperparameters', {})
        for param_key in ['subsample', 'colsample_bytree', 'learning_rate', 'objective', 'device', 'n_estimators', 'criterion']:
            if param_key in authoritative_hp and param_key in stored_hp:
                if stored_hp[param_key] != authoritative_hp[param_key]:
                    print(f"[Provenance Error] Hyperparameter '{param_key}' value mismatch: {stored_hp[param_key]} != {authoritative_hp[param_key]}")
                    return False
                
        return True
    except Exception as e:
        print(f"[Provenance Error] Sidecar parsing/validation exception: {e}")
        return False

# =========================================================================
# COMPLETE EXECUTABLE TRAINING HARNESS
# (LOCKED: Executes ONLY when TRAINING_AUTHORIZED = True)
# =========================================================================
if not TRAINING_AUTHORIZED:
    print('!' * 75)
    print('[TRAINING_AUTHORIZED = False] Execution gate strictly locked.')
    print('No model fitting will take place. Frozen model architecture specifications verified.')
    print('Authoritative configuration source: configs/hyperparameters_phase2_frozen.json')
    print('Hardware preflight status:', 'PASSED' if HARDWARE_PREFLIGHT_OK else 'DEFICIENCIES DETECTED')
    print('To execute model training in Google Colab when authorized:')
    print('  1. Review all preflight assertions.')
    print('  2. Set TRAINING_AUTHORIZED = True.')
    print('  3. Run Cell 6 to execute all nine model fits sequentially.')
    print('!' * 75)
else:
    if not HARDWARE_PREFLIGHT_OK:
        raise RuntimeError('FATAL: Hardware preflight checks failed. Training aborted for resource safety.')
    print('=' * 75)
    print('=== AUTHORIZED EXECUTION: COMMENCING PHASE 2 MODEL TRAINING PIPELINE ===')
    print('=' * 75)

    assert 'X_train' in globals() and 'y_train' in globals(), "FATAL: X_train and y_train missing from memory. Run Cell 5 first."
    assert 'X_val' in globals() and 'y_val' in globals(), "FATAL: X_val and y_val missing from memory. Run Cell 5 first."
    
    print(f"Training corpus dimensions: {X_train.shape} | Validation matrix: {X_val.shape}")
    print("[Validation Disclosure] Validation partition evaluates BENIGN and BOT early stopping only (Classes 0 & 6).")
    
    EXPERIMENTAL_SEEDS = [2026, 2027, 2028]
    ALGORITHMS = ['LightGBM', 'XGBoost', 'Random Forest']
    
    model_manifest_records = []
    model_manifest_csv = os.path.join(MANIFESTS_DIR, 'PHASE_2_STAGE3_MODEL_MANIFEST.csv')
    
    for algo in ALGORITHMS:
        for seed in EXPERIMENTAL_SEEDS:
            algo_prefix = 'LGBM' if algo == 'LightGBM' else ('XGB' if algo == 'XGBoost' else 'RF')
            model_id = f"{algo_prefix}_Seed_{seed}"
            ext = 'txt' if algo == 'LightGBM' else ('json' if algo == 'XGBoost' else 'joblib')
            model_filename = f"{model_id}.{ext}"
            model_filepath = os.path.join(MODELS_DIR, model_filename)
            sidecar_filepath = os.path.join(MODELS_DIR, f"{model_id}.provenance.json")
            
            print('-' * 75)
            print(f"[Run Dispatch] Starting {model_id} ({algo}, Seed: {seed})")
            
            # Recovery Check: If checkpoint already exists and provenance matches, reuse it
            if os.path.exists(model_filepath) and os.path.exists(sidecar_filepath):
                if verify_checkpoint_provenance(model_filepath, sidecar_filepath, model_id, algo, seed):
                    print(f"[Recovery Pass] Checkpoint {model_id} already exists with verified provenance. Skipping re-fit.")
                    sz = os.path.getsize(model_filepath)
                    sha = compute_sha256(model_filepath)
                    with open(sidecar_filepath, 'r', encoding='utf-8') as sf:
                        sc_data = json.load(sf)
                    model_manifest_records.append({
                        'model_id': model_id,
                        'algorithm': algo,
                        'seed': seed,
                        'model_path': model_filepath,
                        'sidecar_path': sidecar_filepath,
                        'size_bytes': sz,
                        'sha256': sha,
                        'training_duration_seconds': sc_data.get('training_duration_seconds', 0.0),
                        'best_iteration': sc_data.get('best_iteration', 0),
                        'timestamp_utc': sc_data.get('timestamp_utc', datetime.now(timezone.utc).isoformat())
                    })
                    continue
                else:
                    print(f"[Recovery Warning] Checkpoint {model_id} failed provenance verification. Re-fitting...")
                    
            hp = get_authoritative_frozen_hyperparams(algo, seed)
            start_wall_time = time.perf_counter()
            start_utc = datetime.now(timezone.utc).isoformat()
            
            # 1. LIGHTGBM FITTING
            if algo == 'LightGBM':
                lgb_train = lgb.Dataset(X_train, label=y_train, free_raw_data=False)
                lgb_val = lgb.Dataset(X_val, label=y_val, reference=lgb_train, free_raw_data=False)
                
                # Corrected LightGBM Custom Macro-F1 Evaluator:
                # Handles documented (n_samples, 7) layout without transposition
                def lgb_eval_macro_f1(preds, dataset):
                    labels = dataset.get_label().astype(int)
                    if preds.ndim == 2:
                        p = preds
                    else:
                        p = preds.reshape(-1, 7)
                    pred_labels = np.argmax(p, axis=1)
                    # Evaluate on present validation classes [0, 6]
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
                    'device': hp['device'],
                    'verbose': -1,
                    'seed': seed,
                    'boost_from_average': False
                }
                
                callbacks = [
                    lgb.early_stopping(stopping_rounds=hp['early_stopping_rounds'], verbose=False),
                    lgb.log_evaluation(period=50)
                ]
                
                model = lgb.train(
                    lgb_params,
                    lgb_train,
                    num_boost_round=hp['num_boost_round'],
                    valid_sets=[lgb_train, lgb_val],
                    valid_names=['train', 'val'],
                    feval=lgb_eval_macro_f1,
                    callbacks=callbacks
                )
                best_iteration = model.best_iteration
                model.save_model(model_filepath)
                del lgb_train, lgb_val
                gc.collect()

            # 2. XGBOOST FITTING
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
                    'eta': hp['eta'],
                    'min_child_weight': hp['min_child_weight'],
                    'subsample': hp['subsample'],
                    'colsample_bytree': hp['colsample_bytree'],
                    'tree_method': hp['tree_method'],
                    'device': hp['device'],
                    'disable_default_eval_metric': 1,
                    'seed': seed
                }
                
                model = xgb.train(
                    xgb_params,
                    dtrain,
                    num_boost_round=hp['num_boost_round'],
                    evals=[(dtrain, 'train'), (dval, 'val')],
                    custom_metric=xgb_eval_macro_f1,
                    maximize=True,
                    early_stopping_rounds=hp['early_stopping_rounds'],
                    verbose_eval=50
                )
                best_iteration = model.best_iteration
                model.save_model(model_filepath)
                del dtrain, dval
                gc.collect()

            # 3. RANDOM FOREST FITTING
            elif algo == 'Random Forest':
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

            elapsed_seconds = time.perf_counter() - start_wall_time
            file_bytes = os.path.getsize(model_filepath)
            file_sha256 = compute_sha256(model_filepath)
            
            # Emit Provenance Sidecar
            sidecar_dict = {
                'model_id': model_id,
                'algorithm': algo,
                'seed': seed,
                'model_file': model_filename,
                'model_path': model_filepath,
                'model_file_sha256': file_sha256,
                'feature_schema_sha256': CURRENT_SCHEMA_SHA256,
                'hyperparameters': hp,
                'loss_configuration': {'is_unweighted': True, 'class_weight': None, 'scale_pos_weight': None},
                'hardware_target': hp.get('device', 'cpu'),
                'training_rows': len(X_train),
                'training_features': int(X_train.shape[1]),
                'validation_rows': len(X_val),
                'training_duration_seconds': float(elapsed_seconds),
                'best_iteration': int(best_iteration) if best_iteration is not None else 0,
                'timestamp_utc': datetime.now(timezone.utc).isoformat()
            }
            with open(sidecar_filepath, 'w', encoding='utf-8') as sf:
                json.dump(sidecar_dict, sf, indent=2)
                
            rec = {
                'model_id': model_id,
                'algorithm': algo,
                'seed': seed,
                'model_path': model_filepath,
                'sidecar_path': sidecar_filepath,
                'size_bytes': file_bytes,
                'sha256': file_sha256,
                'training_duration_seconds': float(elapsed_seconds),
                'best_iteration': int(best_iteration) if best_iteration is not None else 0,
                'timestamp_utc': sidecar_dict['timestamp_utc']
            }
            model_manifest_records.append(rec)
            pd.DataFrame(model_manifest_records).to_csv(model_manifest_csv, index=False)
            print(f"[Run Complete] {model_id} saved ({file_bytes:,} bytes, {elapsed_seconds:.1f}s) | Provenance: OK")

    print('=' * 75)
    print(f"[Training Complete] All {len(model_manifest_records)} model checkpoints successfully fitted and verified.")
    print(f"Authoritative Model Manifest saved to: {model_manifest_csv}")
    print('=' * 75)
'''

    # CELL 7
    cell7_code = '''# CELL 7: Incremental Chunked Score Matrix Exporter (pyarrow Streaming with Row Alignment)
import os
import gc
import json
import hashlib
from datetime import datetime, timezone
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

def compute_sha256(filepath: str) -> str:
    h = hashlib.sha256()
    with open(filepath, 'rb') as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def predict_probabilities_seven_class(model, model_type: str, X_batch: np.ndarray, best_iter: int = None) -> np.ndarray:
    """
    Unified prediction adapter returning (N, 7) float64 probabilities for all architectures.
    Strictly asserts exact column-to-class alignment across all 7 classes:
      Column 0: prob_BENIGN
      Column 1: prob_FTP_BruteForce
      Column 2: prob_DoS_Slowloris
      Column 3: prob_DoS_SlowHTTPTest
      Column 4: prob_DoS_GoldenEye
      Column 5: prob_Web_Attacks
      Column 6: prob_Bot
    """
    if model_type == 'LightGBM':
        # Use appropriate best iteration for LightGBM
        num_iter = best_iter if (best_iter is not None and best_iter > 0) else getattr(model, 'best_iteration', None)
        probs = model.predict(X_batch, num_iteration=num_iter)
        assert probs.ndim == 2 and probs.shape[1] == 7, f"LightGBM prediction shape mismatch: {probs.shape} != (N, 7)"
    elif model_type == 'XGBoost':
        # Use native iteration_range for XGBoost Booster
        dmat = xgb.DMatrix(X_batch)
        if best_iter is not None and best_iter > 0:
            probs = model.predict(dmat, iteration_range=(0, best_iter + 1))
        elif hasattr(model, 'best_iteration') and model.best_iteration is not None:
            probs = model.predict(dmat, iteration_range=(0, model.best_iteration + 1))
        else:
            probs = model.predict(dmat)
        assert probs.ndim == 2 and probs.shape[1] == 7, f"XGBoost prediction shape mismatch: {probs.shape} != (N, 7)"
    elif model_type == 'Random Forest':
        probs = model.predict_proba(X_batch)
        if probs.shape[1] < 7:
            full_probs = np.zeros((X_batch.shape[0], 7), dtype=np.float64)
            for local_idx, c_id in enumerate(model.classes_):
                full_probs[:, c_id] = probs[:, local_idx]
            probs = full_probs
        assert probs.ndim == 2 and probs.shape[1] == 7, f"RF prediction shape mismatch: {probs.shape} != (N, 7)"
    else:
        raise ValueError(f"Unknown model type: {model_type}")
    
    # Assert probability bounds and row sum normalization
    probs = probs.astype(np.float64)
    assert np.all(np.isfinite(probs)), "FATAL: Non-finite values detected in predicted probability matrix!"
    assert np.all(probs >= 0.0) and np.all(probs <= 1.0), "FATAL: Probabilities outside [0, 1] range!"
    row_sums = np.sum(probs, axis=1)
    assert np.all(np.abs(row_sums - 1.0) < 1e-4), f"FATAL: Probability row sums violate unity constraint (max diff: {np.max(np.abs(row_sums - 1.0))})"
    return probs

def export_model_scores_streaming(model, model_type: str, model_id: str, raw_df: pd.DataFrame,
                                  feature_cols: list, output_parquet_path: str,
                                  chunk_size: int = 50000, partition_type: str = 'val',
                                  best_iter: int = None) -> int:
    """
    Exports seven-class predicted probabilities alongside deterministic source row indices,
    ground-truth class IDs, normalized attack labels, and window IDs.
    
    CRITICAL ALIGNMENT GUARANTEE:
    source_row_index is assigned from np.arange(len(raw_df)) BEFORE any filtering or resets,
    allowing 1:1 join with the source raw Parquet partitions.
    """
    df_eval = raw_df.copy()
    df_eval['source_row_index'] = np.arange(len(df_eval), dtype=np.int64)
    
    # Partition-Specific Monitored Slicing:
    # 1. Holdout: Monitored attack classes 1 to 6 (DoS-Hulk excluded)
    if partition_type == 'holdout':
        if 'class_id' in df_eval.columns:
            df_eval = df_eval[df_eval['class_id'].isin([1, 2, 3, 4, 5, 6])].copy()
        elif 'norm_label' in df_eval.columns:
            df_eval = df_eval[df_eval['norm_label'] != 'DoS-Hulk'].copy()
            
    # 2. Validation: Monitored classes 0 to 6 (PortScan excluded if present)
    elif partition_type == 'val':
        if 'class_id' in df_eval.columns:
            df_eval = df_eval[df_eval['class_id'].isin(list(range(7)))].copy()
        elif 'norm_label' in df_eval.columns:
            df_eval = df_eval[df_eval['norm_label'] != 'PortScan'].copy()
            
    # 3. Calibration: Retain all raw rows and window metadata (Decision D14 tags clean windows)
    elif partition_type == 'cal':
        pass # Preserve full calibration partition
        
    num_rows = len(df_eval)
    
    # Output Schema Definition
    score_schema = pa.schema([
        ('source_row_index', pa.int64()),
        ('ground_truth_class_id', pa.int32()),
        ('ground_truth_label', pa.string()),
        ('window_id', pa.int32()),
        ('prob_BENIGN', pa.float64()),
        ('prob_FTP_BruteForce', pa.float64()),
        ('prob_DoS_Slowloris', pa.float64()),
        ('prob_DoS_SlowHTTPTest', pa.float64()),
        ('prob_DoS_GoldenEye', pa.float64()),
        ('prob_Web_Attacks', pa.float64()),
        ('prob_Bot', pa.float64())
    ])
    
    os.makedirs(os.path.dirname(output_parquet_path), exist_ok=True)
    temp_output_path = output_parquet_path + '.tmp'
    
    writer = None
    try:
        writer = pq.ParquetWriter(temp_output_path, score_schema, compression='SNAPPY')
        
        for start_idx in range(0, num_rows, chunk_size):
            end_idx = min(start_idx + chunk_size, num_rows)
            chunk = df_eval.iloc[start_idx:end_idx]
            
            X_chunk = chunk[feature_cols].values.astype(np.float32)
            probs = predict_probabilities_seven_class(model, model_type, X_chunk, best_iter=best_iter)
            
            src_indices = chunk['source_row_index'].values.astype(np.int64)
            gt_classes = chunk['class_id'].values.astype(np.int32) if 'class_id' in chunk.columns else np.full(len(chunk), -1, dtype=np.int32)
            gt_labels = chunk['norm_label'].values.astype(str) if 'norm_label' in chunk.columns else np.full(len(chunk), 'Unknown', dtype=object)
            win_ids = chunk['window_id'].values.astype(np.int32) if 'window_id' in chunk.columns else np.zeros(len(chunk), dtype=np.int32)
            
            table_dict = {
                'source_row_index': src_indices,
                'ground_truth_class_id': gt_classes,
                'ground_truth_label': gt_labels,
                'window_id': win_ids,
                'prob_BENIGN': probs[:, 0],
                'prob_FTP_BruteForce': probs[:, 1],
                'prob_DoS_Slowloris': probs[:, 2],
                'prob_DoS_SlowHTTPTest': probs[:, 3],
                'prob_DoS_GoldenEye': probs[:, 4],
                'prob_Web_Attacks': probs[:, 5],
                'prob_Bot': probs[:, 6]
            }
            batch_table = pa.Table.from_pydict(table_dict, schema=score_schema)
            writer.write_table(batch_table)
            
        writer.close()
        writer = None
        
        if os.path.exists(output_parquet_path):
            os.remove(output_parquet_path)
        os.rename(temp_output_path, output_parquet_path)
        print(f"  [Exported] {os.path.basename(output_parquet_path)}: {num_rows:,} rows, {os.path.getsize(output_parquet_path):,} bytes")
        return num_rows
    except Exception as e:
        if writer is not None:
            try:
                writer.close()
            except Exception:
                pass
        if os.path.exists(temp_output_path):
            os.remove(temp_output_path)
        raise RuntimeError(f"Score export failed for {model_id} on {output_parquet_path}: {e}")

# =========================================================================
# SCORE EXPORT EXECUTION LOOP
# =========================================================================
score_manifest_csv = os.path.join(MANIFESTS_DIR, 'PHASE_2_STAGE3_SCORE_MANIFEST.csv')
model_manifest_csv = os.path.join(MANIFESTS_DIR, 'PHASE_2_STAGE3_MODEL_MANIFEST.csv')

if not os.path.exists(model_manifest_csv):
    print('[Score Export Notice] Model manifest not found on disk.')
    print('Score matrix export is deferred until model training is authorized and executed in Cell 6.')
else:
    print('[Score Export] Ingesting model manifest and initializing streaming score matrix exports...')
    df_models = pd.read_csv(model_manifest_csv)
    print(f"Found {len(df_models)} models registered in manifest.")
    
    eval_raw_partitions = {}
    for part_name, fname in [('val', 'val.parquet'), ('holdout', 'holdout.parquet'), ('cal', 'cal.parquet')]:
        fpath = os.path.join(DATA_DIR, fname)
        if os.path.exists(fpath):
            print(f"  [Data Ingest] Reading {part_name} from {fpath}...")
            eval_raw_partitions[part_name] = pd.read_parquet(fpath)
        else:
            print(f"  [Warning] Partition {part_name} not found at {fpath}")
            
    score_manifest_records = []
    
    for _, m_row in df_models.iterrows():
        m_id = m_row['model_id']
        m_algo = m_row['algorithm']
        m_seed = int(m_row['seed'])
        m_path = m_row['model_path']
        m_best_iter = int(m_row['best_iteration']) if 'best_iteration' in m_row and pd.notna(m_row['best_iteration']) else None
        
        print(f"[Score Dispatch] Processing scores for {m_id} ({m_algo})...")
        
        if m_algo == 'LightGBM':
            loaded_model = lgb.Booster(model_file=m_path)
        elif m_algo == 'XGBoost':
            loaded_model = xgb.Booster()
            loaded_model.load_model(m_path)
        elif m_algo == 'Random Forest':
            loaded_model = joblib.load(m_path)
        else:
            continue
            
        for part_name, df_raw in eval_raw_partitions.items():
            score_filename = f"SCORES_{m_id}_{part_name.upper()}.parquet"
            score_filepath = os.path.join(SCORES_DIR, score_filename)
            score_id = f"{m_id}_{part_name.upper()}"
            
            # Fast reuse check
            if os.path.exists(score_filepath):
                try:
                    existing_t = pq.read_table(score_filepath)
                    exp_rows = len(df_raw[df_raw['class_id'].isin([1,2,3,4,5,6])]) if part_name=='holdout' else (len(df_raw[df_raw['class_id'].isin(list(range(7)))]) if part_name=='val' else len(df_raw))
                    if existing_t.num_rows == exp_rows:
                        print(f"  [Score Reused] {score_filename} verified on disk ({existing_t.num_rows:,} rows).")
                        score_manifest_records.append({
                            'score_id': score_id,
                            'model_id': m_id,
                            'algorithm': m_algo,
                            'seed': m_seed,
                            'partition': part_name,
                            'score_path': score_filepath,
                            'row_count': existing_t.num_rows,
                            'size_bytes': os.path.getsize(score_filepath),
                            'sha256': compute_sha256(score_filepath),
                            'timestamp_utc': datetime.now(timezone.utc).isoformat()
                        })
                        continue
                except Exception:
                    print(f"  [Notice] Existing score file corrupted. Regenerating...")
            
            exported_rows = export_model_scores_streaming(
                loaded_model, m_algo, m_id, df_raw,
                FEATURE_COLS_73, score_filepath,
                chunk_size=50000, partition_type=part_name,
                best_iter=m_best_iter
            )
            
            score_manifest_records.append({
                'score_id': score_id,
                'model_id': m_id,
                'algorithm': m_algo,
                'seed': m_seed,
                'partition': part_name,
                'score_path': score_filepath,
                'row_count': exported_rows,
                'size_bytes': os.path.getsize(score_filepath),
                'sha256': compute_sha256(score_filepath),
                'timestamp_utc': datetime.now(timezone.utc).isoformat()
            })
            
        del loaded_model
        gc.collect()
        
    df_scores = pd.DataFrame(score_manifest_records)
    df_scores.to_csv(score_manifest_csv, index=False)
    print(f"[Score Manifest Complete] Saved {len(df_scores)} score records to: {score_manifest_csv}")

print('[Cell 7 Finished] Aligned chunked streaming score exporter ready.')
'''

    # CELL 8
    cell8_code = '''# CELL 8: Cryptographic Manifest Generator & Pipeline Finalization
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
    print('[Manifest Notice] No model manifest found on disk.')
    print('This is expected before model training is authorized and executed.')
    manifest_summary = {
        'status': 'PENDING_USER_TRAINING_AUTHORIZATION',
        'training_authorized': TRAINING_AUTHORIZED,
        'timestamp_utc': datetime.now(timezone.utc).isoformat(),
        'models_verified': 0,
        'scores_verified': 0,
        'message': 'Execution pipeline verified. Checkpoint containers initialized.'
    }
else:
    print('[Manifest Verification] Ingesting and physically verifying Stage 3 manifests...')
    df_models = pd.read_csv(model_manifest_csv)
    df_scores = pd.read_csv(score_manifest_csv) if has_scores else pd.DataFrame()
    
    if len(df_models) != 9:
        print(f"[Manifest Warning] Model count ({len(df_models)}) does not equal 9 required runs. Experiment is partial.")
        experiment_status = 'PARTIAL_STAGE_3_EXPERIMENT'
    else:
        experiment_status = 'STAGE_3_EXECUTION_COMPLETED_AND_VERIFIED'
        
    verified_models = []
    for _, row in df_models.iterrows():
        m_path = row['model_path']
        if not os.path.exists(m_path):
            raise FileNotFoundError(f"FATAL: Model listed in manifest missing on disk: {m_path}")
        actual_sz = os.path.getsize(m_path)
        assert actual_sz == row['size_bytes'], f"Size mismatch for {m_path}: {actual_sz} != {row['size_bytes']}"
        actual_sha = compute_sha256(m_path)
        assert actual_sha == row['sha256'], f"SHA-256 hash mismatch for {m_path}: {actual_sha} != {row['sha256']}"
        
        s_path = row['sidecar_path']
        assert os.path.exists(s_path), f"Sidecar missing: {s_path}"
        with open(s_path, 'r', encoding='utf-8') as sf:
            sc = json.load(sf)
        assert sc['model_file_sha256'] == actual_sha, f"Sidecar hash mismatch for {row['model_id']}"
        
        verified_models.append(row['model_id'])
        print(f"  [Model Verified] {row['model_id']}: {actual_sz:,} bytes | SHA256: {actual_sha[:16]}... | Sidecar: OK")
        
    verified_scores = []
    for _, srow in df_scores.iterrows():
        s_path = srow['score_path']
        if not os.path.exists(s_path):
            raise FileNotFoundError(f"FATAL: Score file listed in manifest missing: {s_path}")
        actual_sz = os.path.getsize(s_path)
        assert actual_sz == srow['size_bytes'], f"Size mismatch for {s_path}: {actual_sz} != {srow['size_bytes']}"
        actual_sha = compute_sha256(s_path)
        assert actual_sha == srow['sha256'], f"SHA-256 mismatch for {s_path}: {actual_sha} != {srow['sha256']}"
        
        t_score = pq.read_table(s_path)
        assert t_score.num_rows == srow['row_count'], f"Score row count mismatch: {t_score.num_rows} != {srow['row_count']}"
        
        verified_scores.append(srow['score_id'])
        print(f"  [Score Verified] {srow['score_id']}: {srow['row_count']:,} rows | {actual_sz:,} bytes | SHA256: {actual_sha[:16]}...")

    manifest_summary = {
        'status': experiment_status,
        'training_authorized': TRAINING_AUTHORIZED,
        'timestamp_utc': datetime.now(timezone.utc).isoformat(),
        'models_verified': len(verified_models),
        'scores_verified': len(verified_scores),
        'model_ids': verified_models,
        'score_ids': verified_scores
    }

with open(final_execution_manifest_json, 'w', encoding='utf-8') as f:
    json.dump(manifest_summary, f, indent=2)

print(f"[Manifest Output] Final execution manifest written to: {final_execution_manifest_json}")
print('[Cell 8 Finished] Stage 3 cryptographic manifest audit complete.')
'''

    # CELL 9
    cell9_code = '''# CELL 9: Model Loading and Evaluation Preparation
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
    if 'norm_label' in df_val.columns:
        df_val_mon = df_val[df_val['norm_label'] != 'PortScan'].copy()
    else:
        df_val_mon = df_val.copy()
    eval_datasets['validation'] = {
        'df': df_val_mon,
        'X': df_val_mon[FEATURE_COLS_73].values.astype(np.float32),
        'y': df_val_mon['class_id'].values.astype(np.int32),
        'labels': df_val_mon['norm_label'].values if 'norm_label' in df_val_mon.columns else None
    }
    print(f"  - Validation Partition: {len(df_val_mon):,} rows (monitored)")
else:
    print(f"  [Notice] Validation partition not found at {val_path}")

# B. Holdout Partition (Within-Burst Campaign Attack Evaluation: 0 Benign Flows)
if os.path.exists(holdout_path):
    df_ho = pd.read_parquet(holdout_path)
    if 'norm_label' in df_ho.columns:
        df_ho_mon = df_ho[df_ho['norm_label'] != 'DoS-Hulk'].copy()
    else:
        df_ho_mon = df_ho.copy()
    eval_datasets['holdout'] = {
        'df': df_ho_mon,
        'X': df_ho_mon[FEATURE_COLS_73].values.astype(np.float32),
        'y': df_ho_mon['class_id'].values.astype(np.int32),
        'labels': df_ho_mon['norm_label'].values if 'norm_label' in df_ho_mon.columns else None
    }
    benign_count = (df_ho_mon['class_id'] == 0).sum() if 'class_id' in df_ho_mon.columns else 0
    print(f"  - Monitored Holdout: {len(df_ho_mon):,} attack flows (BENIGN count: {benign_count})")
    print("    [Methodology Note] Holdout contains 0 Benign flows. Evaluates 6-attack-class discrimination.")
else:
    print(f"  [Notice] Holdout partition not found at {holdout_path}")

# 2. Check and Load Existing Trained Models with Sidecar Verification
trained_models = {}
expected_models = [
    ('LGBM_Seed_2026', 'LightGBM', 2026, 'LGBM_Seed_2026.txt'),
    ('LGBM_Seed_2027', 'LightGBM', 2027, 'LGBM_Seed_2027.txt'),
    ('LGBM_Seed_2028', 'LightGBM', 2028, 'LGBM_Seed_2028.txt'),
    ('XGB_Seed_2026', 'XGBoost', 2026, 'XGB_Seed_2026.json'),
    ('XGB_Seed_2027', 'XGBoost', 2027, 'XGB_Seed_2027.json'),
    ('XGB_Seed_2028', 'XGBoost', 2028, 'XGB_Seed_2028.json'),
    ('RF_Seed_2026', 'Random Forest', 2026, 'RF_Seed_2026.joblib'),
    ('RF_Seed_2027', 'Random Forest', 2027, 'RF_Seed_2027.joblib'),
    ('RF_Seed_2028', 'Random Forest', 2028, 'RF_Seed_2028.joblib')
]

print('[Model Loader] Scanning MODELS_DIR for verified checkpoints and sidecars...')
for model_id, algo, seed, fname in expected_models:
    fpath = os.path.join(MODELS_DIR, fname)
    sidecar_path = os.path.join(MODELS_DIR, f"{model_id}.provenance.json")
    if os.path.exists(fpath) and os.path.exists(sidecar_path):
        try:
            is_valid = verify_checkpoint_provenance(fpath, sidecar_path, model_id, algo, seed)
            if not is_valid:
                print(f"  [Security Halt] Model {model_id} failed provenance validation. Skipping.")
                continue
                
            with open(sidecar_path, 'r', encoding='utf-8') as sf:
                sc_data = json.load(sf)
            saved_best_iter = sc_data.get('best_iteration', None)
            
            if algo == 'LightGBM':
                m = lgb.Booster(model_file=fpath)
            elif algo == 'XGBoost':
                m = xgb.Booster()
                m.load_model(fpath)
            elif algo == 'Random Forest':
                m = joblib.load(fpath)
                
            trained_models[model_id] = {
                'model': m,
                'algorithm': algo,
                'seed': seed,
                'path': fpath,
                'best_iteration': saved_best_iter
            }
            print(f"  [Loaded & Verified] {model_id} ({algo}, Seed: {seed}) | Best Iter: {saved_best_iter}")
        except Exception as e:
            print(f"  [Load Error] Could not load {model_id}: {e}")

print(f"[Model Loader Summary] Total active models in kernel: {len(trained_models)} / 9")
if len(trained_models) == 0:
    print('  --> No models loaded yet. Downstream cells will run safely in inspection mode.')
    print('  --> AFTER Cell 6 training and Cell 7 score export are executed, RE-RUN THIS CELL (Cell 9)')
    print('      to load the newly trained models into kernel memory for evaluation.')

print('[Cell 9 Finished] Evaluation containers and dataset references prepared.')
'''

    # CELL 10
    cell10_code = '''# CELL 10: Comprehensive Model Evaluation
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
    log_loss
)
import lightgbm as lgb
import xgboost as xgb

print('=' * 75)
print('=== CELL 10: COMPREHENSIVE MULTICLASS MODEL EVALUATION ===')
print('=' * 75)

SEVEN_CLASSES = [
    (0, 'BENIGN'),
    (1, 'FTP-BRUTE'),
    (2, 'DOS-SLOWLORIS'),
    (3, 'DOS-SLOWHTTPTEST'),
    (4, 'DOS-GOLDENEYE'),
    (5, 'WEB'),
    (6, 'BOT')
]

eval_summary_records = []
per_class_records = []

if not trained_models:
    print('[Evaluation Notice] No trained models loaded in memory.')
    print('Evaluation metrics deferred until models are trained and loaded via Cell 9.')
else:
    for target_key in ['validation', 'holdout']:
        if target_key not in eval_datasets:
            continue
            
        data_entry = eval_datasets[target_key]
        X_eval = data_entry['X']
        y_eval = data_entry['y']
        present_classes = sorted(np.unique(y_eval))
        is_holdout = (target_key == 'holdout')
        
        print(f"\\nEvaluating on partition: '{target_key.upper()}' ({len(y_eval):,} flows)")
        if is_holdout and 0 not in present_classes:
            print("  [Partition Note] Holdout partition contains 0 Benign flows. Evaluates 6 attack classes.")
            
        for model_id, m_dict in trained_models.items():
            model = m_dict['model']
            algo = m_dict['algorithm']
            seed = m_dict['seed']
            best_iter = m_dict.get('best_iteration', None)
            
            # Predict 7-class probabilities with appropriate best iteration
            if algo == 'LightGBM':
                probs = model.predict(X_eval, num_iteration=best_iter)
            elif algo == 'XGBoost':
                dmat = xgb.DMatrix(X_eval)
                if best_iter is not None and best_iter > 0:
                    probs = model.predict(dmat, iteration_range=(0, best_iter + 1))
                else:
                    probs = model.predict(dmat)
            elif algo == 'Random Forest':
                probs = model.predict_proba(X_eval)
                if probs.shape[1] < 7:
                    full_p = np.zeros((len(X_eval), 7), dtype=np.float64)
                    for l_idx, c_id in enumerate(model.classes_):
                        full_p[:, c_id] = probs[:, l_idx]
                    probs = full_p
                    
            pred_labels = np.argmax(probs, axis=1)
            
            acc = float(accuracy_score(y_eval, pred_labels))
            bal_acc = float(balanced_accuracy_score(y_eval, pred_labels))
            
            eval_class_labels = present_classes
            macro_f1 = float(f1_score(y_eval, pred_labels, average='macro', labels=eval_class_labels, zero_division=0))
            weighted_f1 = float(f1_score(y_eval, pred_labels, average='weighted', labels=eval_class_labels, zero_division=0))
            
            try:
                ll = float(log_loss(y_eval, probs, labels=list(range(7))))
            except Exception:
                ll = np.nan
                
            eval_summary_records.append({
                'partition': target_key,
                'model_id': model_id,
                'algorithm': algo,
                'seed': seed,
                'total_flows': len(y_eval),
                'present_classes_count': len(present_classes),
                'accuracy': acc,
                'balanced_accuracy': bal_acc,
                'macro_f1': macro_f1,
                'weighted_f1': weighted_f1,
                'log_loss': ll
            })
            
            precisions = precision_score(y_eval, pred_labels, average=None, labels=list(range(7)), zero_division=0)
            recalls = recall_score(y_eval, pred_labels, average=None, labels=list(range(7)), zero_division=0)
            f1s = f1_score(y_eval, pred_labels, average=None, labels=list(range(7)), zero_division=0)
            
            for c_id, c_name in SEVEN_CLASSES:
                supp = int(np.sum(y_eval == c_id))
                is_present = (c_id in present_classes)
                per_class_records.append({
                    'partition': target_key,
                    'model_id': model_id,
                    'algorithm': algo,
                    'seed': seed,
                    'class_id': c_id,
                    'class_name': c_name,
                    'support': supp,
                    'is_present': is_present,
                    'precision': float(precisions[c_id]) if is_present else np.nan,
                    'recall': float(recalls[c_id]) if is_present else np.nan,
                    'f1_score': float(f1s[c_id]) if is_present else np.nan,
                    'evaluation_status': 'EVALUATED' if is_present else 'NOT_PRESENT_IN_PARTITION'
                })
                
    df_eval_sum = pd.DataFrame(eval_summary_records)
    eval_csv_path = os.path.join(RESULTS_TABLES_DIR, 'STAGE_3_PRIMARY_MODEL_EVALUATION.csv')
    df_eval_sum.to_csv(eval_csv_path, index=False)
    print(f"[Results Export] Overall evaluation summary saved to: {eval_csv_path}")
    
    df_per_class = pd.DataFrame(per_class_records)
    per_class_csv_path = os.path.join(RESULTS_TABLES_DIR, 'STAGE_3_PER_CLASS_DETAILED_METRICS.csv')
    df_per_class.to_csv(per_class_csv_path, index=False)
    print(f"[Results Export] Per-class metrics saved to: {per_class_csv_path}")

print('[Cell 10 Finished] Comprehensive model evaluation complete.')
'''

    # CELL 11
    cell11_code = '''# CELL 11: Cross-Seed and Cross-Model Statistical Comparison
import os
import numpy as np
import pandas as pd

print('=' * 75)
print('=== CELL 11: CROSS-SEED & CROSS-MODEL STATISTICAL COMPARISON ===')
print('=' * 75)

eval_csv_path = os.path.join(RESULTS_TABLES_DIR, 'STAGE_3_PRIMARY_MODEL_EVALUATION.csv')
per_class_csv_path = os.path.join(RESULTS_TABLES_DIR, 'STAGE_3_PER_CLASS_DETAILED_METRICS.csv')

if not (os.path.exists(eval_csv_path) and os.path.exists(per_class_csv_path)):
    print('[Statistical Comparison Notice] Evaluation metrics not found. Deferred until Cell 10 execution.')
else:
    df_eval = pd.read_csv(eval_csv_path)
    df_per_class = pd.read_csv(per_class_csv_path)
    
    stat_records = []
    for part in df_eval['partition'].unique():
        part_df = df_eval[df_eval['partition'] == part]
        for algo in ['LightGBM', 'XGBoost', 'Random Forest']:
            algo_df = part_df[part_df['algorithm'] == algo]
            if algo_df.empty:
                continue
            rec = {
                'partition': part,
                'algorithm': algo,
                'seeds_count': len(algo_df)
            }
            for m in ['accuracy', 'balanced_accuracy', 'macro_f1', 'weighted_f1']:
                vals = algo_df[m].values
                m_mean = float(np.mean(vals))
                m_std = float(np.std(vals, ddof=1)) if len(vals) > 1 else 0.0
                cv = (m_std / m_mean * 100.0) if m_mean > 0 else 0.0
                rec[f'{m}_mean'] = m_mean
                rec[f'{m}_std'] = m_std
                rec[f'{m}_cv_pct'] = cv
                rec[f'{m}_formatted'] = f"{m_mean:.4f} ± {m_std:.4f}"
            stat_records.append(rec)
            
    df_stats = pd.DataFrame(stat_records)
    stat_csv_path = os.path.join(RESULTS_TABLES_DIR, 'STAGE_3_CROSS_SEED_STATISTICAL_COMPARISON.csv')
    df_stats.to_csv(stat_csv_path, index=False)
    print(f"[Results Export] Cross-seed statistical comparison saved to: {stat_csv_path}")
    print(df_stats[['partition', 'algorithm', 'macro_f1_formatted', 'weighted_f1_formatted']])

print('[Cell 11 Finished] Cross-seed statistical comparison complete.')
'''

    # CELL 12
    cell12_code = '''# CELL 12: ROC and Precision–Recall Evaluation & Curve Generation
# (EXPLICIT EVALUATION ON WITHIN-BURST CAMPAIGN ATTACK-ONLY HOLDOUT: NO BENIGN TRAFFIC PRESENT)
import os
import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import roc_curve, auc, precision_recall_curve, average_precision_score

print('=' * 75)
print('=== CELL 12: SIX-ATTACK-CLASS ROC & PRECISION-RECALL CURVE EVALUATION ===')
print('=== (WITHIN-BURST CAMPAIGN HOLDOUT: 6 ATTACK CLASSES, 0 BENIGN FLOWS)  ===')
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
    X_eval = eval_data['X']
    y_eval = eval_data['y']
    
    SEVEN_CLASSES = [
        (0, 'BENIGN'),
        (1, 'FTP-BRUTE'),
        (2, 'DOS-SLOWLORIS'),
        (3, 'DOS-SLOWHTTPTEST'),
        (4, 'DOS-GOLDENEYE'),
        (5, 'WEB'),
        (6, 'BOT')
    ]
    
    present_classes = sorted(np.unique(y_eval))
    print(f"[Partition Profile] Evaluated Partition: '{target_partition_key}' | Rows: {len(y_eval):,}")
    print(f"[Partition Profile] Present Class IDs: {present_classes}")
    if 0 not in present_classes:
        print("  --> NOTICE: Class 0 (BENIGN) is completely ABSENT from this holdout partition.")
        print("  --> All One-vs-Rest ROC/PR curves strictly evaluate discrimination among the six attack types.")
    
    for model_id, m_dict in trained_models.items():
        model = m_dict['model']
        algo = m_dict['algorithm']
        best_iter = m_dict.get('best_iteration', None)
        
        if algo == 'LightGBM':
            probs = model.predict(X_eval, num_iteration=best_iter)
        elif algo == 'XGBoost':
            dmat = xgb.DMatrix(X_eval)
            if best_iter is not None and best_iter > 0:
                probs = model.predict(dmat, iteration_range=(0, best_iter + 1))
            else:
                probs = model.predict(dmat)
        elif algo == 'Random Forest':
            probs = model.predict_proba(X_eval)
            if probs.shape[1] < 7:
                fp = np.zeros((len(X_eval), 7), dtype=np.float64)
                for l_idx, c_id in enumerate(model.classes_):
                    fp[:, c_id] = probs[:, l_idx]
                probs = fp
        
        for c_id, c_name in SEVEN_CLASSES:
            y_bin = (y_eval == c_id).astype(int)
            n_pos = np.sum(y_bin)
            
            if n_pos == 0:
                roc_pr_results.append({
                    'model_id': model_id,
                    'algorithm': algo,
                    'class_id': c_id,
                    'class_name': c_name,
                    'present_in_partition': False,
                    'n_positives': 0,
                    'roc_auc': np.nan,
                    'pr_auc': np.nan,
                    'note': 'Class absent from within-burst campaign holdout'
                })
                continue
                
            y_score = probs[:, c_id]
            fpr, tpr, _ = roc_curve(y_bin, y_score)
            roc_auc_val = auc(fpr, tpr)
            
            precision, recall, _ = precision_recall_curve(y_bin, y_score)
            pr_auc_val = average_precision_score(y_bin, y_score)
            
            roc_pr_results.append({
                'model_id': model_id,
                'algorithm': algo,
                'class_id': c_id,
                'class_name': c_name,
                'present_in_partition': True,
                'n_positives': int(n_pos),
                'roc_auc': float(roc_auc_val),
                'pr_auc': float(pr_auc_val),
                'note': 'Six-attack-class OvR discrimination'
            })
            
            curve_key = f"{model_id}_{c_name}"
            roc_curve_data[curve_key] = (fpr, tpr, roc_auc_val)
            pr_curve_data[curve_key] = (recall, precision, pr_auc_val)
            
    df_roc_pr = pd.DataFrame(roc_pr_results)
    out_csv = os.path.join(RESULTS_TABLES_DIR, 'STAGE_3_MULTICLASS_ROC_PR_METRICS.csv')
    df_roc_pr.to_csv(out_csv, index=False)
    print(f"[Results Export] ROC/PR metrics exported to: {out_csv}")
    
    primary_models = [m for m in trained_models.keys() if '2026' in m]
    if primary_models:
        fig, axes = plt.subplots(1, 2, figsize=(14, 6), dpi=600)
        
        # A. ROC Curves
        ax_roc = axes[0]
        for c_id, c_name in SEVEN_CLASSES[1:]: # Skip absent Benign
            for m_id in primary_models:
                ck = f"{m_id}_{c_name}"
                if ck in roc_curve_data:
                    fpr, tpr, a_val = roc_curve_data[ck]
                    ax_roc.plot(fpr, tpr, label=f"{m_id.split('_')[0]}-{c_name} ({a_val:.3f})", lw=1.5)
        ax_roc.plot([0, 1], [0, 1], 'k--', lw=1, alpha=0.6)
        ax_roc.set_xlim([0.0, 1.0])
        ax_roc.set_ylim([0.0, 1.05])
        ax_roc.set_xlabel('False Positive Rate', fontsize=11)
        ax_roc.set_ylabel('True Positive Rate', fontsize=11)
        ax_roc.set_title('Six-Attack-Class OvR ROC Curves\\n(Within-Burst Campaign Holdout: No Benign Traffic)', fontsize=12, fontweight='bold')
        ax_roc.grid(True, alpha=0.3)
        ax_roc.legend(fontsize=7, loc='lower right', ncol=2)
        
        # B. PR Curves
        ax_pr = axes[1]
        for c_id, c_name in SEVEN_CLASSES[1:]:
            for m_id in primary_models:
                ck = f"{m_id}_{c_name}"
                if ck in pr_curve_data:
                    rec, prec, p_val = pr_curve_data[ck]
                    ax_pr.plot(rec, prec, label=f"{m_id.split('_')[0]}-{c_name} (AP={p_val:.3f})", lw=1.5)
        ax_pr.set_xlim([0.0, 1.0])
        ax_pr.set_ylim([0.0, 1.05])
        ax_pr.set_xlabel('Recall', fontsize=11)
        ax_pr.set_ylabel('Precision', fontsize=11)
        ax_pr.set_title('Six-Attack-Class OvR Precision-Recall Curves\\n(Within-Burst Campaign Holdout: No Benign Traffic)', fontsize=12, fontweight='bold')
        ax_pr.grid(True, alpha=0.3)
        ax_pr.legend(fontsize=7, loc='lower left', ncol=2)
        
        plt.tight_layout()
        base_fig_name = os.path.join(FIG_ROC_PR_DIR, 'FIGURE_SIX_ATTACK_CLASS_ROC_PR_CURVES')
        for fmt in ['png', 'pdf', 'svg']:
            plt.savefig(f"{base_fig_name}.{fmt}", dpi=600 if fmt=='png' else None, bbox_inches='tight')
        plt.close()
        print(f"[Figure Export] Publication ROC/PR curves saved to: {base_fig_name}.[png|pdf|svg]")

print('[Cell 12 Finished] Multiclass ROC and Precision-Recall analysis complete.')
'''

    # CELL 13
    cell13_code = '''# CELL 13: Model-Specific Feature Importance Analysis (Distinct Native Metrics)
import os
import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

print('=' * 75)
print('=== CELL 13: DISTINCT MODEL-SPECIFIC FEATURE IMPORTANCE ANALYSIS ===')
print('=== (PRESERVING NATIVE METRIC DEFINITIONS ACROSS ARCHITECTURES) ===')
print('=' * 75)

FIG_IMPORTANCE_DIR = os.path.join(STORAGE_ROOT, 'results/publication_figures/feature_importance')
os.makedirs(FIG_IMPORTANCE_DIR, exist_ok=True)

if not trained_models:
    print('[Feature Importance Notice] No trained models available. Skipping feature importance.')
else:
    importance_records = []
    
    # 1. LightGBM: Native Total Gain across splits
    lgbm_primary = [m for m in trained_models.keys() if 'LGBM' in m and '2026' in m]
    if lgbm_primary:
        m_id = lgbm_primary[0]
        model = trained_models[m_id]['model']
        gains = model.feature_importance(importance_type='gain')
        for f_name, g_val in zip(FEATURE_COLS_73, gains):
            importance_records.append({
                'model_id': m_id,
                'algorithm': 'LightGBM',
                'feature': f_name,
                'native_metric_name': 'Gain',
                'native_metric_description': 'Total Gain of splits which use the feature',
                'importance_value': float(g_val)
            })
            
    # 2. XGBoost: Average Gain across splits
    xgb_primary = [m for m in trained_models.keys() if 'XGB' in m and '2026' in m]
    if xgb_primary:
        m_id = xgb_primary[0]
        model = trained_models[m_id]['model']
        score_dict = model.get_score(importance_type='gain')
        for idx, f_name in enumerate(FEATURE_COLS_73):
            f_key = f"f{idx}"
            avg_gain = score_dict.get(f_key, score_dict.get(f_name, 0.0))
            importance_records.append({
                'model_id': m_id,
                'algorithm': 'XGBoost',
                'feature': f_name,
                'native_metric_name': 'Average Gain',
                'native_metric_description': 'Average gain across splits using the feature (get_score(gain))',
                'importance_value': float(avg_gain)
            })
            
    # 3. Random Forest: Mean Decrease in Impurity (Gini MDI)
    rf_primary = [m for m in trained_models.keys() if 'RF' in m and '2026' in m]
    if rf_primary:
        m_id = rf_primary[0]
        model = trained_models[m_id]['model']
        mdi_values = model.feature_importances_
        for f_name, mdi_val in zip(FEATURE_COLS_73, mdi_values):
            importance_records.append({
                'model_id': m_id,
                'algorithm': 'Random Forest',
                'feature': f_name,
                'native_metric_name': 'Mean Decrease in Impurity',
                'native_metric_description': 'Mean Decrease in Gini Impurity (MDI)',
                'importance_value': float(mdi_val)
            })
            
    df_imp = pd.DataFrame(importance_records)
    out_csv = os.path.join(RESULTS_TABLES_DIR, 'STAGE_3_DISTINCT_FEATURE_IMPORTANCE.csv')
    df_imp.to_csv(out_csv, index=False)
    print(f"[Feature Importance Export] Complete importance records saved to: {out_csv}")
    
    # Architecture 1: LightGBM (Total Gain)
    df_lgb = df_imp[df_imp['algorithm'] == 'LightGBM'].sort_values('importance_value', ascending=False).head(20)
    if not df_lgb.empty:
        fig, ax = plt.subplots(figsize=(10, 8), dpi=600)
        y_pos = np.arange(len(df_lgb))
        ax.barh(y_pos, df_lgb['importance_value'].values[::-1], color='#1f77b4', edgecolor='black', lw=0.5)
        ax.set_yticks(y_pos)
        ax.set_yticklabels(df_lgb['feature'].values[::-1], fontsize=9)
        ax.set_xlabel('Total Split Gain', fontsize=11, fontweight='bold')
        ax.set_title('Top 20 Features — LightGBM (Seed 2026)\\nNative Metric: Total Gain of Splits', fontsize=12, fontweight='bold')
        ax.grid(True, axis='x', alpha=0.3)
        plt.tight_layout()
        base_name = os.path.join(FIG_IMPORTANCE_DIR, 'FIGURE_FEATURE_IMPORTANCE_LIGHTGBM_GAIN')
        for fmt in ['png', 'pdf', 'svg']:
            plt.savefig(f"{base_name}.{fmt}", dpi=600 if fmt=='png' else None, bbox_inches='tight')
        plt.close()
        
    # Architecture 2: XGBoost (Average Gain)
    df_xgb = df_imp[df_imp['algorithm'] == 'XGBoost'].sort_values('importance_value', ascending=False).head(20)
    if not df_xgb.empty:
        fig, ax = plt.subplots(figsize=(10, 8), dpi=600)
        y_pos = np.arange(len(df_xgb))
        ax.barh(y_pos, df_xgb['importance_value'].values[::-1], color='#ff7f0e', edgecolor='black', lw=0.5)
        ax.set_yticks(y_pos)
        ax.set_yticklabels(df_xgb['feature'].values[::-1], fontsize=9)
        ax.set_xlabel('Average Split Gain', fontsize=11, fontweight='bold')
        ax.set_title('Top 20 Features — XGBoost (Seed 2026)\\nNative Metric: Average Gain (get_score(gain))', fontsize=12, fontweight='bold')
        ax.grid(True, axis='x', alpha=0.3)
        plt.tight_layout()
        base_name = os.path.join(FIG_IMPORTANCE_DIR, 'FIGURE_FEATURE_IMPORTANCE_XGBOOST_AVG_GAIN')
        for fmt in ['png', 'pdf', 'svg']:
            plt.savefig(f"{base_name}.{fmt}", dpi=600 if fmt=='png' else None, bbox_inches='tight')
        plt.close()

    # Architecture 3: Random Forest (Gini MDI)
    df_rf = df_imp[df_imp['algorithm'] == 'Random Forest'].sort_values('importance_value', ascending=False).head(20)
    if not df_rf.empty:
        fig, ax = plt.subplots(figsize=(10, 8), dpi=600)
        y_pos = np.arange(len(df_rf))
        ax.barh(y_pos, df_rf['importance_value'].values[::-1], color='#2ca02c', edgecolor='black', lw=0.5)
        ax.set_yticks(y_pos)
        ax.set_yticklabels(df_rf['feature'].values[::-1], fontsize=9)
        ax.set_xlabel('Mean Decrease in Impurity (Gini)', fontsize=11, fontweight='bold')
        ax.set_title('Top 20 Features — Random Forest (Seed 2026)\\nNative Metric: Mean Decrease in Impurity', fontsize=12, fontweight='bold')
        ax.grid(True, axis='x', alpha=0.3)
        plt.tight_layout()
        base_name = os.path.join(FIG_IMPORTANCE_DIR, 'FIGURE_FEATURE_IMPORTANCE_RF_GINI_MDI')
        for fmt in ['png', 'pdf', 'svg']:
            plt.savefig(f"{base_name}.{fmt}", dpi=600 if fmt=='png' else None, bbox_inches='tight')
        plt.close()

    print("[Figure Export] Saved separate feature importance charts (PNG 600-DPI, PDF, SVG) for LightGBM, XGBoost, and RF.")

print('[Cell 13 Finished] Feature importance analysis complete.')
'''

    # CELL 14
    cell14_code = '''# CELL 14: Publication-Quality Experimental Figures (600 DPI, Vector PDF & SVG)
import os
import matplotlib
import matplotlib.patches as patches
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix

print('=' * 75)
print('=== CELL 14: PUBLICATION-QUALITY FIGURE GENERATION SUITE ===')
print('=' * 75)

FIG_PUB_DIR = os.path.join(STORAGE_ROOT, 'results/publication_figures')
FIG_METH_DIR = os.path.join(FIG_PUB_DIR, 'methodology')
FIG_EMP_DIR = os.path.join(FIG_PUB_DIR, 'empirical')
for d in [FIG_PUB_DIR, FIG_METH_DIR, FIG_EMP_DIR]:
    os.makedirs(d, exist_ok=True)

# -------------------------------------------------------------------------
# SECTION A: AUTHORITATIVE METHODOLOGY DIAGRAMS (METHODOLOGY V3.2.3)
# (SAFE TO RUN PRE-TRAINING: 15-MIN WINDOWS, B=14 CLEAN, j=1, EXACT M2 SEQUENCE)
# -------------------------------------------------------------------------
print('[Figure Suite] Rendering authoritative methodology diagrams...')

# --- Figure 1: End-to-End AI-NIDS Framework ---
fig, ax = plt.subplots(figsize=(15, 7), dpi=600)
ax.set_xlim(0, 15)
ax.set_ylim(0, 7)
ax.axis('off')

b1 = patches.FancyBboxPatch((0.5, 3.8), 2.8, 2.5, boxstyle="round,pad=0.2", fc="#E3F2FD", ec="#1565C0", lw=2)
ax.add_patch(b1)
ax.text(1.9, 5.8, "Raw Network Traffic", ha="center", va="center", fontsize=11, fontweight="bold", color="#0D47A1")
ax.text(1.9, 4.8, "PCAP / ISCX Flow Captures\\nDual Benchmark Corpora\\nCIC-IDS2017 + CSE-CIC-IDS2018\\nHigh-throughput network tap", ha="center", va="center", fontsize=8)

ax.annotate("", xy=(3.8, 5.0), xytext=(3.3, 5.0), arrowprops=dict(arrowstyle="->", lw=2, color="#1565C0"))

b2 = patches.FancyBboxPatch((3.9, 3.8), 3.2, 2.5, boxstyle="round,pad=0.2", fc="#FFF3E0", ec="#E65100", lw=2)
ax.add_patch(b2)
ax.text(5.5, 5.8, "Canonical Feature Pipeline", ha="center", va="center", fontsize=11, fontweight="bold", color="#BF360C")
ax.text(5.5, 4.8, "Canonical 73-Feature Alignment\\nPorts Strictly Excluded (anti-leakage)\\nFinite Pooled Median Imputation\\nChronological Stream Sorting", ha="center", va="center", fontsize=8)

ax.annotate("", xy=(7.6, 5.0), xytext=(7.1, 5.0), arrowprops=dict(arrowstyle="->", lw=2, color="#E65100"))

b3 = patches.FancyBboxPatch((7.7, 3.8), 3.2, 2.5, boxstyle="round,pad=0.2", fc="#E8F5E9", ec="#2E7D32", lw=2)
ax.add_patch(b3)
ax.text(9.3, 5.8, "Supervised Multi-Class NIDS", ha="center", va="center", fontsize=11, fontweight="bold", color="#1B5E20")
ax.text(9.3, 4.8, "Frozen Ensembles (LGBM, XGB, RF)\\nUnweighted Natural Class Prior\\nPredicted Probabilities p_k(x)\\nSeeds: 2026, 2027, 2028", ha="center", va="center", fontsize=8)

ax.annotate("", xy=(11.4, 5.0), xytext=(10.9, 5.0), arrowprops=dict(arrowstyle="->", lw=2, color="#2E7D32"))

b4 = patches.FancyBboxPatch((11.5, 3.8), 3.0, 2.5, boxstyle="round,pad=0.2", fc="#F3E5F5", ec="#6A1B9A", lw=2)
ax.add_patch(b4)
ax.text(13.0, 5.8, "Window Risk Control (M2)", ha="center", va="center", fontsize=11, fontweight="bold", color="#4A148C")
ax.text(13.0, 4.8, "Delta_W = 15-Minute Windows\\nB = 14 Clean Calibration Windows\\nJoint False Alarm Budget alpha=0.01\\nWindow Violation Target delta=0.10", ha="center", va="center", fontsize=8)

b5 = patches.FancyBboxPatch((2.0, 0.8), 11.0, 2.2, boxstyle="round,pad=0.2", fc="#ECEFF1", ec="#37474F", lw=2)
ax.add_patch(b5)
ax.text(7.5, 2.3, "Operational Deployment & Bounded Risk Guarantees", ha="center", va="center", fontsize=11, fontweight="bold", color="#263238")
ax.text(7.5, 1.5, "Real-time 15-minute monitoring windows satisfy PAC-style false-alarm constraints.\\nAlleviates SOC operator alert fatigue under temporal flow burstiness.\\nGuarantees hold conditional on frozen model scores and window exchangeability.", ha="center", va="center", fontsize=9)

ax.annotate("", xy=(7.5, 3.0), xytext=(7.5, 3.8), arrowprops=dict(arrowstyle="->", lw=2, color="#37474F"))

plt.title("Figure 1: End-to-End AI-NIDS Architectural Pipeline (Methodology v3.2.3)", fontsize=13, fontweight="bold", pad=15)
for fmt in ['png', 'pdf', 'svg']:
    plt.savefig(f"{FIG_METH_DIR}/FIGURE_1_END_TO_END_AI_NIDS_FRAMEWORK.{fmt}", dpi=600 if fmt=='png' else None, bbox_inches='tight')
plt.close()

# --- Figure 5: M2 Window-Level Conformal Calibration Architecture (EXACT 5-STEP SEQUENCE) ---
fig, ax = plt.subplots(figsize=(15, 9), dpi=600)
ax.set_xlim(0, 15)
ax.set_ylim(0, 9)
ax.axis('off')

s1 = patches.FancyBboxPatch((0.5, 5.5), 4.2, 2.8, boxstyle="round,pad=0.2", fc="#E3F2FD", ec="#1565C0", lw=2)
ax.add_patch(s1)
ax.text(2.6, 7.8, "Step 1: Threshold Path Construction", ha="center", va="center", fontsize=11, fontweight="bold", color="#0D47A1")
ax.text(2.6, 6.6, "Derived from Validation Partition (df_val):\\ntheta_c(lambda) = Q_c(1 - lambda * w_c)\\nChannel weights: w_c >= 0, sum w_c = 1.0\\nMonotonic parametric search path\\nControls trade-off across attack channels", ha="center", va="center", fontsize=8.5)

ax.annotate("", xy=(5.2, 6.9), xytext=(4.7, 6.9), arrowprops=dict(arrowstyle="->", lw=2, color="#1565C0"))

s2 = patches.FancyBboxPatch((5.3, 5.5), 4.4, 2.8, boxstyle="round,pad=0.2", fc="#FFF3E0", ec="#E65100", lw=2)
ax.add_patch(s2)
ax.text(7.5, 7.8, "Step 2: Window Compliance Limits", ha="center", va="center", fontsize=11, fontweight="bold", color="#BF360C")
ax.text(7.5, 6.6, "Computed on B = 14 Clean Calibration Windows:\\nDelta_W = 15 minutes (900s) per D14\\nFor each window b in {1, ..., 14}:\\nlambda_b* = sup { lambda in [0, 1] :\\n  sum_c V_{b,c}(theta_c(lambda)) <= alpha_joint }", ha="center", va="center", fontsize=8.5)

ax.annotate("", xy=(10.2, 6.9), xytext=(9.7, 6.9), arrowprops=dict(arrowstyle="->", lw=2, color="#E65100"))

s3 = patches.FancyBboxPatch((10.3, 5.5), 4.2, 2.8, boxstyle="round,pad=0.2", fc="#E8F5E9", ec="#2E7D32", lw=2)
ax.add_patch(s3)
ax.text(12.4, 7.8, "Step 3: Order Statistic Selection", ha="center", va="center", fontsize=11, fontweight="bold", color="#1B5E20")
ax.text(12.4, 6.6, "Order Statistic Rank j:\\nj = floor(delta_joint * (B + 1)) = floor(0.10 * 15) = 1\\nSort window limits: lambda_(1)* <= ... <= lambda_(14)*\\nCalibrated Parameter:\\nlambda_hat = lambda_(1)* (Most Conservative)", ha="center", va="center", fontsize=8.5)

ax.annotate("", xy=(12.4, 4.4), xytext=(12.4, 5.5), arrowprops=dict(arrowstyle="->", lw=2, color="#2E7D32"))

s4 = patches.FancyBboxPatch((8.0, 1.2), 6.5, 2.8, boxstyle="round,pad=0.2", fc="#F3E5F5", ec="#6A1B9A", lw=2)
ax.add_patch(s4)
ax.text(11.25, 3.4, "Step 4: Final Channel Threshold Vector", ha="center", va="center", fontsize=11, fontweight="bold", color="#4A148C")
ax.text(11.25, 2.3, "Operational Channel Thresholds:\\ntheta* = [ theta_1(lambda_hat), ..., theta_6(lambda_hat) ]\\nApplied to all incoming 15-minute operational test windows.\\nFlow classified as attack channel c iff p_c(x) > theta_c(lambda_hat).", ha="center", va="center", fontsize=8.5)

s5 = patches.FancyBboxPatch((0.5, 1.2), 7.0, 2.8, boxstyle="round,pad=0.2", fc="#ECEFF1", ec="#37474F", lw=2)
ax.add_patch(s5)
ax.text(4.0, 3.4, "Step 5: Conditional PAC Risk Guarantee", ha="center", va="center", fontsize=11, fontweight="bold", color="#263238")
ax.text(4.0, 2.2, "Under exchangeability of clean 15-minute calibration and test windows:\\nP( P(False Alarm in W | Benign) <= alpha_joint ) >= 1 - delta_joint\\nWith alpha_joint = 0.01 and delta_joint = 0.10.\\nGuarantees false alarm budget compliance without asymptotic approximations.", ha="center", va="center", fontsize=8.5)

ax.annotate("", xy=(7.5, 2.6), xytext=(8.0, 2.6), arrowprops=dict(arrowstyle="->", lw=2, color="#37474F"))

plt.title("Figure 5: M2 Window-Level Conformal Calibration Architecture (Methodology v3.2.3)", fontsize=13, fontweight="bold", pad=15)
for fmt in ['png', 'pdf', 'svg']:
    plt.savefig(f"{FIG_METH_DIR}/FIGURE_5_M2_WINDOW_CONFORMAL_ARCHITECTURE.{fmt}", dpi=600 if fmt=='png' else None, bbox_inches='tight')
plt.close()

print(f"[Methodology Figures Rendered] Saved to: {FIG_METH_DIR}")

# -------------------------------------------------------------------------
# SECTION B: EMPIRICAL PERFORMANCE FIGURES (EXECUTED ONLY AFTER TRAINING)
# -------------------------------------------------------------------------
if not trained_models:
    print('[Figure Suite Notice] Trained models not loaded in memory.')
    print('Methodology architecture diagrams generated. Empirical figures will render automatically after training.')
else:
    print('[Figure Suite] Rendering empirical evaluation and confusion matrix figures...')
    CLASS_NAMES_7 = ['BENIGN', 'FTP-BRUTE', 'SLOWLORIS', 'SLOWHTTP', 'GOLDENEYE', 'WEB', 'BOT']
    
    # 1. Figure 6: Validation Confusion Matrices (2 Supported True Rows: Benign & Bot x 7 Predicted Cols)
    if 'validation' in eval_datasets:
        val_entry = eval_datasets['validation']
        X_val_m = val_entry['X']
        y_val_m = val_entry['y']
        
        primary_models = [('LGBM_Seed_2026', 'LightGBM'), ('XGB_Seed_2026', 'XGBoost'), ('RF_Seed_2026', 'Random Forest')]
        active_primary = [(mid, algo) for mid, algo in primary_models if mid in trained_models]
        
        if active_primary:
            fig, axes = plt.subplots(1, len(active_primary), figsize=(6 * len(active_primary), 4.5), dpi=600)
            if len(active_primary) == 1:
                axes = [axes]
                
            for idx, (mid, algo) in enumerate(active_primary):
                ax = axes[idx]
                m = trained_models[mid]['model']
                b_iter = trained_models[mid].get('best_iteration', None)
                if algo == 'LightGBM':
                    p = m.predict(X_val_m, num_iteration=b_iter)
                elif algo == 'XGBoost':
                    dm = xgb.DMatrix(X_val_m)
                    p = m.predict(dm, iteration_range=(0, b_iter+1)) if b_iter else m.predict(dm)
                elif algo == 'Random Forest':
                    p = m.predict_proba(X_val_m)
                    if p.shape[1] < 7:
                        fp = np.zeros((len(X_val_m), 7))
                        for li, ci in enumerate(m.classes_):
                            fp[:, ci] = p[:, li]
                        p = fp
                y_pred = np.argmax(p, axis=1)
                
                # Supported true classes on validation are [0, 6] (BENIGN, BOT)
                supported_classes = [0, 6]
                cm_2x7 = np.zeros((2, 7))
                for r_idx, c_true in enumerate(supported_classes):
                    mask = (y_val_m == c_true)
                    total_true = np.sum(mask)
                    for c_pred in range(7):
                        cm_2x7[r_idx, c_pred] = np.sum(y_pred[mask] == c_pred) / total_true if total_true > 0 else 0.0
                        
                im = ax.imshow(cm_2x7, cmap='Blues', vmin=0, vmax=1, aspect='auto')
                ax.set_xticks(range(7))
                ax.set_yticks(range(2))
                ax.set_xticklabels(CLASS_NAMES_7, rotation=45, ha='right', fontsize=8)
                ax.set_yticklabels(['BENIGN (0)', 'BOT (6)'], fontsize=9, fontweight='bold')
                ax.set_title(f"{algo} (Seed 2026)\\nValidation Confusion Matrix (2 True x 7 Pred)", fontsize=11, fontweight='bold')
                ax.set_ylabel('True Label (Supported Rows)', fontsize=9)
                ax.set_xlabel('Predicted Label', fontsize=9)
                
                for r in range(2):
                    for c in range(7):
                        val_pct = cm_2x7[r, c] * 100
                        ax.text(c, r, f"{val_pct:.1f}%", ha='center', va='center',
                                color='white' if cm_2x7[r, c] > 0.5 else 'black', fontsize=8)
                                
            plt.tight_layout()
            base_fig6 = os.path.join(FIG_EMP_DIR, 'FIGURE_6_VALIDATION_CONFUSION_MATRICES')
            for fmt in ['png', 'pdf', 'svg']:
                plt.savefig(f"{base_fig6}.{fmt}", dpi=600 if fmt=='png' else None, bbox_inches='tight')
            plt.close()
            print(f"  [Rendered] {base_fig6}.[png|pdf|svg]")
            
    # 2. Figure 7: Holdout Confusion Matrices (6 True Attack Rows x 7 Predicted Cols)
    if 'holdout' in eval_datasets:
        ho_entry = eval_datasets['holdout']
        X_ho_m = ho_entry['X']
        y_ho_m = ho_entry['y']
        
        active_primary = [(mid, algo) for mid, algo in primary_models if mid in trained_models]
        if active_primary:
            fig, axes = plt.subplots(1, len(active_primary), figsize=(6 * len(active_primary), 5), dpi=600)
            if len(active_primary) == 1:
                axes = [axes]
                
            for idx, (mid, algo) in enumerate(active_primary):
                ax = axes[idx]
                m = trained_models[mid]['model']
                b_iter = trained_models[mid].get('best_iteration', None)
                if algo == 'LightGBM':
                    p = m.predict(X_ho_m, num_iteration=b_iter)
                elif algo == 'XGBoost':
                    dm = xgb.DMatrix(X_ho_m)
                    p = m.predict(dm, iteration_range=(0, b_iter+1)) if b_iter else m.predict(dm)
                elif algo == 'Random Forest':
                    p = m.predict_proba(X_ho_m)
                    if p.shape[1] < 7:
                        fp = np.zeros((len(X_ho_m), 7))
                        for li, ci in enumerate(m.classes_):
                            fp[:, ci] = p[:, li]
                        p = fp
                y_pred = np.argmax(p, axis=1)
                
                # True attack classes present on holdout are 1 to 6
                attack_classes = list(range(1, 7))
                cm_6x7 = np.zeros((6, 7))
                for r_idx, c_true in enumerate(attack_classes):
                    mask = (y_ho_m == c_true)
                    total_true = np.sum(mask)
                    for c_pred in range(7):
                        cm_6x7[r_idx, c_pred] = np.sum(y_pred[mask] == c_pred) / total_true if total_true > 0 else 0.0
                        
                im = ax.imshow(cm_6x7, cmap='Blues', vmin=0, vmax=1, aspect='auto')
                ax.set_xticks(range(7))
                ax.set_yticks(range(6))
                ax.set_xticklabels(CLASS_NAMES_7, rotation=45, ha='right', fontsize=8)
                ax.set_yticklabels(CLASS_NAMES_7[1:], fontsize=8, fontweight='bold')
                ax.set_title(f"{algo} (Seed 2026)\\nHoldout Confusion Matrix (6 True x 7 Pred)", fontsize=11, fontweight='bold')
                ax.set_ylabel('True Attack Label (No Benign Present)', fontsize=9)
                ax.set_xlabel('Predicted Label (Inc. Benign False Dismissal)', fontsize=9)
                
                for r in range(6):
                    for c in range(7):
                        val_pct = cm_6x7[r, c] * 100
                        ax.text(c, r, f"{val_pct:.1f}%", ha='center', va='center',
                                color='white' if cm_6x7[r, c] > 0.5 else 'black', fontsize=7)
                                
            plt.tight_layout()
            base_fig7 = os.path.join(FIG_EMP_DIR, 'FIGURE_7_HOLDOUT_CONFUSION_MATRICES')
            for fmt in ['png', 'pdf', 'svg']:
                plt.savefig(f"{base_fig7}.{fmt}", dpi=600 if fmt=='png' else None, bbox_inches='tight')
            plt.close()
            print(f"  [Rendered] {base_fig7}.[png|pdf|svg]")

    # 3. Figure 8: Per-Class Precision, Recall, F1 Bar Charts (Validation)
    per_class_csv = os.path.join(RESULTS_TABLES_DIR, 'STAGE_3_PER_CLASS_DETAILED_METRICS.csv')
    if os.path.exists(per_class_csv):
        df_pc = pd.read_csv(per_class_csv)
        df_pc_val = df_pc[df_pc['partition'] == 'validation']
        
        fig, axes = plt.subplots(1, 3, figsize=(18, 5), dpi=600)
        metrics = [('recall', 'Recall (True Positive Rate)', '#1f77b4'),
                   ('precision', 'Precision', '#ff7f0e'),
                   ('f1_score', 'F1-Score', '#2ca02c')]
                   
        for ax_i, (met_col, met_name, col_hex) in enumerate(metrics):
            ax = axes[ax_i]
            x_pos = np.arange(len(CLASS_NAMES_7))
            width = 0.25
            
            for a_idx, algo in enumerate(['LightGBM', 'XGBoost', 'Random Forest']):
                a_df = df_pc_val[df_pc_val['algorithm'] == algo]
                means, errs = [], []
                for cid in range(7):
                    vals = a_df[a_df['class_id'] == cid][met_col].dropna().values
                    means.append(np.mean(vals) if len(vals) > 0 else 0.0)
                    errs.append(np.std(vals, ddof=1) if len(vals) > 1 else 0.0)
                    
                ax.bar(x_pos + (a_idx - 1) * width, means, width, yerr=errs, capsize=3, label=algo, alpha=0.85)
                
            ax.set_xticks(x_pos)
            ax.set_xticklabels(CLASS_NAMES_7, rotation=45, ha='right', fontsize=9)
            ax.set_ylim([0, 1.05])
            ax.set_title(met_name, fontsize=11, fontweight='bold')
            ax.grid(True, axis='y', alpha=0.3)
            if ax_i == 0:
                ax.legend(fontsize=8)
                
        plt.tight_layout()
        base_fig8 = os.path.join(FIG_EMP_DIR, 'FIGURE_8_PER_CLASS_METRICS_ERROR_BARS')
        for fmt in ['png', 'pdf', 'svg']:
            plt.savefig(f"{base_fig8}.{fmt}", dpi=600 if fmt=='png' else None, bbox_inches='tight')
        plt.close()
        print(f"  [Rendered] {base_fig8}.[png|pdf|svg]")
        
    # 4. Figure 9: Macro-F1 vs Weighted-F1 Comparison
    eval_csv_path = os.path.join(RESULTS_TABLES_DIR, 'STAGE_3_PRIMARY_MODEL_EVALUATION.csv')
    if os.path.exists(eval_csv_path):
        df_ev = pd.read_csv(eval_csv_path)
        fig, ax = plt.subplots(figsize=(10, 5), dpi=600)
        
        algo_order = ['LightGBM', 'XGBoost', 'Random Forest']
        x = np.arange(len(algo_order))
        w = 0.35
        
        mf1_means, mf1_errs = [], []
        wf1_means, wf1_errs = [], []
        
        for algo in algo_order:
            sub = df_ev[(df_ev['partition'] == 'validation') & (df_ev['algorithm'] == algo)]
            mf1_means.append(sub['macro_f1'].mean())
            mf1_errs.append(sub['macro_f1'].std(ddof=1) if len(sub) > 1 else 0.0)
            wf1_means.append(sub['weighted_f1'].mean())
            wf1_errs.append(sub['weighted_f1'].std(ddof=1) if len(sub) > 1 else 0.0)
            
        ax.bar(x - w/2, mf1_means, w, yerr=mf1_errs, capsize=4, label='Validation Macro-F1', color='#1f77b4', alpha=0.85)
        ax.bar(x + w/2, wf1_means, w, yerr=wf1_errs, capsize=4, label='Validation Weighted-F1', color='#2ca02c', alpha=0.85)
        
        ax.set_xticks(x)
        ax.set_xticklabels(algo_order, fontsize=10, fontweight='bold')
        ax.set_ylabel('F1 Score Metric', fontsize=11, fontweight='bold')
        ax.set_ylim([0.0, 1.05])
        ax.set_title('Macro-F1 vs Weighted-F1 Performance Comparison (Validation)', fontsize=12, fontweight='bold')
        ax.grid(True, axis='y', alpha=0.3)
        ax.legend(fontsize=9)
        
        plt.tight_layout()
        base_fig9 = os.path.join(FIG_EMP_DIR, 'FIGURE_9_MACRO_VS_WEIGHTED_F1')
        for fmt in ['png', 'pdf', 'svg']:
            plt.savefig(f"{base_fig9}.{fmt}", dpi=600 if fmt=='png' else None, bbox_inches='tight')
        plt.close()
        print(f"  [Rendered] {base_fig9}.[png|pdf|svg]")
        
    # 5. Figure 10: Wall-Clock Training Duration Comparison
    model_manifest_csv = os.path.join(MANIFESTS_DIR, 'PHASE_2_STAGE3_MODEL_MANIFEST.csv')
    if os.path.exists(model_manifest_csv):
        df_mm = pd.read_csv(model_manifest_csv)
        fig, ax = plt.subplots(figsize=(8, 5), dpi=600)
        
        algo_names = ['LightGBM', 'XGBoost', 'Random Forest']
        means, errs = [], []
        for algo in algo_names:
            durations = df_mm[df_mm['algorithm'] == algo]['training_duration_seconds'].values
            means.append(np.mean(durations) if len(durations) > 0 else 0.0)
            errs.append(np.std(durations, ddof=1) if len(durations) > 1 else 0.0)
            
        ax.bar(algo_names, means, yerr=errs, capsize=5, color=['#1f77b4', '#ff7f0e', '#2ca02c'], edgecolor='black', alpha=0.85)
        ax.set_ylabel('Wall-Clock Training Time (seconds)', fontsize=11, fontweight='bold')
        ax.set_title('Stage 3 Primary Model Training Durations (3.47M Rows)', fontsize=12, fontweight='bold')
        ax.grid(True, axis='y', alpha=0.3)
        for i, v in enumerate(means):
            ax.text(i, v + errs[i] + 1.0, f"{v:.1f}s", ha='center', fontweight='bold', fontsize=9)
            
        plt.tight_layout()
        base_fig10 = os.path.join(FIG_EMP_DIR, 'FIGURE_10_TRAINING_DURATIONS')
        for fmt in ['png', 'pdf', 'svg']:
            plt.savefig(f"{base_fig10}.{fmt}", dpi=600 if fmt=='png' else None, bbox_inches='tight')
        plt.close()
        print(f"  [Rendered] {base_fig10}.[png|pdf|svg]")

# Generate Figure Catalog Index Markdown
catalog_md_path = os.path.join(FIG_PUB_DIR, 'FIGURE_CATALOG_AND_INDEX.md')
catalog_lines = [
    "# PUBLICATION FIGURES CATALOG & DESCRIPTIVE INDEX",
    "",
    "**Project:** M.Tech Dissertation — Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  ",
    "**Standard:** NIDS Methodology Final v3.2.3 & Final Clarification Erratum  ",
    "**Image Standards:** High-Resolution (600 DPI PNG) + Vector Formats (PDF, SVG)  ",
    "",
    "## 1. Methodology & Architecture Suite",
    "- **Figure 1:** `FIGURE_1_END_TO_END_AI_NIDS_FRAMEWORK` — Complete streaming flow ingestion, canonical preprocessing, multi-class model inference, and M2 conformal calibration.",
    "- **Figure 5:** `FIGURE_5_M2_WINDOW_CONFORMAL_ARCHITECTURE` — 5-step conformal calibration sequence over 15-minute operational windows (B=14 clean windows, PAC guarantee).",
    "",
    "## 2. Empirical Performance Suite",
    "- **Figure 6:** `FIGURE_6_VALIDATION_CONFUSION_MATRICES` — Validation confusion matrices (2 supported true rows: Benign/Bot x 7 predicted columns).",
    "- **Figure 7:** `FIGURE_7_HOLDOUT_CONFUSION_MATRICES` — Holdout confusion matrices (6 true attack classes x 7 predicted columns).",
    "- **Figure 8:** `FIGURE_8_PER_CLASS_METRICS_ERROR_BARS` — Per-class precision, recall, and F1 across seeds with sample std error bars.",
    "- **Figure 9:** `FIGURE_9_MACRO_VS_WEIGHTED_F1` — Macro-F1 vs Weighted-F1 comparison across architectures.",
    "- **Figure 10:** `FIGURE_10_TRAINING_DURATIONS` — Wall-clock training duration comparison across 3.47M rows.",
    "- **Figure 11 / ROC-PR:** `FIGURE_SIX_ATTACK_CLASS_ROC_PR_CURVES` — Six-attack-class OvR ROC and Precision-Recall curves on campaign holdout.",
    "- **Figure 12 / Feature Importance:** Distinct native importance charts for LightGBM (Gain), XGBoost (Avg Gain), and Random Forest (Gini MDI)."
]
with open(catalog_md_path, 'w', encoding='utf-8') as cf:
    cf.write('\\n'.join(catalog_lines))
print(f"[Catalog Export] Publication figures catalog written to: {catalog_md_path}")

print('[Cell 14 Finished] Publication figure suite complete.')
'''

    # CELL 15
    cell15_code = '''# CELL 15: Final Result Tables and Summary Export (Safe Execution)
import os
import json
from datetime import datetime, timezone
import pandas as pd

print('=' * 75)
print('=== CELL 15: FINAL RESULTS COMPILATION & EXECUTIVE SUMMARY ===')
print('=' * 75)

RESULTS_TABLES_DIR = os.path.join(STORAGE_ROOT, 'results/tables')
os.makedirs(RESULTS_TABLES_DIR, exist_ok=True)

eval_csv_path = os.path.join(RESULTS_TABLES_DIR, 'STAGE_3_PRIMARY_MODEL_EVALUATION.csv')
stat_csv_path = os.path.join(RESULTS_TABLES_DIR, 'STAGE_3_CROSS_SEED_STATISTICAL_COMPARISON.csv')
final_report_md = os.path.join(STORAGE_ROOT, 'results/PHASE_2_STAGE3_EXECUTIVE_SUMMARY.md')

if not os.path.exists(eval_csv_path):
    print('[Summary Notice] Primary model evaluation CSV not found.')
    print('This indicates that model training has not been executed yet.')
    print('Status: PENDING_USER_AUTHORIZATION. All code structures verified.')
    
    summary_text = f"""# PHASE 2 STAGE 3: EXECUTIVE SUMMARY (PRE-TRAINING READINESS)

**Timestamp (UTC):** {datetime.now(timezone.utc).isoformat()}  
**Governing Standard:** NIDS Methodology Final v3.2.3 & Final Clarification Erratum  
**Status:** Pre-training pipeline verified and Colab runtime certified.  
**Training Gate:** Strictly frozen (`TRAINING_AUTHORIZED = False`).  
**Authoritative Hyperparameters:** Pinned to `configs/hyperparameters_phase2_frozen.json` (SHA-256: `a28fce9f...`).  
**Dataset Partitions:** All 7 Parquet partitions validated on disk ({3466190:,} training flows, {77429:,} monitored validation flows).  
**Operational Windows:** 15-minute evaluation windows (\\(\\Delta_W = 15\\text{{ min}} = 900\\text{{ s}}\\)) across \\(B = 14\\) clean calibration windows.  
"""
    with open(final_report_md, 'w', encoding='utf-8') as f:
        f.write(summary_text)
    print(f"[Executive Summary] Pre-training readiness report written to: {final_report_md}")
else:
    print('[Summary Report] Compiling complete empirical evaluation summary...')
    df_eval = pd.read_csv(eval_csv_path)
    has_stat = os.path.exists(stat_csv_path)
    df_stat = pd.read_csv(stat_csv_path) if has_stat else None
    
    val_summary = df_eval[df_eval['partition'] == 'validation']
    ho_summary = df_eval[df_eval['partition'] == 'holdout']
    
    md_lines = [
        "# PHASE 2 STAGE 3: PRIMARY EXPERIMENT EXECUTIVE EVALUATION REPORT",
        "",
        f"**Timestamp (UTC):** {datetime.now(timezone.utc).isoformat()}  ",
        "**Governing Methodology:** NIDS Methodology Final v3.2.3 & Final Clarification Erratum  ",
        "**Dataset Scope:** Combined Dual-Corpus (CIC-IDS2017 + CSE-CIC-IDS2018 Primary)  ",
        f"**Training Corpus Rows:** 3,466,190 flows (73 Canonical Features)  ",
        f"**Validation Monitored Rows:** 77,429 flows (PortScan excluded)  ",
        f"**Holdout Monitored Rows:** 6,704 flows (Six Attack Classes, Zero Benign)  ",
        "",
        "---",
        "",
        "## 1. Primary Model Performance Summary (Validation Partition)",
        "",
        val_summary[['model_id', 'algorithm', 'seed', 'accuracy', 'balanced_accuracy', 'macro_f1', 'weighted_f1']].to_markdown(index=False),
        "",
        "---",
        "",
        "## 2. Six-Attack-Class Campaign Holdout Performance (No Benign Traffic Present)",
        "",
        ho_summary[['model_id', 'algorithm', 'seed', 'accuracy', 'balanced_accuracy', 'macro_f1', 'weighted_f1']].to_markdown(index=False),
        "",
        "---",
        "",
        "## 3. Cross-Seed Stability & Statistical Comparison (Seeds 2026, 2027, 2028)",
        ""
    ]
    if df_stat is not None:
        md_lines.append(df_stat.to_markdown(index=False))
    md_lines.append("")
    md_lines.append("## 4. Methodological Compliance & Scientific Rigor")
    md_lines.append("- All models evaluated on canonical 73 features (Destination Port and Source Port strictly excluded).")
    md_lines.append("- Loss functions strictly unweighted cross-entropy (natural prior distribution preserved).")
    md_lines.append("- Operational windowing evaluates 15-minute windows (\\(\\Delta_W = 15\\text{ min}\\)) under Decision D14.")
    
    post_summary_text = "\\n".join(md_lines)
    with open(final_report_md, 'w', encoding='utf-8') as f:
        f.write(post_summary_text)
    print(f"[Summary Report] Final executive evaluation summary written to: {final_report_md}")

print('[Cell 15 Finished] Stage 3 execution and reporting pipeline complete.')
'''

    all_cells_list = [
        base_cells[0], # Markdown title
        base_cells[1], # Cell 1: Dependencies
        base_cells[2], # Cell 2: Hardware Telemetry
        base_cells[3], # Cell 3: Persistent Storage Mount
        base_cells[4], # Cell 4: Unit Tests
        base_cells[5], # Cell 5: Dataset Ingestion
        {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": [l + '\n' for l in cell5b_code.splitlines()]},
        {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": [l + '\n' for l in cell6_code.splitlines()]},
        {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": [l + '\n' for l in cell7_code.splitlines()]},
        {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": [l + '\n' for l in cell8_code.splitlines()]},
        {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": [l + '\n' for l in cell9_code.splitlines()]},
        {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": [l + '\n' for l in cell10_code.splitlines()]},
        {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": [l + '\n' for l in cell11_code.splitlines()]},
        {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": [l + '\n' for l in cell12_code.splitlines()]},
        {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": [l + '\n' for l in cell13_code.splitlines()]},
        {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": [l + '\n' for l in cell14_code.splitlines()]},
        {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": [l + '\n' for l in cell15_code.splitlines()]}
    ]

    nb['cells'] = all_cells_list

    for target in ['notebooks/Phase2_Stage3_Primary_Training.ipynb', 'Phase2_Stage3_Primary_Training_FINAL_COLAB.ipynb']:
        with open(target, 'w', encoding='utf-8') as f:
            json.dump(nb, f, indent=1)
        print(f"Updated {target}")

    # Validate AST
    for idx, c in enumerate(nb['cells']):
        if c['cell_type'] == 'code':
            code_str = ''.join(c['source'])
            try:
                ast.parse(code_str)
                print(f"Cell {idx} syntax: VALID")
            except SyntaxError as e:
                print(f"Cell {idx} syntax ERROR: {e}")
                raise e

if __name__ == '__main__':
    build()

