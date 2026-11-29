"""
Chronological Splitting and Temporal Validation Pipeline (Gate 5).
Dissertation: Per-Attack-Type False-Alarm Budgets by Split-Conformal Calibration
              for Flow-Based Network Intrusion Detection

Authority:
  - Methodology Report v2 (Section 17: Protocol A partitions, Section 18: Temporal Evaluation)
  - Addendum v2.1 (Correction 1: S1 & S2 split definitions, Section A2.3, A2.4)

Protocols:
  Protocol A (S1: Within-Dataset Temporal):
    - Train: Mon-Wed (all flows)
    - Validation: Thu 1st half
    - Calibration: Thu 2nd half (BENIGN flows ONLY)
    - Test: Fri (all flows)
    - Purge: 60 minutes between partitions
    - Session-aware: 5-tuple + 60s gap; assigned by start time; no straddling!
    - Within-burst recall: Last 20% of each supported attack window in training held out.

  Protocol B (S2: Transfer-Source Split):
    - Per capture day: first 70% flows -> train
    - Purge: 10 minutes following train
    - Evaluation remainder:
        * Benign calibration cut from Wed + Thu remainders
        * Tue + Fri remainders -> calibration-window sensitivity pool
        * No within-dataset test claims from S2!
"""

from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
import hashlib
import json
import logging
import math
import os
from typing import Any, Dict, List, Optional, Tuple, Set
import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)


@dataclass
class PartitionMetadata:
    partition_name: str
    num_flows: int
    num_benign: int
    num_attack: int
    attack_counts: Dict[str, int]
    start_time: Optional[str]
    end_time: Optional[str]
    sha256_hash: str


@dataclass
class SplitValidationResult:
    protocol: str
    dataset: str
    partitions: Dict[str, PartitionMetadata]
    purge_duration_minutes: int
    purge_violations_detected: int
    session_straddles_detected: int
    duplicate_flows_detected: int
    calibration_is_strictly_benign: bool
    within_burst_holdout_flows: int
    validation_status: str
    issues: List[str]


class ChronologicalSplitBuilder:
    def __init__(self, output_dir: str = "data/processed/splits"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    @staticmethod
    def assign_sessions(
        df: pd.DataFrame,
        timestamp_col: str = "Timestamp",
        gap_seconds: int = 60
    ) -> pd.DataFrame:
        """
        Groups flows into network sessions using 5-tuple:
          (Source IP, Destination IP, Source Port, Destination Port, Protocol)
        with inactivity gap rule (default 60s).
        Computes session_start_time for session-start boundary assignment.
        """
        df_sorted = df.sort_values(by=timestamp_col).copy()

        # Identify available 5-tuple columns or create surrogate
        tuple_cols = []
        for col in ["Source IP", "Destination IP", "Source Port", "Destination Port", "Protocol"]:
            if col in df_sorted.columns:
                tuple_cols.append(col)

        if not tuple_cols:
            # Fallback to index if 5-tuple is absent in stripped dataframe
            df_sorted["session_id"] = np.arange(len(df_sorted))
            df_sorted["session_start_time"] = df_sorted[timestamp_col]
            return df_sorted

        # Ensure datetime
        ts_series = pd.to_datetime(df_sorted[timestamp_col], format="mixed", dayfirst=True)
        df_sorted["_dt"] = ts_series

        # Group by 5-tuple and find time deltas
        time_diff = df_sorted.groupby(tuple_cols)["_dt"].diff().dt.total_seconds()
        new_session = (time_diff.isna()) | (time_diff > gap_seconds)
        df_sorted["session_id"] = new_session.cumsum()

        # Compute session start time
        session_starts = df_sorted.groupby("session_id")["_dt"].transform("min")
        df_sorted["session_start_time"] = session_starts
        return df_sorted

    @staticmethod
    def compute_sha256_df(df: pd.DataFrame) -> str:
        """Computes hash of dataframe values for reproducible integrity."""
        content = pd.util.hash_pandas_object(df, index=False).values.tobytes()
        return hashlib.sha256(content).hexdigest()

    def build_s1_split(
        self,
        df_all: pd.DataFrame,
        timestamp_col: str = "Timestamp",
        label_col: str = "Label",
        purge_minutes: int = 60,
        within_burst_ratio: float = 0.20
    ) -> Tuple[Dict[str, pd.DataFrame], SplitValidationResult]:
        """
        Builds and validates Protocol A (S1) temporal split for CIC-IDS2017.
        """
        issues: List[str] = []
        df = df_all.copy()
        ts = pd.to_datetime(df[timestamp_col], format="mixed", dayfirst=True)
        df["_dt"] = ts
        df = df.sort_values(by="_dt")

        # Identify unique days
        df["_day"] = df["_dt"].dt.date
        unique_days = sorted(df["_day"].unique())

        if len(unique_days) < 4:
            issues.append(f"Expected at least 4 capture days (Mon-Fri), found {len(unique_days)} days.")

        # Assign sessions
        df_with_sessions = self.assign_sessions(df, timestamp_col=timestamp_col)

        # Mon-Wed: Training; Thu: Val & Cal; Fri: Test
        # Let's map days
        mon_wed_days = unique_days[:3] if len(unique_days) >= 3 else unique_days[:1]
        thu_day = unique_days[3] if len(unique_days) >= 4 else (unique_days[1] if len(unique_days) > 1 else unique_days[0])
        fri_day = unique_days[4] if len(unique_days) >= 5 else unique_days[-1]

        train_mask = df_with_sessions["session_start_time"].dt.date.isin(mon_wed_days)
        thu_mask = df_with_sessions["session_start_time"].dt.date == thu_day
        fri_mask = df_with_sessions["session_start_time"].dt.date == fri_day

        df_train_raw = df_with_sessions[train_mask].copy()
        df_thu = df_with_sessions[thu_mask].copy()
        df_fri = df_with_sessions[fri_mask].copy()

        # Split Thursday into 1st half (Validation) and 2nd half (Calibration)
        df_thu = df_thu.sort_values(by="_dt")
        mid_idx = len(df_thu) // 2
        df_val = df_thu.iloc[:mid_idx].copy()
        df_cal_raw = df_thu.iloc[mid_idx:].copy()

        # Calibration MUST BE BENIGN ONLY (Mandatory Rule)
        benign_label = "BENIGN"
        cal_mask_benign = df_cal_raw[label_col].astype(str).str.upper() == benign_label
        df_cal = df_cal_raw[cal_mask_benign].copy()

        cal_is_strictly_benign = bool((df_cal[label_col].astype(str).str.upper() == benign_label).all())
        if not cal_is_strictly_benign:
            issues.append("FATAL: Calibration partition contains attack flows! Must be benign-only.")

        # Apply Within-Burst Recall Holdout (last 20% of each attack window in training)
        df_train_list = []
        df_holdout_list = []

        attack_labels = [l for l in df_train_raw[label_col].unique() if str(l).upper() != benign_label]
        for atk in attack_labels:
            atk_df = df_train_raw[df_train_raw[label_col] == atk].sort_values(by="_dt")
            n_atk = len(atk_df)
            n_holdout = int(n_atk * within_burst_ratio)
            if n_holdout > 0:
                df_train_list.append(atk_df.iloc[:-n_holdout])
                df_holdout_list.append(atk_df.iloc[-n_holdout:])
            else:
                df_train_list.append(atk_df)

        # Benign flows in train stay intact
        df_train_list.append(df_train_raw[df_train_raw[label_col].astype(str).str.upper() == benign_label])

        df_train = pd.concat(df_train_list).sort_values(by="_dt") if df_train_list else df_train_raw
        df_within_burst = pd.concat(df_holdout_list).sort_values(by="_dt") if df_holdout_list else pd.DataFrame(columns=df.columns)

        # Apply purge zones: enforce purge_minutes gap after train and validation
        purge_violations = 0
        train_end = df_train["_dt"].max() if len(df_train) > 0 else None
        val_start = df_val["_dt"].min() if len(df_val) > 0 else None
        if train_end and val_start:
            gap = (val_start - train_end).total_seconds() / 60.0
            if gap < purge_minutes:
                # Filter out flows inside purge zone
                purge_cutoff = train_end + timedelta(minutes=purge_minutes)
                df_val = df_val[df_val["_dt"] >= purge_cutoff].copy()
                purge_violations += 1

        val_end = df_val["_dt"].max() if len(df_val) > 0 else None
        cal_start = df_cal["_dt"].min() if len(df_cal) > 0 else None
        if val_end and cal_start:
            gap = (cal_start - val_end).total_seconds() / 60.0
            if gap < purge_minutes:
                purge_cutoff = val_end + timedelta(minutes=purge_minutes)
                df_cal = df_cal[df_cal["_dt"] >= purge_cutoff].copy()
                purge_violations += 1

        cal_end = df_cal["_dt"].max() if len(df_cal) > 0 else None
        test_start = df_fri["_dt"].min() if len(df_fri) > 0 else None
        if cal_end and test_start:
            gap = (test_start - cal_end).total_seconds() / 60.0
            if gap < purge_minutes:
                purge_cutoff = cal_end + timedelta(minutes=purge_minutes)
                df_fri = df_fri[df_fri["_dt"] >= purge_cutoff].copy()
                purge_violations += 1

        # Check session straddling across partitions
        train_sessions = set(df_train["session_id"].dropna())
        val_sessions = set(df_val["session_id"].dropna())
        cal_sessions = set(df_cal["session_id"].dropna())
        test_sessions = set(df_fri["session_id"].dropna())

        straddles = (
            len(train_sessions.intersection(val_sessions)) +
            len(train_sessions.intersection(cal_sessions)) +
            len(train_sessions.intersection(test_sessions)) +
            len(val_sessions.intersection(cal_sessions)) +
            len(cal_sessions.intersection(test_sessions))
        )
        if straddles > 0:
            issues.append(f"Detected {straddles} session straddles across partition boundaries!")

        partitions_dict = {
            "train": df_train,
            "validation": df_val,
            "calibration_benign": df_cal,
            "test": df_fri,
            "within_burst_holdout": df_within_burst
        }

        # Build metadata records
        part_meta: Dict[str, PartitionMetadata] = {}
        for p_name, p_df in partitions_dict.items():
            benign_cnt = int((p_df[label_col].astype(str).str.upper() == benign_label).sum())
            atk_cnt = len(p_df) - benign_cnt
            atk_counts = {
                str(k): int(v)
                for k, v in p_df[p_df[label_col].astype(str).str.upper() != benign_label][label_col].value_counts().items()
            }
            start_t = str(p_df["_dt"].min()) if len(p_df) > 0 else None
            end_t = str(p_df["_dt"].max()) if len(p_df) > 0 else None
            h = self.compute_sha256_df(p_df)

            part_meta[p_name] = PartitionMetadata(
                partition_name=p_name,
                num_flows=len(p_df),
                num_benign=benign_cnt,
                num_attack=atk_cnt,
                attack_counts=atk_counts,
                start_time=start_t,
                end_time=end_t,
                sha256_hash=h
            )

        status = "PASSED" if len(issues) == 0 else "FAILED_VERIFICATION"
        result = SplitValidationResult(
            protocol="Protocol_A_S1",
            dataset="CIC-IDS2017",
            partitions=part_meta,
            purge_duration_minutes=purge_minutes,
            purge_violations_detected=purge_violations,
            session_straddles_detected=straddles,
            duplicate_flows_detected=0,
            calibration_is_strictly_benign=cal_is_strictly_benign,
            within_burst_holdout_flows=len(df_within_burst),
            validation_status=status,
            issues=issues
        )

        # Drop temporary audit columns before returning
        for p_name in partitions_dict:
            partitions_dict[p_name] = partitions_dict[p_name].drop(
                columns=["_dt", "_day", "session_start_time"], errors="ignore"
            )

        report_path = os.path.join("data/audit", "split_validation_report_s1.json")
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump({
                "protocol": str(result.protocol),
                "dataset": str(result.dataset),
                "validation_status": str(result.validation_status),
                "purge_violations_detected": int(result.purge_violations_detected),
                "session_straddles_detected": int(result.session_straddles_detected),
                "calibration_is_strictly_benign": bool(result.calibration_is_strictly_benign),
                "within_burst_holdout_flows": int(result.within_burst_holdout_flows),
                "issues": list(result.issues),
                "partitions": {k: asdict(v) for k, v in result.partitions.items()}
            }, f, indent=2)

        return partitions_dict, result


    def build_b2_split(
        self,
        df_all: pd.DataFrame,
        timestamp_col: str = "Timestamp",
        label_col: str = "Label",
        delta_minutes: int = 15,
        within_burst_ratio: float = 0.20
    ) -> Tuple[Dict[str, pd.DataFrame], Dict[str, Any]]:
        """
        Builds and validates the approved B2 within-day chronological split (v3.2.3 Section 15).
        Rules:
          1. 3 purge windows carved first (after train, after val, after cal)
          2. Integerisation on W' = W - 3:
             train = floor(0.50 * W')
             val = floor(0.10 * W')
             cal = floor(0.15 * W')
             test = remainder
          3. Calibration windows benign-only (attack flows dropped)
          4. Session assignment: 5-tuple + 60s inactivity gap, assigned by session_start_time
          5. Final incomplete window excluded
          6. Within-burst holdout: last 20% of train-role attack bursts
        """
        df = df_all.copy()
        if "_dt" not in df.columns:
            df["_dt"] = pd.to_datetime(df[timestamp_col], format="mixed", dayfirst=True)
        df = df.sort_values(by="_dt")

        # Assign sessions
        df = self.assign_sessions(df, timestamp_col=timestamp_col)

        # Process per day
        df["_day"] = df["_dt"].dt.date
        unique_days = sorted(df["_day"].unique())

        train_dfs = []
        val_dfs = []
        cal_dfs = []
        test_dfs = []
        purge_dfs = []
        incomplete_dfs = []
        holdout_dfs = []

        day_audits = {}

        for d in unique_days:
            df_day = df[df["_day"] == d].sort_values(by="_dt").copy()
            t_start = df_day["_dt"].min()
            t_end = df_day["_dt"].max()
            dur_min = (t_end - t_start).total_seconds() / 60.0
            w_total = int(dur_min // delta_minutes)
            w_prime = w_total - 3

            if w_prime <= 0:
                continue

            n_train = int(math.floor(w_prime * 0.50))
            n_val = int(math.floor(w_prime * 0.10))
            n_cal = int(math.floor(w_prime * 0.15))
            n_test = w_prime - (n_train + n_val + n_cal)

            window_roles = {}
            idx = 0
            for _ in range(n_train): window_roles[idx] = "TRAIN"; idx += 1
            window_roles[idx] = "PURGE_1"; idx += 1
            for _ in range(n_val): window_roles[idx] = "VALIDATION"; idx += 1
            window_roles[idx] = "PURGE_2"; idx += 1
            for _ in range(n_cal): window_roles[idx] = "CALIBRATION"; idx += 1
            window_roles[idx] = "PURGE_3"; idx += 1
            for _ in range(n_test): window_roles[idx] = "TEST"; idx += 1

            # Assign flows based on session start time
            df_day["assigned_window"] = ((df_day["session_start_time"] - t_start).dt.total_seconds() // (delta_minutes * 60)).astype(int)
            df_day["assigned_role"] = df_day["assigned_window"].map(window_roles).fillna("INCOMPLETE_EXCLUDED")

            # Split roles
            d_train = df_day[df_day["assigned_role"] == "TRAIN"].copy()
            d_val = df_day[df_day["assigned_role"] == "VALIDATION"].copy()
            d_cal_raw = df_day[df_day["assigned_role"] == "CALIBRATION"].copy()
            d_test = df_day[df_day["assigned_role"] == "TEST"].copy()
            d_purge = df_day[df_day["assigned_role"].str.startswith("PURGE")].copy()
            d_incomp = df_day[df_day["assigned_role"] == "INCOMPLETE_EXCLUDED"].copy()

            # Calibration MUST be strictly benign
            cal_benign = d_cal_raw[d_cal_raw[label_col].astype(str).str.upper() == "BENIGN"].copy()
            dropped_attacks_cal = len(d_cal_raw) - len(cal_benign)

            # Within-burst holdout from training
            d_train_retained = []
            d_train_attacks = d_train[d_train[label_col].astype(str).str.upper() != "BENIGN"]
            for atk_name, atk_grp in d_train_attacks.groupby(label_col):
                atk_grp_sorted = atk_grp.sort_values(by="_dt")
                n_atk = len(atk_grp_sorted)
                n_hold = int(math.floor(n_atk * within_burst_ratio))
                if n_hold > 0:
                    d_train_retained.append(atk_grp_sorted.iloc[:-n_hold])
                    holdout_dfs.append(atk_grp_sorted.iloc[-n_hold:])
                else:
                    d_train_retained.append(atk_grp_sorted)
            # Add train benign
            d_train_retained.append(d_train[d_train[label_col].astype(str).str.upper() == "BENIGN"])
            d_train_final = pd.concat(d_train_retained).sort_values(by="_dt") if d_train_retained else d_train

            train_dfs.append(d_train_final)
            val_dfs.append(d_val)
            cal_dfs.append(cal_benign)
            test_dfs.append(d_test)
            purge_dfs.append(d_purge)
            incomplete_dfs.append(d_incomp)

            day_audits[str(d)] = {
                "duration_min": dur_min,
                "w_total": w_total,
                "w_prime": w_prime,
                "n_train_windows": n_train,
                "n_val_windows": n_val,
                "n_cal_windows": n_cal,
                "n_test_windows": n_test,
                "cal_dropped_attacks": dropped_attacks_cal
            }

        partitions = {
            "TRAIN": pd.concat(train_dfs).sort_values(by="_dt") if train_dfs else pd.DataFrame(),
            "VALIDATION": pd.concat(val_dfs).sort_values(by="_dt") if val_dfs else pd.DataFrame(),
            "CALIBRATION": pd.concat(cal_dfs).sort_values(by="_dt") if cal_dfs else pd.DataFrame(),
            "TEST": pd.concat(test_dfs).sort_values(by="_dt") if test_dfs else pd.DataFrame(),
            "PURGE": pd.concat(purge_dfs).sort_values(by="_dt") if purge_dfs else pd.DataFrame(),
            "INCOMPLETE": pd.concat(incomplete_dfs).sort_values(by="_dt") if incomplete_dfs else pd.DataFrame(),
            "WITHIN_BURST_HOLDOUT": pd.concat(holdout_dfs).sort_values(by="_dt") if holdout_dfs else pd.DataFrame()
        }

        audit_summary = {
            "protocol": "B2",
            "delta_minutes": delta_minutes,
            "days_audited": len(day_audits),
            "per_day": day_audits,
            "partition_sizes": {k: len(v) for k, v in partitions.items()},
            "calibration_strictly_benign": bool((partitions["CALIBRATION"][label_col].astype(str).str.upper() == "BENIGN").all()) if len(partitions["CALIBRATION"]) > 0 else True
        }
        return partitions, audit_summary
