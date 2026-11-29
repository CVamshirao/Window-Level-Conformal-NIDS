"""
Frozen Score Interface and Score Generation Pipeline.
Dissertation: Per-Attack-Type False-Alarm Budgets by Split-Conformal Calibration
              for Flow-Based Network Intrusion Detection

Authority:
  - Methodology Report v2 (Section 12: Training-from-Scratch Strategy, Section 27.2)
  - Scores emitted as float32 N x (1+K) matrices per partition.
  - Rows sum to 1.0 within numerical tolerance.
  - Matrices are SHA-256 hashed and stored alongside thresholds for exact recomputability.
"""

from dataclasses import dataclass
import hashlib
import json
import logging
import os
from typing import Any, Dict, List, Optional
import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)


@dataclass
class ScoreMatrixMetadata:
    partition_name: str
    num_rows: int
    num_classes: int
    class_names: List[str]
    sha256_hash: str
    parquet_path: str


class ScoreMatrixGenerator:
    def __init__(self, output_dir: str = "results/predictions"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    @staticmethod
    def compute_sha256(data: np.ndarray) -> str:
        return hashlib.sha256(data.tobytes()).hexdigest()

    def generate_and_save_scores(
        self,
        model: Any,
        model_type: str,
        X_df: pd.DataFrame,
        partition_name: str,
        class_names: List[str],
        experiment_id: str
    ) -> ScoreMatrixMetadata:
        """
        Emits predicted probability matrix for a partition, validates probability simplex,
        computes SHA-256 hash, and saves as parquet.
        """
        logger.info(f"Generating scores for {experiment_id} on partition '{partition_name}' ({len(X_df)} rows)...")

        if model_type.lower() == "lightgbm":
            raw_scores = model.predict(X_df)
        elif model_type.lower() == "xgboost":
            import xgboost as xgb
            X_in = X_df.copy()
            if "Destination Port" in X_in.columns:
                X_in["Destination Port"] = X_in["Destination Port"].astype(np.int32)
            dmatrix = xgb.DMatrix(X_in)
            raw_scores = model.predict(dmatrix)
        elif model_type.lower() == "random_forest":
            X_in = X_df.copy()
            if "Destination Port" in X_in.columns:
                X_in["Destination Port"] = X_in["Destination Port"].astype(np.int32)
            raw_scores = model.predict_proba(X_in)
        else:
            raise ValueError(f"Unsupported model type: {model_type}")

        scores_f32 = np.asarray(raw_scores, dtype=np.float32)

        # Validate probability simplex: rows sum to 1.0 within tolerance
        row_sums = np.sum(scores_f32, axis=1)
        if not np.allclose(row_sums, 1.0, atol=1e-4):
            raise ValueError(f"Score simplex violation: Rows do not sum to 1.0 (min={row_sums.min()}, max={row_sums.max()})")

        # Save as parquet
        df_scores = pd.DataFrame(scores_f32, columns=class_names)
        filename = f"scores_{experiment_id}_{partition_name}.parquet"
        parquet_path = os.path.join(self.output_dir, filename)
        df_scores.to_parquet(parquet_path, index=False)

        h = self.compute_sha256(scores_f32)
        meta = ScoreMatrixMetadata(
            partition_name=partition_name,
            num_rows=len(scores_f32),
            num_classes=len(class_names),
            class_names=class_names,
            sha256_hash=h,
            parquet_path=parquet_path
        )

        meta_path = os.path.join(self.output_dir, f"scores_{experiment_id}_{partition_name}_meta.json")
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump({
                "partition_name": meta.partition_name,
                "num_rows": meta.num_rows,
                "num_classes": meta.num_classes,
                "class_names": meta.class_names,
                "sha256_hash": meta.sha256_hash,
                "parquet_path": meta.parquet_path
            }, f, indent=2)

        logger.info(f"Scores saved to {parquet_path} (SHA-256: {h[:12]}...)")
        return meta
