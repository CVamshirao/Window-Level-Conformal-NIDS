"""
=============================================================================
DEPRECATION NOTICE: HISTORICAL PHASE 1 TRAINING SCRIPT ONLY
=============================================================================
This module represents the historical Phase 1 baseline training pipeline.
It has been SUPERSEDED for Phase 2 Stage 3 primary model training by:
  - notebooks/Phase2_Stage3_Primary_Training.ipynb (Cell 6)
  - configs/hyperparameters_phase2_frozen.json
Key differences in Phase 2 Stage 3:
  - Loss formulation: unweighted empirical cross-entropy (replaces class_weight="balanced").
  - Early stopping: custom validation Macro-F1 across 7 classes with patience=50 (replaces multi_logloss).
  - Port features: strictly excluded from 73-feature schema (Destination Port categorical dropped).
HISTORICAL IMPLEMENTATION PRESERVED BELOW FOR AUDIT TRACEABILITY.
=============================================================================

From-Scratch LightGBM Classifier Training Module.
Dissertation: Per-Attack-Type False-Alarm Budgets by Split-Conformal Calibration
              for Flow-Based Network Intrusion Detection

Authority:
  - Methodology Report v2 (Section 11, Table 10; Section 12, 27.2)
  - Train from scratch only: No pretrained weights, embeddings, or foundation models permitted.
"""

from dataclasses import dataclass, asdict
import hashlib
import json
import logging
import os
import time
from typing import Any, Dict, List, Optional, Tuple
import lightgbm as lgb
import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)


def train_lightgbm_from_scratch(
    X_train: pd.DataFrame,
    y_train: np.ndarray,
    X_val: pd.DataFrame,
    y_val: np.ndarray,
    class_names: List[str],
    config_dict: Optional[Dict[str, Any]] = None,
    output_dir: str = "results/models/lightgbm"
) -> Dict[str, Any]:
    """
    Trains LightGBM multiclass model from scratch per Table 10 specifications.
    Early stopping driven strictly by validation block.
    """
    os.makedirs(output_dir, exist_ok=True)
    num_classes = len(class_names)
    random_seed = config_dict.get("random_seed", 42) if config_dict else 42

    params = {
        "objective": "multiclass",
        "num_class": num_classes,
        "metric": "multi_logloss",
        "num_leaves": 64,
        "learning_rate": 0.1,
        "min_child_samples": 50,
        "feature_fraction": 0.9,
        "bagging_fraction": 0.9,
        "bagging_freq": 1,
        "class_weight": "balanced",
        "random_state": random_seed,
        "verbose": -1,
        "n_jobs": -1
    }

    categorical_features = []
    if "Destination Port" in X_train.columns:
        categorical_features.append("Destination Port")

    train_data = lgb.Dataset(X_train, label=y_train, categorical_feature=categorical_features, free_raw_data=False)
    val_data = lgb.Dataset(X_val, label=y_val, reference=train_data, free_raw_data=False)

    logger.info("Training LightGBM from scratch...")
    t0 = time.time()
    callbacks = [
        lgb.early_stopping(stopping_rounds=50, verbose=False),
        lgb.log_evaluation(period=0)
    ]
    model = lgb.train(
        params,
        train_data,
        num_boost_round=1000,
        valid_sets=[val_data],
        callbacks=callbacks
    )
    t_elapsed = time.time() - t0
    logger.info(f"LightGBM trained in {t_elapsed:.2f}s across {model.best_iteration} rounds.")

    model_path = os.path.join(output_dir, "model_lightgbm.txt")
    model.save_model(model_path)

    config_echo = {
        "model": "LightGBM",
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
