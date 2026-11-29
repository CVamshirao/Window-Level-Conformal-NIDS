"""
=============================================================================
DEPRECATION NOTICE: HISTORICAL PHASE 1 TRAINING SCRIPT ONLY
=============================================================================
This module represents the historical Phase 1 baseline training pipeline.
It has been SUPERSEDED for Phase 2 Stage 3 primary model training by:
  - notebooks/Phase2_Stage3_Primary_Training.ipynb (Cell 6)
  - configs/hyperparameters_phase2_frozen.json
Key differences in Phase 2 Stage 3:
  - Tree architecture: max_depth=10 (replaces max_depth=8).
  - Loss formulation: unweighted empirical softprob (replaces compute_sample_weight("balanced")).
  - Early stopping: custom validation Macro-F1 with patience=50 and disable_default_eval_metric=1 (replaces mlogloss).
  - Port features: strictly excluded from 73-feature schema (Destination Port handling dropped).
HISTORICAL IMPLEMENTATION PRESERVED BELOW FOR AUDIT TRACEABILITY.
=============================================================================

From-Scratch XGBoost Classifier Training Module.
Dissertation: Per-Attack-Type False-Alarm Budgets by Split-Conformal Calibration
              for Flow-Based Network Intrusion Detection

Authority:
  - Methodology Report v2 (Section 11, Table 10; Section 12, 27.2)
  - Supports CUDA GPU acceleration ('device': 'cuda') when run on Google Colab GPU runtime.
"""

import json
import logging
import os
import time
from typing import Any, Dict, List, Optional
import numpy as np
import pandas as pd
from sklearn.utils.class_weight import compute_sample_weight
import xgboost as xgb

logger = logging.getLogger(__name__)


def train_xgboost_from_scratch(
    X_train: pd.DataFrame,
    y_train: np.ndarray,
    X_val: pd.DataFrame,
    y_val: np.ndarray,
    class_names: List[str],
    config_dict: Optional[Dict[str, Any]] = None,
    output_dir: str = "results/models/xgboost"
) -> Dict[str, Any]:
    """
    Trains XGBoost multiclass model from scratch per Table 10 specifications.
    Utilizes CUDA GPU acceleration when available in Google Colab.
    """
    os.makedirs(output_dir, exist_ok=True)
    num_classes = len(class_names)
    random_seed = config_dict.get("random_seed", 42) if config_dict else 42

    # Check CUDA device availability
    device = "cpu"
    try:
        import torch
        if torch.cuda.is_available():
            device = "cuda"
    except Exception:
        pass

    params = {
        "objective": "multi:softprob",
        "num_class": num_classes,
        "eval_metric": "mlogloss",
        "tree_method": "hist",
        "device": device,
        "max_depth": 8,
        "learning_rate": 0.1,
        "min_child_weight": 5,
        "subsample": 0.9,
        "colsample_bytree": 0.9,
        "random_state": random_seed
    }

    # Balanced sample weights
    sample_weights_train = compute_sample_weight("balanced", y_train)

    # Cast integer port
    X_tr = X_train.copy()
    X_v = X_val.copy()
    if "Destination Port" in X_tr.columns:
        X_tr["Destination Port"] = X_tr["Destination Port"].astype(np.int32)
        X_v["Destination Port"] = X_v["Destination Port"].astype(np.int32)

    dtrain = xgb.DMatrix(X_tr, label=y_train, weight=sample_weights_train)
    dval = xgb.DMatrix(X_v, label=y_val)

    logger.info(f"Training XGBoost from scratch on device: {device}...")
    t0 = time.time()
    evals = [(dval, "val")]
    model = xgb.train(
        params,
        dtrain,
        num_boost_round=1000,
        evals=evals,
        early_stopping_rounds=50,
        verbose_eval=False
    )
    t_elapsed = time.time() - t0
    logger.info(f"XGBoost trained in {t_elapsed:.2f}s across {model.best_iteration} rounds.")

    model_path = os.path.join(output_dir, "model_xgboost.json")
    model.save_model(model_path)

    config_echo = {
        "model": "XGBoost",
        "device": device,
        "num_classes": num_classes,
        "class_names": class_names,
        "best_iteration": model.best_iteration,
        "train_time_sec": round(t_elapsed, 3),
        "random_seed": random_seed,
        "params": params
    }
    with open(os.path.join(output_dir, "config_echo.json"), "w", encoding="utf-8") as f:
        json.dump(config_echo, f, indent=2)

    return {
        "model": model,
        "model_path": model_path,
        "config_echo": config_echo
    }
