"""
=============================================================================
DEPRECATION NOTICE: HISTORICAL PHASE 1 TRAINING SCRIPT ONLY
=============================================================================
This module represents the historical Phase 1 baseline training pipeline.
It has been SUPERSEDED for Phase 2 Stage 3 primary model training by:
  - notebooks/Phase2_Stage3_Primary_Training.ipynb (Cell 6)
  - configs/hyperparameters_phase2_frozen.json
Key differences in Phase 2 Stage 3:
  - Estimator count: 300 unpruned trees (replaces n_estimators=200, max_depth=24).
  - Loss formulation: unweighted empirical Gini criterion (replaces class_weight="balanced_subsample").
  - Hardware policy: RAM safety gate enforcing available host RAM >= 18.0 GB.
  - Port features: strictly excluded from 73-feature schema (Destination Port handling dropped).
HISTORICAL IMPLEMENTATION PRESERVED BELOW FOR AUDIT TRACEABILITY.
=============================================================================

From-Scratch Random Forest Classifier Training Module.
Dissertation: Per-Attack-Type False-Alarm Budgets by Split-Conformal Calibration
              for Flow-Based Network Intrusion Detection

Authority:
  - Methodology Report v2 (Section 11, Table 10; Section 12, 27.2)
  - Addendum v2.1 (Correction 7: RF probabilities live on coarse 1/n_trees grid;
    RF MUST ALWAYS route through the exact tie-safe p-value path; shortcut strictly refused).
"""

import json
import logging
import os
import time
from typing import Any, Dict, List, Optional
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier

logger = logging.getLogger(__name__)


def train_random_forest_from_scratch(
    X_train: pd.DataFrame,
    y_train: np.ndarray,
    class_names: List[str],
    n_estimators: int = 200,
    config_dict: Optional[Dict[str, Any]] = None,
    output_dir: str = "results/models/random_forest"
) -> Dict[str, Any]:
    """
    Trains Random Forest classifier from scratch per Table 10 specifications.
    Uses multi-threaded CPU parallel execution (n_jobs=-1).
    """
    os.makedirs(output_dir, exist_ok=True)
    num_classes = len(class_names)
    random_seed = config_dict.get("random_seed", 42) if config_dict else 42

    rf = RandomForestClassifier(
        n_estimators=n_estimators,
        max_depth=24,
        min_samples_leaf=10,
        max_features="sqrt",
        class_weight="balanced_subsample",
        n_jobs=-1,
        random_state=random_seed
    )

    X_tr = X_train.copy()
    if "Destination Port" in X_tr.columns:
        X_tr["Destination Port"] = X_tr["Destination Port"].astype(np.int32)

    logger.info(f"Training Random Forest from scratch with {n_estimators} trees...")
    t0 = time.time()
    rf.fit(X_tr, y_train)
    t_elapsed = time.time() - t0
    logger.info(f"Random Forest trained in {t_elapsed:.2f}s.")

    model_path = os.path.join(output_dir, "model_random_forest.joblib")
    joblib.dump(rf, model_path)

    config_echo = {
        "model": "Random Forest",
        "n_estimators": n_estimators,
        "max_depth": 24,
        "coarse_grid_step": round(1.0 / float(n_estimators), 5),
        "conformal_alert_path": "EXACT_P_VALUE_ONLY (Shortcut Refused by Correction 7)",
        "num_classes": num_classes,
        "class_names": class_names,
        "train_time_sec": round(t_elapsed, 3),
        "random_seed": random_seed
    }
    with open(os.path.join(output_dir, "config_echo.json"), "w", encoding="utf-8") as f:
        json.dump(config_echo, f, indent=2)

    return {
        "model": rf,
        "model_path": model_path,
        "config_echo": config_echo
    }
