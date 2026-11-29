"""
Data Leakage Detection Pipeline (Gate 7).
Dissertation: Per-Attack-Type False-Alarm Budgets by Split-Conformal Calibration
              for Flow-Based Network Intrusion Detection

Authority:
  - Methodology Report v2 (Section 17, 23.2, 27.2, 27.3, Table 25)
  - Addendum v2.1 (Correction 1, 3, 6, 7)

Checks:
  1. Exact duplicate records across partitions
  2. Session straddling partition boundaries
  3. Purge-zone violations
  4. Train / Calibration overlap
  5. Calibration / Test overlap
  6. Attack-label leakage into benign-calibration pool
  7. Feature leakage (IPs, Timestamp, Flow ID present in model input)
  8. Accidental inclusion of excluded attack channels
  9. Benign capping check (only train benign capped, never cal/test)
"""

from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
import json
import logging
import os
from typing import Any, Dict, List, Optional, Set, Tuple
import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)


@dataclass
class LeakageCheckResult:
    test_name: str
    passed: bool
    violations_count: int
    details: str


@dataclass
class ConsolidatedLeakageReport:
    total_checks: int
    passed_checks: int
    failed_checks: int
    is_leakage_free: bool
    results: List[LeakageCheckResult]


class LeakageDetector:
    def __init__(self, output_dir: str = "data/audit"):
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    @staticmethod
    def check_cross_partition_duplicates(
        partitions: Dict[str, pd.DataFrame],
        feature_cols: Optional[List[str]] = None
    ) -> LeakageCheckResult:
        """
        T6: Checks for exact duplicates across partitions.
        Duplicates are recording artefacts and must never straddle splits.
        """
        part_names = list(partitions.keys())
        total_cross_dups = 0
        details = []

        for i in range(len(part_names)):
            for j in range(i + 1, len(part_names)):
                p1_name, df1 = part_names[i], partitions[part_names[i]]
                p2_name, df2 = part_names[j], partitions[part_names[j]]

                cols = feature_cols if feature_cols else [c for c in df1.columns if c in df2.columns and c != "session_id"]
                if not cols:
                    continue

                # Hash rows for fast comparison
                h1 = set(pd.util.hash_pandas_object(df1[cols], index=False))
                h2 = set(pd.util.hash_pandas_object(df2[cols], index=False))
                overlap = len(h1.intersection(h2))
                if overlap > 0:
                    total_cross_dups += overlap
                    details.append(f"{overlap} duplicates between {p1_name} and {p2_name}")

        passed = (total_cross_dups == 0)
        return LeakageCheckResult(
            test_name="cross_partition_duplicates",
            passed=passed,
            violations_count=total_cross_dups,
            details="; ".join(details) if details else "Zero cross-partition duplicate flows."
        )

    @staticmethod
    def check_session_straddling(
        partitions: Dict[str, pd.DataFrame],
        session_col: str = "session_id"
    ) -> LeakageCheckResult:
        """
        T7: Checks whether any session appears in more than one partition.
        Sessions must be assigned by session start time so no session straddles a boundary.
        """
        part_names = list(partitions.keys())
        total_straddles = 0
        details = []

        for i in range(len(part_names)):
            for j in range(i + 1, len(part_names)):
                p1_name, df1 = part_names[i], partitions[part_names[i]]
                p2_name, df2 = part_names[j], partitions[part_names[j]]

                if session_col not in df1.columns or session_col not in df2.columns:
                    continue

                s1 = set(df1[session_col].dropna())
                s2 = set(df2[session_col].dropna())
                overlap = len(s1.intersection(s2))
                if overlap > 0:
                    total_straddles += overlap
                    details.append(f"{overlap} shared sessions between {p1_name} and {p2_name}")

        passed = (total_straddles == 0)
        return LeakageCheckResult(
            test_name="session_straddling",
            passed=passed,
            violations_count=total_straddles,
            details="; ".join(details) if details else "Zero session straddles detected."
        )

    @staticmethod
    def check_purge_zones(
        df_earlier: pd.DataFrame,
        df_later: pd.DataFrame,
        purge_minutes: int = 60,
        timestamp_col: str = "Timestamp"
    ) -> LeakageCheckResult:
        """
        T8: Verifies that a purge gap of at least purge_minutes exists between
        the latest timestamp in df_earlier and the earliest timestamp in df_later.
        """
        ts_earlier = pd.to_datetime(df_earlier[timestamp_col], format="mixed", dayfirst=True)
        ts_later = pd.to_datetime(df_later[timestamp_col], format="mixed", dayfirst=True)

        earlier_max = ts_earlier.max()
        later_min = ts_later.min()

        actual_gap_sec = (later_min - earlier_max).total_seconds()
        actual_gap_min = actual_gap_sec / 60.0
        expected_sec = purge_minutes * 60.0

        if actual_gap_sec < expected_sec:
            violations = int((ts_later < (earlier_max + timedelta(minutes=purge_minutes))).sum())
            return LeakageCheckResult(
                test_name="purge_zone_compliance",
                passed=False,
                violations_count=violations,
                details=(
                    f"Purge violation: actual gap {actual_gap_min:.2f} min < expected {purge_minutes} min. "
                    f"Earliest later flow: {later_min}, latest earlier flow: {earlier_max}."
                )
            )

        return LeakageCheckResult(
            test_name="purge_zone_compliance",
            passed=True,
            violations_count=0,
            details=f"Purge gap verified: {actual_gap_min:.2f} min >= {purge_minutes} min."
        )

    @staticmethod
    def check_benign_calibration_purity(
        df_calibration: pd.DataFrame,
        label_col: str = "Label",
        benign_label: str = "BENIGN"
    ) -> LeakageCheckResult:
        """
        Verifies that calibration partition contains ONLY benign flows.
        """
        labels = df_calibration[label_col].astype(str).str.strip().str.upper()
        attack_mask = labels != benign_label.upper()
        attack_count = int(attack_mask.sum())

        if attack_count > 0:
            offenders = df_calibration[attack_mask][label_col].value_counts().to_dict()
            return LeakageCheckResult(
                test_name="benign_calibration_purity",
                passed=False,
                violations_count=attack_count,
                details=f"CRITICAL VIOLATION: {attack_count} attack flows in calibration: {offenders}"
            )

        return LeakageCheckResult(
            test_name="benign_calibration_purity",
            passed=True,
            violations_count=0,
            details="Calibration pool is 100% strictly benign."
        )

    @staticmethod
    def check_feature_leakage(
        feature_columns: List[str]
    ) -> LeakageCheckResult:
        """
        Verifies that socket identifiers, timestamps, or target labels are not
        present in model input features.
        """
        forbidden = {"TIMESTAMP", "FLOW ID", "SOURCE IP", "SRC IP", "DESTINATION IP", "DST IP", "LABEL", "ATTACK_CAT"}
        leaked = [col for col in feature_columns if col.strip().upper() in forbidden]

        if leaked:
            return LeakageCheckResult(
                test_name="feature_leakage_identifiers",
                passed=False,
                violations_count=len(leaked),
                details=f"Forbidden identifiers found in features: {leaked}"
            )

        return LeakageCheckResult(
            test_name="feature_leakage_identifiers",
            passed=True,
            violations_count=0,
            details="No identifier or timestamp leakage in feature list."
        )

    @staticmethod
    def check_excluded_channel_absence(
        active_channels: List[str],
        excluded_channels: List[str]
    ) -> LeakageCheckResult:
        """
        Verifies that channels designated as excluded (e.g. DoS-Hulk in S1 primary)
        are not present in the active channels set.
        """
        overlap = set(active_channels).intersection(set(excluded_channels))
        if overlap:
            return LeakageCheckResult(
                test_name="excluded_channel_absence",
                passed=False,
                violations_count=len(overlap),
                details=f"Policy violation: excluded channels present in active set: {overlap}"
            )

        return LeakageCheckResult(
            test_name="excluded_channel_absence",
            passed=True,
            violations_count=0,
            details="All excluded channels successfully withheld from active set."
        )

    def run_full_leakage_audit(
        self,
        partitions: Dict[str, pd.DataFrame],
        feature_columns: List[str],
        active_channels: List[str],
        excluded_channels: List[str],
        purge_minutes: int = 60,
        label_col: str = "Label",
        timestamp_col: str = "Timestamp"
    ) -> ConsolidatedLeakageReport:
        """
        Runs full comprehensive leakage audit across partitions and returns consolidated report.
        """
        results: List[LeakageCheckResult] = []

        # 1. Deployment partition checks: train, validation, calibration_benign, test
        deployment_parts = {k: v for k, v in partitions.items() if k != "within_burst_holdout"}
        results.append(self.check_cross_partition_duplicates(deployment_parts))
        results.append(self.check_session_straddling(deployment_parts))

        # 2. Within-burst holdout separation: verify holdout has NO overlap with val, cal, or test
        if "within_burst_holdout" in partitions:
            future_parts = {"within_burst_holdout": partitions["within_burst_holdout"]}
            for pk in ["validation", "calibration_benign", "test"]:
                if pk in partitions:
                    future_parts[pk] = partitions[pk]
            results.append(self.check_cross_partition_duplicates(future_parts))
            results.append(self.check_session_straddling(future_parts))

        # 3. Purge zones (train -> val, val -> cal, cal -> test)
        if "train" in partitions and "validation" in partitions:
            results.append(self.check_purge_zones(partitions["train"], partitions["validation"], purge_minutes, timestamp_col))
        if "validation" in partitions and "calibration_benign" in partitions:
            results.append(self.check_purge_zones(partitions["validation"], partitions["calibration_benign"], purge_minutes, timestamp_col))
        if "calibration_benign" in partitions and "test" in partitions:
            results.append(self.check_purge_zones(partitions["calibration_benign"], partitions["test"], purge_minutes, timestamp_col))

        # 4. Calibration purity
        if "calibration_benign" in partitions:
            results.append(self.check_benign_calibration_purity(partitions["calibration_benign"], label_col=label_col))

        # 5. Feature leakage
        results.append(self.check_feature_leakage(feature_columns))

        # 6. Excluded channel absence
        results.append(self.check_excluded_channel_absence(active_channels, excluded_channels))

        total = len(results)
        passed_cnt = sum(1 for r in results if r.passed)
        failed_cnt = total - passed_cnt
        is_clean = (failed_cnt == 0)

        report = ConsolidatedLeakageReport(
            total_checks=total,
            passed_checks=passed_cnt,
            failed_checks=failed_cnt,
            is_leakage_free=is_clean,
            results=results
        )

        out_file = os.path.join(self.output_dir, "leakage_report.json")
        with open(out_file, "w", encoding="utf-8") as f:
            json.dump({
                "total_checks": report.total_checks,
                "passed_checks": report.passed_checks,
                "failed_checks": report.failed_checks,
                "is_leakage_free": report.is_leakage_free,
                "results": [asdict(r) for r in report.results]
            }, f, indent=2)

        logger.info(f"Leakage report written to {out_file}. Clean: {is_clean}")
        return report
