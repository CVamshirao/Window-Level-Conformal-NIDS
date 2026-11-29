"""
Data Leakage and Temporal Split Validation Tests (Gate 5 & Gate 7).
Dissertation: Per-Attack-Type False-Alarm Budgets by Split-Conformal Calibration
              for Flow-Based Network Intrusion Detection

Validates:
  - T6: Planted exact duplicates across partitions are always detected.
  - T7: Session straddling a split boundary is always detected.
  - T8: Purge-gap presence, size, and planted violations are detected.
  - Benign calibration purity: attack flows in calibration are caught.
  - Feature leakage: forbidden identifiers/timestamps are caught.
  - Excluded channel gating: excluded channels (DoS-Hulk) are caught if present in active set.
  - Clean fixtures pass all checks.
"""

from datetime import datetime, timedelta
from typing import Dict, List, Tuple
import numpy as np
import pandas as pd
import pytest

from src.leakage_detection import LeakageDetector
from src.chronological_split import ChronologicalSplitBuilder


def generate_synthetic_clean_fixtures() -> Tuple[Dict[str, pd.DataFrame], List[str]]:
    """Generates synthetic multi-day flow dataset with valid sessions and purge gaps."""
    base_time = datetime(2017, 7, 3, 9, 0, 0)
    records = []

    # Monday (Day 1): Train
    for i in range(200):
        t = base_time + timedelta(seconds=i * 5)
        records.append({
            "Timestamp": t.strftime("%Y-%m-%d %H:%M:%S"),
            "Source IP": f"192.168.10.{i % 5}",
            "Destination IP": "10.0.0.1",
            "Source Port": 50000 + (i % 10),
            "Destination Port": 80,
            "Protocol": 6,
            "Flow Duration": 1000 + i,
            "Total Fwd Packets": 5,
            "Label": "BENIGN"
        })

    # Tuesday (Day 2): Train with attack
    day2_time = datetime(2017, 7, 4, 9, 0, 0)
    for i in range(200):
        t = day2_time + timedelta(seconds=i * 5)
        lbl = "FTP-BRUTE" if i >= 100 else "BENIGN"
        records.append({
            "Timestamp": t.strftime("%Y-%m-%d %H:%M:%S"),
            "Source IP": f"192.168.10.{10 + (i % 5)}",
            "Destination IP": "10.0.0.2",
            "Source Port": 40000 + (i % 10),
            "Destination Port": 21,
            "Protocol": 6,
            "Flow Duration": 2000 + i,
            "Total Fwd Packets": 10,
            "Label": lbl
        })

    # Wednesday (Day 3): Train with DoS
    day3_time = datetime(2017, 7, 5, 9, 0, 0)
    for i in range(200):
        t = day3_time + timedelta(seconds=i * 5)
        lbl = "DOS-GOLDENEYE" if i >= 100 else "BENIGN"
        records.append({
            "Timestamp": t.strftime("%Y-%m-%d %H:%M:%S"),
            "Source IP": f"192.168.10.{20 + (i % 5)}",
            "Destination IP": "10.0.0.3",
            "Source Port": 30000 + (i % 10),
            "Destination Port": 80,
            "Protocol": 6,
            "Flow Duration": 3000 + i,
            "Total Fwd Packets": 15,
            "Label": lbl
        })

    # Thursday Morning (Day 4 First Half): Validation
    day4_val_time = datetime(2017, 7, 6, 9, 0, 0) # 24 hours after day3 (purge gap satisfied)
    for i in range(100):
        t = day4_val_time + timedelta(seconds=i * 5)
        records.append({
            "Timestamp": t.strftime("%Y-%m-%d %H:%M:%S"),
            "Source IP": f"192.168.10.{30 + (i % 5)}",
            "Destination IP": "10.0.0.4",
            "Source Port": 20000 + (i % 10),
            "Destination Port": 8080,
            "Protocol": 6,
            "Flow Duration": 4000 + i,
            "Total Fwd Packets": 8,
            "Label": "BENIGN"
        })

    # Thursday Afternoon (Day 4 Second Half): Calibration (BENIGN ONLY)
    day4_cal_time = datetime(2017, 7, 6, 14, 0, 0) # 4 hours after val (purge gap satisfied)
    for i in range(100):
        t = day4_cal_time + timedelta(seconds=i * 5)
        records.append({
            "Timestamp": t.strftime("%Y-%m-%d %H:%M:%S"),
            "Source IP": f"192.168.10.{40 + (i % 5)}",
            "Destination IP": "10.0.0.5",
            "Source Port": 10000 + (i % 10),
            "Destination Port": 443,
            "Protocol": 6,
            "Flow Duration": 5000 + i,
            "Total Fwd Packets": 12,
            "Label": "BENIGN"
        })

    # Friday (Day 5): Test
    day5_time = datetime(2017, 7, 7, 9, 0, 0) # 18 hours after cal (purge gap satisfied)
    for i in range(150):
        t = day5_time + timedelta(seconds=i * 5)
        records.append({
            "Timestamp": t.strftime("%Y-%m-%d %H:%M:%S"),
            "Source IP": f"192.168.10.{50 + (i % 5)}",
            "Destination IP": "10.0.0.6",
            "Source Port": 55000 + (i % 10),
            "Destination Port": 80,
            "Protocol": 6,
            "Flow Duration": 6000 + i,
            "Total Fwd Packets": 6,
            "Label": "BENIGN"
        })

    df_all = pd.DataFrame(records)
    builder = ChronologicalSplitBuilder()
    partitions, res = builder.build_s1_split(df_all, purge_minutes=60)
    features = ["Flow Duration", "Total Fwd Packets", "Destination Port"]
    return partitions, features


def test_clean_fixtures_pass():
    """Validates that a clean dataset with proper partitions and purges passes all leakage tests."""
    partitions, features = generate_synthetic_clean_fixtures()
    detector = LeakageDetector()

    report = detector.run_full_leakage_audit(
        partitions=partitions,
        feature_columns=features,
        active_channels=["FTP-BRUTE", "DOS-GOLDENEYE"],
        excluded_channels=["DOS-HULK"],
        purge_minutes=60
    )

    assert report.is_leakage_free is True, f"Clean fixture failed checks: {[r.details for r in report.results if not r.passed]}"
    assert report.failed_checks == 0


def test_t6_planted_duplicate_detection():
    """
    T6: Plant an exact duplicate row across train and test partitions.
    The detector must catch it and report failure.
    """
    partitions, features = generate_synthetic_clean_fixtures()
    detector = LeakageDetector()

    # Plant duplicate: take first row of train and append to test
    dup_row = partitions["train"].iloc[[0]].copy()
    partitions["test"] = pd.concat([partitions["test"], dup_row], ignore_index=True)

    result = detector.check_cross_partition_duplicates(partitions, feature_cols=features)
    assert result.passed is False, "Detector failed to detect planted cross-partition duplicate!"
    assert result.violations_count >= 1
    assert "duplicates between" in result.details


def test_t7_planted_session_straddling_detection():
    """
    T7: Plant a straddling session: flow in validation given same session_id as train.
    The detector must catch it.
    """
    partitions, _ = generate_synthetic_clean_fixtures()
    detector = LeakageDetector()

    # Plant straddle: set session_id of a validation row to train's session_id
    train_sid = partitions["train"]["session_id"].iloc[0]
    partitions["validation"].iloc[0, partitions["validation"].columns.get_loc("session_id")] = train_sid

    result = detector.check_session_straddling(partitions)
    assert result.passed is False, "Detector failed to detect planted session straddle!"
    assert result.violations_count >= 1
    assert "shared sessions between" in result.details


def test_t8_planted_purge_violation_detection():
    """
    T8: Plant a flow within the 60-minute purge gap between validation and calibration.
    The detector must catch it.
    """
    partitions, _ = generate_synthetic_clean_fixtures()
    detector = LeakageDetector()

    # Get max time of validation
    val_max = pd.to_datetime(partitions["validation"]["Timestamp"]).max()
    # Plant flow only 10 minutes later (violates 60 min purge)
    planted_time = val_max + timedelta(minutes=10)

    planted_flow = partitions["calibration_benign"].iloc[[0]].copy()
    planted_flow["Timestamp"] = planted_time.strftime("%Y-%m-%d %H:%M:%S")

    result = detector.check_purge_zones(
        df_earlier=partitions["validation"],
        df_later=planted_flow,
        purge_minutes=60,
        timestamp_col="Timestamp"
    )
    assert result.passed is False, "Detector failed to detect planted purge violation!"
    assert result.violations_count >= 1
    assert "Purge violation" in result.details


def test_planted_attack_in_calibration_pool_detection():
    """
    Validates that if an attack flow leaks into the calibration pool,
    it is detected as a critical violation.
    """
    partitions, _ = generate_synthetic_clean_fixtures()
    detector = LeakageDetector()

    # Plant an attack flow in calibration
    partitions["calibration_benign"].iloc[0, partitions["calibration_benign"].columns.get_loc("Label")] = "DOS-GOLDENEYE"

    result = detector.check_benign_calibration_purity(partitions["calibration_benign"], label_col="Label")
    assert result.passed is False, "Detector failed to detect attack flow in calibration!"
    assert result.violations_count >= 1
    assert "CRITICAL VIOLATION" in result.details


def test_planted_feature_leakage_detection():
    """
    Validates that forbidden identifiers (e.g. 'Timestamp', 'Flow ID') in feature list
    are caught and fail validation.
    """
    detector = LeakageDetector()
    bad_features = ["Flow Duration", "Timestamp", "Total Fwd Packets"]

    result = detector.check_feature_leakage(bad_features)
    assert result.passed is False, "Detector failed to catch forbidden Timestamp in features!"
    assert result.violations_count == 1


def test_planted_excluded_channel_detection():
    """
    Validates that if DoS-Hulk is erroneously included in the primary active channel set,
    it is caught and fails validation.
    """
    detector = LeakageDetector()
    active_with_hulk = ["DOS-GOLDENEYE", "DOS-HULK", "FTP-BRUTE"]
    excluded = ["DOS-HULK", "DDOS", "BOT"]

    result = detector.check_excluded_channel_absence(active_with_hulk, excluded)
    assert result.passed is False, "Detector failed to catch excluded channel DOS-HULK in active set!"
    assert result.violations_count == 1
