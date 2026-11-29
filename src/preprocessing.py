"""
Data Preprocessing Pipeline.
Dissertation: Per-Attack-Type False-Alarm Budgets by Split-Conformal Calibration
              for Flow-Based Network Intrusion Detection

Authority:
  - Methodology Report v2 (Section 10: Dataset Compatibility and Label Harmonisation)
  - Preprocessing and leakage controls:
      * Label harmonisation rule-based and global
      * Exact-duplicate removal on the whole corpus before splitting (logged)
      * Degenerate feature drops (duplicate Fwd Header Length, stuck TCP flags)
      * Socket identifiers (Flow ID, IPs, Timestamp) excluded from model features
      * Missing and infinite values replaced by medians fitted on TRAINING data only
      * Tree models receive unscaled data; MLP receives StandardScaler fitted on train only.
"""

from dataclasses import dataclass
import json
import logging
import os
from typing import Dict, List, Optional, Set, Tuple
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler

from src.label_mapping import map_raw_label
from src.feature_validation import IDENTIFIER_COLUMNS, EXPLICIT_DROP_COLUMNS

logger = logging.getLogger(__name__)


@dataclass
class PreprocessingFittedArtifacts:
    feature_columns: List[str]
    medians: Dict[str, float]
    scaler_mean: Optional[Dict[str, float]]
    scaler_scale: Optional[Dict[str, float]]
    dropped_columns: List[str]
    duplicate_rows_removed: int


class DataPreprocessor:
    def __init__(self, dataset_name: str):
        self.dataset_name = dataset_name
        self.fitted_artifacts: Optional[PreprocessingFittedArtifacts] = None

    def clean_corpus_duplicates(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, int]:
        """Removes exact duplicate rows across the whole corpus before splitting."""
        init_len = len(df)
        df_clean = df.drop_duplicates()
        dups_removed = init_len - len(df_clean)
        logger.info(f"Removed {dups_removed} exact duplicates from corpus ({init_len} -> {len(df_clean)}).")
        return df_clean, dups_removed

    def fit_train_imputers(
        self,
        df_train: pd.DataFrame,
        label_col: str = "Label",
        timestamp_col: str = "Timestamp"
    ) -> PreprocessingFittedArtifacts:
        """
        Fits medians and scalers strictly on the training partition only.
        Prevents test or calibration statistic leakage.
        """
        # Determine features to drop
        cols_to_drop = set(IDENTIFIER_COLUMNS).union(EXPLICIT_DROP_COLUMNS)
        cols_to_drop.add(label_col)
        cols_to_drop.add(timestamp_col)
        cols_to_drop.add("session_id")
        cols_to_drop.add("session_start_time")

        feature_cols = [c for c in df_train.columns if c not in cols_to_drop]

        # Fit medians for missing and infinite values on train numeric features
        medians: Dict[str, float] = {}
        for col in feature_cols:
            if np.issubdtype(df_train[col].dtype, np.number):
                series = df_train[col].replace([np.inf, -np.inf], np.nan)
                med = float(series.median())
                if np.isnan(med):
                    med = 0.0
                medians[col] = med

        # Fit optional scaler for MLP
        scaler = StandardScaler()
        X_train_num = df_train[list(medians.keys())].replace([np.inf, -np.inf], np.nan).fillna(medians)
        scaler.fit(X_train_num)

        scaler_mean = {col: float(m) for col, m in zip(medians.keys(), scaler.mean_)}
        scaler_scale = {col: float(s) for col, s in zip(medians.keys(), scaler.scale_)}

        self.fitted_artifacts = PreprocessingFittedArtifacts(
            feature_columns=feature_cols,
            medians=medians,
            scaler_mean=scaler_mean,
            scaler_scale=scaler_scale,
            dropped_columns=list(cols_to_drop),
            duplicate_rows_removed=0
        )
        return self.fitted_artifacts

    def transform_partition(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Transforms any partition (train, val, cal, test) using pre-fitted training statistics.
        """
        if self.fitted_artifacts is None:
            raise RuntimeError("Preprocessor must be fitted on training partition before transform.")

        df_out = df.copy()
        # Impute numeric features using training medians
        for col, med in self.fitted_artifacts.medians.items():
            if col in df_out.columns:
                df_out[col] = df_out[col].replace([np.inf, -np.inf], np.nan).fillna(med).astype(np.float32)

        return df_out[self.fitted_artifacts.feature_columns]
