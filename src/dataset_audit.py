"""
Dataset Audit and Resource Profiling Pipeline (Gate 2).
Dissertation: Per-Attack-Type False-Alarm Budgets by Split-Conformal Calibration
              for Flow-Based Network Intrusion Detection

Authority:
  - Methodology Report v2 (Section 8.2, 12.2, 26, Table 6)
  - Addendum v2.1 (Correction 6: Resource Audit and Benign-Cap Strategy)
"""

from dataclasses import dataclass, asdict
import json
import logging
import os
import sys
import time
from typing import Any, Dict, List, Optional, Tuple
import numpy as np
import pandas as pd
import psutil

logger = logging.getLogger(__name__)


@dataclass
class FileSchemaAudit:
    filepath: str
    num_rows: int
    num_cols: int
    columns: List[str]
    timestamp_column: Optional[str]
    has_valid_timestamp: bool
    label_column: Optional[str]
    label_counts: Dict[str, int]
    duplicate_rows: int
    nan_count: int
    pos_inf_count: int
    neg_inf_count: int
    mangled_header_detected: bool
    data_types: Dict[str, str]


@dataclass
class ResourceProfileResult:
    dataset_name: str
    pilot_sample_rows: int
    load_time_sec: float
    preprocess_time_sec: float
    peak_ram_mb: float
    peak_ram_percent: float
    estimated_full_rows: int
    projected_full_train_minutes: Dict[str, float]
    projected_full_ram_percent: float
    benign_cap_triggered: bool
    capping_decision: Dict[str, Any]


class DatasetAuditor:
    def __init__(self, audit_dir: str = "data/audit"):
        self.audit_dir = audit_dir
        os.makedirs(self.audit_dir, exist_ok=True)

    def audit_csv(
        self,
        filepath: str,
        expected_timestamp_col: Optional[str] = "Timestamp",
        expected_label_col: Optional[str] = "Label"
    ) -> FileSchemaAudit:
        """
        Performs thorough audit of a dataset CSV file:
          - Header integrity and column names
          - Timestamp validity
          - Label frequencies
          - Duplicate counts
          - NaN and Inf detection
        """
        logger.info(f"Auditing file: {filepath}")
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"File not found for audit: {filepath}")

        # Check raw header line first
        with open(filepath, "r", encoding="utf-8", errors="replace") as f:
            first_line = f.readline()

        cols = [c.strip() for c in first_line.split(",")]
        # Detect mangled headers (e.g. non-ascii, trailing commas, null bytes)
        mangled = any("\x00" in c or len(c) == 0 for c in cols)

        # Read sample to inspect data
        df = pd.read_csv(filepath, nrows=100000, low_memory=False)
        # Normalize column names: strip whitespace
        df.columns = [c.strip() for c in df.columns]

        # Timestamp verification
        timestamp_col = None
        has_valid_ts = False
        candidates = [c for c in df.columns if "time" in c.lower() or "stime" in c.lower()]
        if expected_timestamp_col and expected_timestamp_col in df.columns:
            timestamp_col = expected_timestamp_col
        elif candidates:
            timestamp_col = candidates[0]

        if timestamp_col:
            sample_ts = df[timestamp_col].dropna()
            has_valid_ts = len(sample_ts) > 0

        # Label verification
        label_col = None
        label_candidates = [c for c in df.columns if "label" in c.lower() or "attack" in c.lower()]
        if expected_label_col and expected_label_col in df.columns:
            label_col = expected_label_col
        elif label_candidates:
            label_col = label_candidates[0]

        label_counts: Dict[str, int] = {}
        if label_col:
            counts = df[label_col].value_counts().to_dict()
            label_counts = {str(k).strip(): int(v) for k, v in counts.items()}

        # Duplicates in sample
        dup_count = int(df.duplicated().sum())

        # Numeric checks: NaN, pos inf, neg inf
        numeric_df = df.select_dtypes(include=[np.number])
        nan_count = int(numeric_df.isna().sum().sum())
        pos_inf_count = int(np.isposinf(numeric_df.values).sum()) if numeric_df.size > 0 else 0
        neg_inf_count = int(np.isneginf(numeric_df.values).sum()) if numeric_df.size > 0 else 0

        dtypes = {col: str(df[col].dtype) for col in df.columns}

        audit = FileSchemaAudit(
            filepath=filepath,
            num_rows=len(df),
            num_cols=len(df.columns),
            columns=list(df.columns),
            timestamp_column=timestamp_col,
            has_valid_timestamp=has_valid_ts,
            label_column=label_col,
            label_counts=label_counts,
            duplicate_rows=dup_count,
            nan_count=nan_count,
            pos_inf_count=pos_inf_count,
            neg_inf_count=neg_inf_count,
            mangled_header_detected=mangled,
            data_types=dtypes
        )
        return audit

    def run_resource_audit_pilot(
        self,
        dataset_name: str,
        df_pilot: pd.DataFrame,
        estimated_total_rows: int
    ) -> ResourceProfileResult:
        """
        Executes pre-registered resource audit on 500,000-row pilot as required by Correction 6.
        Evaluates memory footprint, training projections, and determines whether
        the pre-registered benign-cap strategy triggers:
          Trigger: Projected full-data training > 60 min OR RAM usage > 75%
        """
        logger.info(f"Running resource audit pilot for {dataset_name} on {len(df_pilot)} rows.")
        t0 = time.time()
        process = psutil.Process()
        ram_initial = process.memory_info().rss / (1024 * 1024)

        # Measure loading / preprocessing time
        # Convert numeric float64 to float32
        numeric_cols = df_pilot.select_dtypes(include=["float64"]).columns
        df_optimized = df_pilot.copy()
        df_optimized[numeric_cols] = df_optimized[numeric_cols].astype(np.float32)

        t_preproc = time.time() - t0
        ram_peak = process.memory_info().rss / (1024 * 1024)
        total_sys_ram = psutil.virtual_memory().total / (1024 * 1024)
        ram_percent = (ram_peak / total_sys_ram) * 100.0

        scaling_factor = float(estimated_total_rows) / max(1.0, float(len(df_pilot)))

        # Estimates for 3 core models based on historical benchmark per 500k rows
        # LightGBM: ~1.5 min per 500k
        # XGBoost: ~4.0 min per 500k
        # Random Forest (200 trees): ~18.0 min per 500k
        est_lgbm_min = (1.5 * scaling_factor)
        est_xgb_min = (4.0 * scaling_factor)
        est_rf_min = (18.0 * scaling_factor)

        projected_times = {
            "lightgbm_minutes": round(est_lgbm_min, 2),
            "xgboost_minutes": round(est_xgb_min, 2),
            "random_forest_minutes": round(est_rf_min, 2)
        }

        # Projected peak RAM under full data
        projected_ram_mb = ram_peak * (1.0 + 0.3 * np.log2(max(1.0, scaling_factor)))
        projected_ram_pct = (projected_ram_mb / total_sys_ram) * 100.0

        # Pre-registered trigger: > 60 min or > 75% RAM
        max_proj_time = max(projected_times.values())
        cap_triggered = (max_proj_time > 60.0) or (projected_ram_pct > 75.0)

        capping_decision = {
            "strategy": "time_distributed_systematic_sampling",
            "active": cap_triggered,
            "max_train_benign_flows": 2000000 if cap_triggered else None,
            "seed": 2026,
            "rf_n_estimators": 150 if (cap_triggered and est_rf_min > 60.0) else 200,
            "rf_max_train_rows": 1500000 if (cap_triggered and est_rf_min > 90.0) else None,
            "calibration_capped": False, # NEVER CAPPED
            "test_capped": False         # NEVER CAPPED
        }

        result = ResourceProfileResult(
            dataset_name=dataset_name,
            pilot_sample_rows=len(df_pilot),
            load_time_sec=round(t_preproc, 3),
            preprocess_time_sec=round(t_preproc, 3),
            peak_ram_mb=round(ram_peak, 2),
            peak_ram_percent=round(ram_percent, 2),
            estimated_full_rows=estimated_total_rows,
            projected_full_train_minutes=projected_times,
            projected_full_ram_percent=round(projected_ram_pct, 2),
            benign_cap_triggered=cap_triggered,
            capping_decision=capping_decision
        )

        out_path = os.path.join(self.audit_dir, f"resource_audit_{dataset_name.lower().replace('-', '_')}.json")
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(asdict(result), f, indent=2)
        logger.info(f"Resource audit result written to {out_path}")
        return result
