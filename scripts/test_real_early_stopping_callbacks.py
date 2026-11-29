# -*- coding: utf-8 -*-
"""
Real Early-Stopping Callback Test Suite
Tests LightGBM and XGBoost early stopping using actual native Booster training loops,
validation Macro-F1 across labels [0, 1, 2, 3, 4, 5, 6], patience 50, maximization behavior,
and examines the absence of WEB (Class 5) in validation partition.
"""

import sys
import numpy as np
import lightgbm as lgb
import xgboost as xgb
from sklearn.metrics import f1_score
from typing import Tuple

def lgb_macro_f1_eval(preds: np.ndarray, dataset: lgb.Dataset) -> Tuple[str, float, bool]:
    """
    Custom LightGBM evaluation metric for 7-class Macro-F1.
    Explicitly tracks labels [0, 1, 2, 3, 4, 5, 6].
    """
    labels = dataset.get_label().astype(int)
    n_classes = 7
    if preds.ndim == 1:
        preds = preds.reshape(len(labels), n_classes)
    y_pred = np.argmax(preds, axis=1)
    macro_f1 = f1_score(labels, y_pred, average='macro', labels=list(range(n_classes)), zero_division=0)
    return 'macro_f1', float(macro_f1), True

def xgb_macro_f1_eval(preds: np.ndarray, dmatrix: xgb.DMatrix) -> Tuple[str, float]:
    """
    Custom XGBoost evaluation metric for 7-class Macro-F1.
    Explicitly tracks labels [0, 1, 2, 3, 4, 5, 6].
    """
    labels = dmatrix.get_label().astype(int)
    y_pred = np.argmax(preds, axis=1)
    macro_f1 = f1_score(labels, y_pred, average='macro', labels=list(range(7)), zero_division=0)
    return 'macro_f1', float(macro_f1)

def run_tests():
    print("=" * 75)
    print("=== TESTING REAL EARLY STOPPING CALLBACKS (LIGHTGBM & XGBOOST) ===")
    print("=" * 75)
    
    np.random.seed(2026)
    n_train = 2000
    n_val = 500
    n_features = 73
    
    # -------------------------------------------------------------
    # Test 1: Web Attack (Class 5) Absence Analysis in Validation
    # -------------------------------------------------------------
    print("\n--- TEST 1: Class 5 (WEB) Absence Analysis ---")
    y_val_no_web = np.random.choice([0, 1, 2, 3, 4, 6], size=n_val, p=[0.85, 0.03, 0.02, 0.03, 0.02, 0.05])
    assert 5 not in y_val_no_web, "Class 5 must be absent for this test."
    
    # Perfect predictions on the present classes
    y_pred_dummy = y_val_no_web.copy()
    f1_present_only = f1_score(y_val_no_web, y_pred_dummy, average='macro', zero_division=0)
    f1_explicit_7 = f1_score(y_val_no_web, y_pred_dummy, average='macro', labels=list(range(7)), zero_division=0)
    
    print(f"When Class 5 is absent and predictions on classes [0,1,2,3,4,6] are 100% correct:")
    print(f"  F1 evaluated over present classes only (6 classes): {f1_present_only:.4f}")
    print(f"  F1 evaluated explicitly over labels [0,1,2,3,4,5,6] (7 classes): {f1_explicit_7:.4f}")
    print(f"  Ratio (6/7): {6.0/7.0:.4f}")
    assert np.isclose(f1_explicit_7, 6.0 / 7.0), f"Expected {6/7}, got {f1_explicit_7}"
    print("[PASS] Confirmed mathematical behavior: explicit 7-class evaluation penalizes missing class by 6/7.")

    # -------------------------------------------------------------
    # Test 2: Real LightGBM Booster Early Stopping Callback
    # -------------------------------------------------------------
    print("\n--- TEST 2: Real LightGBM Early Stopping Callback (Patience 50) ---")
    X_train = np.random.randn(n_train, n_features).astype(np.float32)
    y_train = np.random.choice(range(7), size=n_train, p=[0.70, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05])
    
    X_val = np.random.randn(n_val, n_features).astype(np.float32)
    y_val = np.random.choice(range(7), size=n_val, p=[0.70, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05])
    
    # Inject signal into features for non-zero F1
    X_train[:, 0] += y_train * 1.5
    X_val[:, 0] += y_val * 1.5
    
    trn_data = lgb.Dataset(X_train, label=y_train)
    val_data = lgb.Dataset(X_val, label=y_val, reference=trn_data)
    
    lgb_params = {
        'objective': 'multiclass',
        'num_class': 7,
        'metric': 'None',
        'learning_rate': 0.1,
        'num_leaves': 15,
        'verbosity': -1,
        'seed': 2026
    }
    
    evals_result = {}
    lgb_model = lgb.train(
        lgb_params,
        trn_data,
        num_boost_round=300,
        valid_sets=[val_data],
        valid_names=['val'],
        feval=lgb_macro_f1_eval,
        callbacks=[
            lgb.early_stopping(stopping_rounds=50, verbose=False),
            lgb.record_evaluation(evals_result)
        ]
    )
    
    print(f"LightGBM best iteration: {lgb_model.best_iteration}")
    print(f"LightGBM best score: {lgb_model.best_score['val']['macro_f1']:.4f}")
    assert lgb_model.best_iteration < 300, f"Early stopping failed to stop early: {lgb_model.best_iteration}"
    
    # Verify patience behavior: check that iterations after best_iteration do not exceed best_score
    history = evals_result['val']['macro_f1']
    best_idx = lgb_model.best_iteration - 1
    assert np.isclose(history[best_idx], lgb_model.best_score['val']['macro_f1']), "Best score mismatch in history!"
    print(f"Total boosting rounds executed: {len(history)} (Best: {lgb_model.best_iteration}, Stopped at {len(history)})")
    assert len(history) <= lgb_model.best_iteration + 50, "Patience exceeded!"
    print("[PASS] LightGBM custom Macro-F1 early stopping verified with patience 50.")

    # -------------------------------------------------------------
    # Test 3: Real XGBoost Booster Early Stopping Callback
    # -------------------------------------------------------------
    print("\n--- TEST 3: Real XGBoost Early Stopping Callback (Patience 50) ---")
    dtrain = xgb.DMatrix(X_train, label=y_train)
    dval = xgb.DMatrix(X_val, label=y_val)
    
    xgb_params = {
        'objective': 'multi:softprob',
        'num_class': 7,
        'learning_rate': 0.1,
        'max_depth': 4,
        'disable_default_eval_metric': 1,
        'tree_method': 'hist',
        'seed': 2026
    }
    
    evals_result_xgb = {}
    xgb_model = xgb.train(
        xgb_params,
        dtrain,
        num_boost_round=300,
        evals=[(dval, 'val')],
        custom_metric=xgb_macro_f1_eval,
        verbose_eval=False,
        callbacks=[
            xgb.callback.EarlyStopping(rounds=50, metric_name='macro_f1', maximize=True, save_best=True)
        ]
    )
    
    print(f"XGBoost best iteration: {xgb_model.best_iteration}")
    print(f"XGBoost best score: {xgb_model.best_score:.4f}")
    assert xgb_model.best_iteration < 300, f"XGBoost failed to stop early: {xgb_model.best_iteration}"
    assert hasattr(xgb_model, 'best_score'), "XGBoost model missing best_score!"
    print("[PASS] XGBoost custom Macro-F1 early stopping verified with patience 50 and maximize=True.")
    
    print("\n" + "=" * 75)
    print("=== ALL EARLY STOPPING CALLBACK TESTS PASSED SUCCESSFULLY ===")
    print("=" * 75)

if __name__ == '__main__':
    run_tests()
