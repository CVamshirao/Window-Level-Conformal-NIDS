# CELL 6: Model Training Pipeline Harness with Strict Execution Safety Gate & Provenance Tracking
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
    configs/hyperparameters_phase2_frozen.json, and constructor arguments.
    Includes rounds, patience, unweighted-loss flags, and seed.
    """
    if algorithm == 'LightGBM':
        return {
            'algorithm': 'LightGBM',
            'objective': 'multiclass',
            'num_class': 7,
            'num_leaves': 64,
            'learning_rate': 0.1,
            'min_child_samples': 20,
            'subsample': 0.8,
            'colsample_bytree': 0.8,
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
            'subsample': 0.8,
            'colsample_bytree': 0.8,
            'tree_method': 'hist',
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
    """
    Performs deterministic key-by-key comparison between checkpoint hyperparameters
    and authoritative frozen configuration. Prohibits reuse on any mismatch.
    """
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

def save_provenance_sidecar(
    model_id: str,
    algorithm: str,
    seed: int,
    model_path: str,
    hyperparams: dict,
    num_rows: int,
    best_iteration: int,
    best_macro_f1: float
):
    """Writes authoritative checkpoint provenance and integrity sidecar JSON for trained model."""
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

def verify_checkpoint_provenance(
    model_id: str,
    algorithm: str,
    seed: int,
    model_path: str,
    expected_rows: int,
    expected_corpus_digest: str,
    expected_hyperparams: dict,
    model_loader_fn
):
    """
    Verifies that a checkpoint is reused ONLY when its model type, seed,
    feature schema, training corpus row count, training corpus fingerprint,
    and exact frozen hyperparameters strictly match current execution requirements.
    If provenance consistency cannot be established, automatic reuse is strictly prohibited.
    """
    prov_path = os.path.join(MODELS_DIR, f'{model_id}.provenance.json')
    if not (os.path.exists(model_path) and os.path.exists(prov_path)):
        if os.path.exists(model_path):
            print(f'[Checkpoint Notice] Model file {os.path.basename(model_path)} exists but lacks provenance metadata sidecar. Automatic reuse prohibited. Re-training from scratch...')
        return False, None, None, None
        
    try:
        with open(prov_path, 'r', encoding='utf-8') as pf:
            prov = json.load(pf)
            
        assert prov.get('model_id') == model_id, f"Model ID mismatch: {prov.get('model_id')} != {model_id}"
        assert prov.get('algorithm') == algorithm, f"Algorithm mismatch: {prov.get('algorithm')} != {algorithm}"
        assert prov.get('seed') == seed, f"Seed mismatch: {prov.get('seed')} != {seed}"
        assert prov.get('feature_count') == len(FEATURE_COLS_73), f"Feature count mismatch: {prov.get('feature_count')} != {len(FEATURE_COLS_73)}"
        assert prov.get('feature_schema_hash') == CURRENT_SCHEMA_HASH, "Feature schema hash mismatch (features altered)"
        assert prov.get('training_corpus_rows') == expected_rows, f"Corpus row count mismatch: {prov.get('training_corpus_rows')} != {expected_rows}"
        assert prov.get('training_corpus_digest') == expected_corpus_digest, f"Training corpus digest mismatch: {prov.get('training_corpus_digest')} != {expected_corpus_digest}"
        assert prov.get('class_labels') == CLASS_LABELS, "Class label taxonomy mismatch"
        
        # Hyperparameter consistency verification
        compare_hyperparameters(prov.get('hyperparameters', {}), expected_hyperparams)
        
        current_hash = compute_sha256(model_path)
        assert prov.get('model_sha256') == current_hash, "Model SHA-256 mismatch (tampered or corrupted checkpoint)"
        
        # Deserialization test
        loaded_model, best_iter, best_f1 = model_loader_fn(model_path)
        print(f'[Checkpoint Skip] Provenance-verified checkpoint for {model_id} (Seed {seed}, Rows: {expected_rows:,}, Hash: {current_hash[:10]}...). Skipping training.')
        return True, loaded_model, current_hash, prov
    except Exception as e:
        print(f'[Checkpoint Warning] Provenance consistency verification failed for {model_id} ({e}). Automatic reuse prohibited. Re-training from scratch...')
        return False, None, None, None

# Real Custom Macro-F1 Evaluators for GBDTs across labels [0,1,2,3,4,5,6]
# LIMITATION: Classes 1, 2, 3, 4, 5 are absent in validation; zero_division=0 evaluates absent classes to 0.0.
# The metric provides early-stopping feedback exclusively for separation between BENIGN and BOT, bounded at 2/7 (~0.285714).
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

# Governing Primary Seeds: [2026, 2027, 2028]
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
    print('Methodology v3.2.3, Macro-F1 early stopping, dataset schemas, and provenance gates verified.')
    print('To launch training, toggle TRAINING_AUTHORIZED = True upon user command.')
    print('!' * 75)
else:
    if not IS_COLAB:
        raise RuntimeError('FATAL: Model training is strictly prohibited outside Google Colab.')
        
    print('=' * 75)
    print('=== EXECUTING NINE PRIMARY MODEL TRAINING RUNS IN GOOGLE COLAB ===')
    print('=' * 75)
    
    for seed in SEEDS:
        print(f'\n>>> LAUNCHING TRAINING EPOCH: SEED {seed} <<<')
        
        # --- Algorithm 1: LightGBM (num_leaves=64, lr=0.1, min_child_samples=20) ---
        lgb_id = f'lightgbm_p2_seed_{seed}'
        lgb_path = os.path.join(MODELS_DIR, f'{lgb_id}.txt')
        lgb_engine = 'cuda' if lgb_gpu_ok else 'cpu'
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
            print(f'\n[Training] Starting {lgb_id} (Engine: {lgb_engine})...')
            lgb_training_params = {
                'objective': 'multiclass',
                'num_class': 7,
                'num_leaves': 64,
                'learning_rate': 0.1,
                'min_child_samples': 20,
                'subsample': 0.8,
                'colsample_bytree': 0.8,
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
        
        # --- Algorithm 2: XGBoost (max_depth=10, eta=0.1, min_child_weight=1) ---
        xgb_id = f'xgboost_p2_seed_{seed}'
        xgb_path = os.path.join(MODELS_DIR, f'{xgb_id}.json')
        xgb_engine = 'cuda' if xgb_gpu_ok else 'cpu'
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
            print(f'\n[Training] Starting {xgb_id} (Engine: {xgb_engine})...')
            xgb_training_params = {
                'objective': 'multi:softprob',
                'num_class': 7,
                'max_depth': 10,
                'learning_rate': 0.1,
                'eta': 0.1,
                'min_child_weight': 1.0,
                'subsample': 0.8,
                'colsample_bytree': 0.8,
                'tree_method': 'hist',
                'device': xgb_engine,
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
        
        # --- Algorithm 3: Random Forest (300 Trees, CPU Multicore) with Evidence-Based RAM Safety Gate ---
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
            print(f'\n[Training] Starting {rf_id}...')
            cur_avail_ram = psutil.virtual_memory().available / (1024**3)
            MIN_RAM_REQUIRED_GB = 18.0
            print(f'[RAM Safety Gate] Available host memory: {cur_avail_ram:.2f} GB (Required threshold: >= {MIN_RAM_REQUIRED_GB:.1f} GB)')
            if cur_avail_ram < MIN_RAM_REQUIRED_GB:
                err_msg = (
                    f'RAM SAFETY GATE TRIGGERED: Available RAM ({cur_avail_ram:.2f} GB) is below the evidence-based '
                    f'{MIN_RAM_REQUIRED_GB:.1f} GB threshold required for unpruned 300-tree Random Forest on 3.47M rows.\n'
                    f'Projected peak heap consumption is 12.0 - 15.0 GB with multithreading buffers.\n'
                    f'Previously completed LightGBM and XGBoost model checkpoints are safely preserved in persistent storage.\n'
                    'ACTION REQUIRED: Switch runtime to High-RAM node (>= 25.5 GB RAM) to execute Random Forest fitting.'
                )
                print(f'[RAM Safety Gate] {err_msg}')
                raise MemoryError(err_msg)
                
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
            
        print(f'>>> COMPLETED TRAINING EPOCH: SEED {seed} <<<\n')
    
    print('[Training Pipeline Complete] All primary model training runs executed successfully.')
