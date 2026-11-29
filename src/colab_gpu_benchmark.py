"""
Model Training and GPU Acceleration Benchmark Pilot.
Dissertation: Per-Attack-Type False-Alarm Budgets by Split-Conformal Calibration
              for Flow-Based Network Intrusion Detection

Authority:
  - Phase 1 Specification (Section 6A.B, 6A.C: GPU acceleration benchmarks on controlled pilot)
"""

from dataclasses import dataclass, asdict
import json
import logging
import os
import time
from typing import Any, Dict, List, Optional
import numpy as np
import psutil

logger = logging.getLogger(__name__)


@dataclass
class ModelBenchmarkResult:
    model_name: str
    device_used: str
    num_samples: int
    num_features: int
    train_time_sec: float
    predict_time_sec: float
    peak_ram_mb: float
    peak_vram_mb: Optional[float]
    score_interface_valid: bool
    status: str


def run_model_pilot_benchmark(
    n_samples: int = 50000,
    n_features: int = 40,
    n_classes: int = 6,
    random_seed: int = 42,
    output_path: str = "logs/colab_benchmark_results.json"
) -> Dict[str, Any]:
    """
    Executes a controlled pilot benchmark across the 3 core models:
      1. XGBoost (evaluates GPU device='cuda' if available, else CPU hist)
      2. LightGBM (multi-threaded CPU hist)
      3. Random Forest (scikit-learn CPU parallel n_jobs=-1, discrete probability grid check)
    """
    logger.info(f"Generating synthetic pilot dataset: {n_samples} samples, {n_features} features, {n_classes} classes.")
    np.random.seed(random_seed)
    X = np.random.randn(n_samples, n_features).astype(np.float32)
    y = np.random.randint(0, n_classes, size=n_samples).astype(np.int32)

    split = int(n_samples * 0.8)
    X_train, X_val = X[:split], X[split:]
    y_train, y_val = y[:split], y[split:]

    benchmarks: Dict[str, ModelBenchmarkResult] = {}
    proc = psutil.Process()

    # Detect CUDA availability
    cuda_available = False
    try:
        import torch
        cuda_available = torch.cuda.is_available()
    except Exception:
        pass

    # 1. XGBoost Benchmark
    try:
        import xgboost as xgb
        logger.info("Benchmarking XGBoost...")
        device = "cuda" if cuda_available else "cpu"
        xgb_params = {
            "objective": "multi:softprob",
            "num_class": n_classes,
            "tree_method": "hist",
            "device": device,
            "max_depth": 8,
            "learning_rate": 0.1,
            "random_state": random_seed
        }
        t0 = time.time()
        ram_before = proc.memory_info().rss / (1024**2)
        dtrain = xgb.DMatrix(X_train, label=y_train)
        dval = xgb.DMatrix(X_val, label=y_val)
        model_xgb = xgb.train(xgb_params, dtrain, num_boost_round=50)
        t_train_xgb = time.time() - t0

        t0_pred = time.time()
        preds_xgb = model_xgb.predict(dval)
        t_pred_xgb = time.time() - t0_pred
        ram_peak = (proc.memory_info().rss / (1024**2)) - ram_before

        valid_scores = (
            preds_xgb.shape == (len(X_val), n_classes) and
            np.allclose(np.sum(preds_xgb, axis=1), 1.0, atol=1e-5)
        )

        benchmarks["xgboost"] = ModelBenchmarkResult(
            model_name="XGBoost",
            device_used=f"hist ({device})",
            num_samples=n_samples,
            num_features=n_features,
            train_time_sec=round(t_train_xgb, 3),
            predict_time_sec=round(t_pred_xgb, 3),
            peak_ram_mb=round(max(0.0, ram_peak), 2),
            peak_vram_mb=None,
            score_interface_valid=valid_scores,
            status="PASSED"
        )
    except Exception as e:
        logger.error(f"XGBoost benchmark failed: {e}")
        benchmarks["xgboost"] = ModelBenchmarkResult(
            model_name="XGBoost", device_used="unknown", num_samples=n_samples, num_features=n_features,
            train_time_sec=0.0, predict_time_sec=0.0, peak_ram_mb=0.0, peak_vram_mb=None,
            score_interface_valid=False, status=f"FAILED: {e}"
        )

    # 2. LightGBM Benchmark
    try:
        import lightgbm as lgb
        logger.info("Benchmarking LightGBM...")
        lgb_params = {
            "objective": "multiclass",
            "num_class": n_classes,
            "num_leaves": 64,
            "learning_rate": 0.1,
            "random_state": random_seed,
            "verbose": -1,
            "n_jobs": -1
        }
        t0 = time.time()
        ram_before = proc.memory_info().rss / (1024**2)
        train_data = lgb.Dataset(X_train, label=y_train)
        model_lgb = lgb.train(lgb_params, train_data, num_boost_round=50)
        t_train_lgb = time.time() - t0

        t0_pred = time.time()
        preds_lgb = model_lgb.predict(X_val)
        t_pred_lgb = time.time() - t0_pred
        ram_peak = (proc.memory_info().rss / (1024**2)) - ram_before

        valid_scores = (
            preds_lgb.shape == (len(X_val), n_classes) and
            np.allclose(np.sum(preds_lgb, axis=1), 1.0, atol=1e-5)
        )

        benchmarks["lightgbm"] = ModelBenchmarkResult(
            model_name="LightGBM",
            device_used="CPU (multi-threaded hist)",
            num_samples=n_samples,
            num_features=n_features,
            train_time_sec=round(t_train_lgb, 3),
            predict_time_sec=round(t_pred_lgb, 3),
            peak_ram_mb=round(max(0.0, ram_peak), 2),
            peak_vram_mb=None,
            score_interface_valid=valid_scores,
            status="PASSED"
        )
    except Exception as e:
        logger.error(f"LightGBM benchmark failed: {e}")
        benchmarks["lightgbm"] = ModelBenchmarkResult(
            model_name="LightGBM", device_used="unknown", num_samples=n_samples, num_features=n_features,
            train_time_sec=0.0, predict_time_sec=0.0, peak_ram_mb=0.0, peak_vram_mb=None,
            score_interface_valid=False, status=f"FAILED: {e}"
        )

    # 3. Random Forest Benchmark
    try:
        from sklearn.ensemble import RandomForestClassifier
        logger.info("Benchmarking Random Forest...")
        t0 = time.time()
        ram_before = proc.memory_info().rss / (1024**2)
        # Using 50 trees for pilot benchmark (200 in full experiment)
        rf = RandomForestClassifier(
            n_estimators=50,
            max_depth=24,
            min_samples_leaf=10,
            max_features="sqrt",
            n_jobs=-1,
            random_state=random_seed
        )
        rf.fit(X_train, y_train)
        t_train_rf = time.time() - t0

        t0_pred = time.time()
        preds_rf = rf.predict_proba(X_val)
        t_pred_rf = time.time() - t0_pred
        ram_peak = (proc.memory_info().rss / (1024**2)) - ram_before

        # Verify discrete vote grid structure: votes must be integer multiples of 1/n_trees
        is_discrete = bool(np.all(np.isclose(preds_rf * 50, np.round(preds_rf * 50), atol=1e-5)))

        benchmarks["random_forest"] = ModelBenchmarkResult(
            model_name="Random Forest",
            device_used="CPU (parallel n_jobs=-1)",
            num_samples=n_samples,
            num_features=n_features,
            train_time_sec=round(t_train_rf, 3),
            predict_time_sec=round(t_pred_rf, 3),
            peak_ram_mb=round(max(0.0, ram_peak), 2),
            peak_vram_mb=None,
            score_interface_valid=is_discrete,
            status="PASSED (Tied vote grid verified)"
        )
    except Exception as e:
        logger.error(f"Random Forest benchmark failed: {e}")
        benchmarks["random_forest"] = ModelBenchmarkResult(
            model_name="Random Forest", device_used="unknown", num_samples=n_samples, num_features=n_features,
            train_time_sec=0.0, predict_time_sec=0.0, peak_ram_mb=0.0, peak_vram_mb=None,
            score_interface_valid=False, status=f"FAILED: {e}"
        )

    output = {
        "pilot_samples": n_samples,
        "pilot_features": n_features,
        "cuda_available": cuda_available,
        "benchmarks": {k: asdict(v) for k, v in benchmarks.items()}
    }

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)

    logger.info(f"Model pilot benchmark written to {output_path}")
    return output


if __name__ == "__main__":
    res = run_model_pilot_benchmark(n_samples=5000, n_features=20)
    print("Benchmark completed:", res)
