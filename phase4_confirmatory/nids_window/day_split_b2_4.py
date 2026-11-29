"""
B2-4 Within-Day Four-Role Chronological Splitting Implementation.
Dissertation: Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection
Authority:
  - NIDS_Methodology_Final_v3.2.3.pdf (Section 15: Protocol B2, Table 16-1)
  - NIDS_v3.2.3_Final_Clarification_Erratum.pdf (Erratum E1–E8)
  - Addendum v2.1 (Corrections 1, 4, 5)

Protocol B2-4 Specification:
  1. Per-day partitioning based on total traffic duration D (minutes).
  2. Total complete windows: W = floor(D / Delta), where Delta in {5, 15, 30, 60} min (primary: 15 min).
  3. Exactly three 1-window purge buffers carved prior to integerisation: W' = W - 3.
  4. Four-role integerisation:
       n_train = floor(0.50 * W')
       n_val   = floor(0.10 * W')
       n_cal   = floor(0.15 * W')
       n_test  = W' - (n_train + n_val + n_cal)
  5. Window roles sequence (0-based indices 0 .. W-1):
       [0 .. n_train - 1]                            -> TRAIN
       [n_train]                                     -> PURGE_1
       [n_train + 1 .. n_train + n_val]              -> VALIDATION
       [n_train + n_val + 1]                         -> PURGE_2
       [n_train + n_val + 2 .. n_train + n_val + n_cal + 1] -> CALIBRATION
       [n_train + n_val + n_cal + 2]                 -> PURGE_3
       [n_train + n_val + n_cal + 3 .. W - 1]        -> TEST
       [>= W]                                        -> INCOMPLETE_EXCLUDED
  6. Session reassembly:
       5-tuple: (Source IP, Destination IP, Source Port, Destination Port, Protocol)
       Inactivity gap: 60 seconds
       Assignment rule: First flow start time assigns the entire session (no session straddling).
  7. Calibration Purity:
       Calibration partition is strictly benign (all attack flows in calibration windows are dropped).
  8. Within-Burst Holdout:
       In TRAIN role, the chronological last 20% of each active attack burst is extracted as WITHIN_BURST_HOLDOUT.
"""

from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
import argparse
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
class B2_4_DayIntegerisation:
    capture_day: str
    duration_minutes: float
    window_length_min: int
    complete_windows_W: int
    post_purge_W_prime: int
    train_windows: int
    val_windows: int
    cal_windows_nominal: int
    test_windows_n: int
    purge_windows: int
    incomplete_tail_minutes: float
    role_sequence: List[str]


def compute_b2_4_integerisation(
    duration_minutes: float,
    delta_minutes: int = 15,
    day_name: str = "GenericDay"
) -> B2_4_DayIntegerisation:
    """
    Computes exact B2-4 window integerisation for a given duration.
    Methodology Authority: NIDS_Methodology_Final_v3.2.3.pdf (Table 16-1).
    Carves exactly three 1-window purge buffers (W' = W - 3) before role allocation:
      - 1 window between Train and Validation (PURGE_1)
      - 1 window between Validation and Calibration (PURGE_2)
      - 1 window between Calibration and Test (PURGE_3)
    """
    w_total = int(math.floor(duration_minutes / delta_minutes))
    w_prime = w_total - 3

    if w_prime <= 0:
        return B2_4_DayIntegerisation(
            capture_day=day_name,
            duration_minutes=duration_minutes,
            window_length_min=delta_minutes,
            complete_windows_W=w_total,
            post_purge_W_prime=max(0, w_prime),
            train_windows=0,
            val_windows=0,
            cal_windows_nominal=0,
            test_windows_n=0,
            purge_windows=min(3, w_total),
            incomplete_tail_minutes=duration_minutes - (w_total * delta_minutes),
            role_sequence=[]
        )

    n_train = int(math.floor(0.50 * w_prime))
    n_val = int(math.floor(0.10 * w_prime))
    n_cal = int(math.floor(0.15 * w_prime))
    n_test = w_prime - (n_train + n_val + n_cal)

    role_seq = []
    for _ in range(n_train):
        role_seq.append("TRAIN")
    role_seq.append("PURGE_1")
    for _ in range(n_val):
        role_seq.append("VALIDATION")
    role_seq.append("PURGE_2")
    for _ in range(n_cal):
        role_seq.append("CALIBRATION")
    role_seq.append("PURGE_3")
    for _ in range(n_test):
        role_seq.append("TEST")

    return B2_4_DayIntegerisation(
        capture_day=day_name,
        duration_minutes=duration_minutes,
        window_length_min=delta_minutes,
        complete_windows_W=w_total,
        post_purge_W_prime=w_prime,
        train_windows=n_train,
        val_windows=n_val,
        cal_windows_nominal=n_cal,
        test_windows_n=n_test,
        purge_windows=3,
        incomplete_tail_minutes=duration_minutes - (w_total * delta_minutes),
        role_sequence=role_seq
    )


def generate_b2_4_window_roles(
    n_train: int,
    n_val: int,
    n_cal: int,
    n_test: int
) -> Dict[int, str]:
    """Generates mapping from window index (0..W-1) to B2-4 role."""
    roles = {}
    idx = 0
    for _ in range(n_train):
        roles[idx] = "TRAIN"
        idx += 1
    roles[idx] = "PURGE_1"
    idx += 1
    for _ in range(n_val):
        roles[idx] = "VALIDATION"
        idx += 1
    roles[idx] = "PURGE_2"
    idx += 1
    for _ in range(n_cal):
        roles[idx] = "CALIBRATION"
        idx += 1
    roles[idx] = "PURGE_3"
    idx += 1
    for _ in range(n_test):
        roles[idx] = "TEST"
        idx += 1
    return roles


class DaySplitB2_4:
    """
    Executes B2-4 within-day four-role chronological partitioning with session reassembly,
    calibration purity enforcement, and within-burst holdout extraction.
    """

    def __init__(
        self,
        delta_minutes: int = 15,
        within_burst_ratio: float = 0.20,
        session_timeout_seconds: int = 60
    ):
        self.delta_minutes = delta_minutes
        self.within_burst_ratio = within_burst_ratio
        self.session_timeout_seconds = session_timeout_seconds

    def split_day(
        self,
        df_day: pd.DataFrame,
        timestamp_col: str = "Timestamp",
        label_col: str = "Label",
        day_name: Optional[str] = None
    ) -> Tuple[Dict[str, pd.DataFrame], Dict[str, Any]]:
        """
        Splits a single day's dataframe into B2-4 partitions.
        """
        return split_day_b2_4(
            df_day,
            delta_minutes=self.delta_minutes,
            timestamp_col=timestamp_col,
            label_col=label_col,
            within_burst_ratio=self.within_burst_ratio,
            session_timeout_seconds=self.session_timeout_seconds,
            day_name=day_name
        )


def split_day_b2_4(
    df_raw: pd.DataFrame,
    delta_minutes: int = 15,
    timestamp_col: str = "Timestamp",
    label_col: str = "Label",
    within_burst_ratio: float = 0.20,
    session_timeout_seconds: int = 60,
    day_name: Optional[str] = None
) -> Tuple[Dict[str, pd.DataFrame], Dict[str, Any]]:
    """
    Core function to partition a DataFrame under the B2-4 specification.
    """
    if len(df_raw) == 0:
        raise ValueError("Cannot split empty dataframe")

    df = df_raw.copy()
    if "_dt" not in df.columns:
        df["_dt"] = pd.to_datetime(df[timestamp_col], format="mixed", errors="coerce")
    if df["_dt"].isna().any():
        raise ValueError("Dataframe contains unparseable timestamps in timestamp_col")

    df = df.sort_values(by="_dt").reset_index(drop=True)

    t_start = df["_dt"].min()
    t_end = df["_dt"].max()
    dur_min = (t_end - t_start).total_seconds() / 60.0

    if day_name is None:
        day_name = t_start.strftime("%A")

    integ = compute_b2_4_integerisation(
        dur_min,
        delta_minutes=delta_minutes,
        day_name=day_name
    )
    w_roles = generate_b2_4_window_roles(
        integ.train_windows,
        integ.val_windows,
        integ.cal_windows_nominal,
        integ.test_windows_n
    )

    # 1. Session Reassembly: 5-tuple + inactivity timeout
    tuple_cols = ["Source IP", "Destination IP", "Source Port", "Destination Port", "Protocol"]
    has_tuple = all(c in df.columns for c in tuple_cols)

    if has_tuple:
        df["_tuple"] = list(zip(*(df[c].astype(str).str.strip() for c in tuple_cols)))
        # Compute sessions per tuple
        session_starts = []
        for _, group in df.groupby("_tuple", sort=False):
            g_sorted = group.sort_values(by="_dt")
            cur_start = None
            last_ts = None
            for idx, row in g_sorted.iterrows():
                ts = row["_dt"]
                if last_ts is None or (ts - last_ts).total_seconds() > session_timeout_seconds:
                    cur_start = ts
                session_starts.append((idx, cur_start))
                last_ts = ts
        
        session_start_map = dict(session_starts)
        df["session_start_time"] = df.index.map(session_start_map)
    else:
        # Fallback to individual flow timestamp if tuple columns absent
        df["session_start_time"] = df["_dt"]

    # Assign window index based on session start time
    df["assigned_window"] = (
        (df["session_start_time"] - t_start).dt.total_seconds() // (delta_minutes * 60)
    ).astype(int)
    df["assigned_role"] = df["assigned_window"].map(w_roles).fillna("INCOMPLETE_EXCLUDED")

    # Partition DataFrames
    train_mask = df["assigned_role"] == "TRAIN"
    val_mask = df["assigned_role"] == "VALIDATION"
    cal_mask = df["assigned_role"] == "CALIBRATION"
    test_mask = df["assigned_role"] == "TEST"
    purge_mask = df["assigned_role"].str.startswith("PURGE")
    incomplete_mask = df["assigned_role"] == "INCOMPLETE_EXCLUDED"

    df_train = df[train_mask].copy()
    df_val = df[val_mask].copy()
    df_cal_raw = df[cal_mask].copy()
    df_test = df[test_mask].copy()
    df_purge = df[purge_mask].copy()
    df_incomplete = df[incomplete_mask].copy()

    # Calibration Purity Enforcement: strictly drop attack flows from CALIBRATION
    cal_benign_mask = df_cal_raw[label_col].astype(str).str.upper() == "BENIGN"
    df_cal = df_cal_raw[cal_benign_mask].copy()
    df_cal_dropped_attacks = df_cal_raw[~cal_benign_mask].copy()

    # Within-Burst Holdout Extraction: last 20% of each attack campaign in TRAIN
    df_train_retained = []
    df_holdout = []

    for lbl, group in df_train.groupby(label_col):
        if str(lbl).upper() == "BENIGN":
            df_train_retained.append(group)
        else:
            n_attack = len(group)
            if n_attack > 0 and within_burst_ratio > 0:
                n_hold = int(math.ceil(n_attack * within_burst_ratio))
                n_keep = n_attack - n_hold
                group_sorted = group.sort_values(by="_dt")
                df_train_retained.append(group_sorted.iloc[:n_keep])
                df_holdout.append(group_sorted.iloc[n_keep:])
            else:
                df_train_retained.append(group)

    df_train_final = pd.concat(df_train_retained, ignore_index=True) if df_train_retained else pd.DataFrame(columns=df.columns)
    df_holdout_final = pd.concat(df_holdout, ignore_index=True) if df_holdout else pd.DataFrame(columns=df.columns)

    # Clean temporary helper columns
    for d in [df_train_final, df_val, df_cal, df_test, df_purge, df_holdout_final, df_incomplete]:
        for col in ["_dt", "_tuple"]:
            if col in d.columns:
                d.drop(columns=[col], inplace=True)

    partitions = {
        "TRAIN": df_train_final,
        "VALIDATION": df_val,
        "CALIBRATION": df_cal,
        "TEST": df_test,
        "PURGE": df_purge,
        "WITHIN_BURST_HOLDOUT": df_holdout_final,
        "INCOMPLETE": df_incomplete,
        "CALIBRATION_DROPPED_ATTACKS": df_cal_dropped_attacks
    }

    audit_summary = {
        "split_protocol": "B2-4",
        "capture_day": day_name,
        "window_length_minutes": delta_minutes,
        "duration_minutes": dur_min,
        "integerisation": asdict(integ),
        "flow_counts": {
            "TRAIN": len(df_train_final),
            "VALIDATION": len(df_val),
            "CALIBRATION": len(df_cal),
            "TEST": len(df_test),
            "PURGE": len(df_purge),
            "WITHIN_BURST_HOLDOUT": len(df_holdout_final),
            "INCOMPLETE": len(df_incomplete),
            "CALIBRATION_DROPPED_ATTACKS": len(df_cal_dropped_attacks),
            "TOTAL_INPUT_FLOWS": len(df_raw)
        },
        "calibration_purity": {
            "total_calibration_window_flows": len(df_cal_raw),
            "pure_benign_retained": len(df_cal),
            "attack_flows_dropped": len(df_cal_dropped_attacks),
            "is_strictly_benign": len(df_cal_dropped_attacks) == 0 or (df_cal[label_col].astype(str).str.upper() == "BENIGN").all()
        }
    }

    return partitions, audit_summary


def main():
    parser = argparse.ArgumentParser(description="B2-4 Within-Day Four-Role Temporal Day Split CLI")
    parser.add_argument("--duration", type=float, default=483.0, help="Traffic duration in minutes (e.g., 483.0 for Friday)")
    parser.add_argument("--delta", type=int, default=15, choices=[5, 15, 30, 60], help="Window length in minutes (default: 15)")
    parser.add_argument("--day-name", type=str, default="Friday", help="Name of capture day")
    parser.add_argument("--json", action="store_true", help="Output integerisation as JSON")
    args = parser.parse_args()

    integ = compute_b2_4_integerisation(args.duration, delta_minutes=args.delta, day_name=args.day_name)
    if args.json:
        print(json.dumps(asdict(integ), indent=2))
    else:
        print("=" * 70)
        print(f"B2-4 Integerisation for {args.day_name} (Duration: {args.duration:.1f} min, Delta: {args.delta} min)")
        print(f"  Complete Windows (W):    {integ.complete_windows_W}")
        print(f"  Post-Purge Windows (W'): {integ.post_purge_W_prime}")
        print(f"  TRAIN Windows (50%):     {integ.train_windows}")
        print(f"  PURGE_1:                 1 window")
        print(f"  VALIDATION Windows (10%):{integ.val_windows}")
        print(f"  PURGE_2:                 1 window")
        print(f"  CALIBRATION Windows (15%):{integ.cal_windows_nominal}")
        print(f"  PURGE_3:                 1 window")
        print(f"  TEST Windows (remainder):{integ.test_windows_n}")
        print(f"  Tail Incomplete:         {integ.incomplete_tail_minutes:.2f} min")
        print("=" * 70)


if __name__ == "__main__":
    main()
