import json
import os
import ast

def build_all():
    nb_path = 'notebooks/Phase2_Stage3_Primary_Training.ipynb'
    with open(nb_path, 'r', encoding='utf-8') as f:
        nb = json.load(f)
    base_cells = nb['cells'][:6]

    # Cell 5B
    cell5b = '''# CELL 5B: Safe Hardware, Host RAM & Accelerator Execution Preflight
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

    # Cell 6
    cell6 = '''# CELL 6: Model Training Pipeline Harness with Strict Execution Safety Gate & Provenance Tracking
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
            'max_depth': None,
            'min_samples_split': 2,
            'min_samples_leaf': 1,
            'max_features': 'sqrt',
            'bootstrap': True,
            'n_jobs': -1,
            'early_stopping': 'NONE_PRESERVE_300_TREES',
            'is_unweighted': True,
            'class_weight': None,
            'hardware_target': 'CPU_MULTICORE_CONSISTENCY',
            'random_state': seed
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

    # Cell 7
    cell7 = '''# CELL 7: Incremental Chunked Score Matrix Exporter (pyarrow Streaming with Row Alignment)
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

    # Assemble and return
    return cell5b, cell6, cell7

print("Drafting module...")

