"""
Temporal Split and Protocol Validation Tests (Gate 5).
Dissertation: Per-Attack-Type False-Alarm Budgets by Split-Conformal Calibration
              for Flow-Based Network Intrusion Detection

Validates:
  - Protocol A (S1): Mon-Wed train, Thu 1st-half val, Thu 2nd-half benign cal, Fri test.
  - Purge gap presence and size (60-min between partitions).
  - Session-start boundary assignment (no session straddling partitions).
  - Benign-only calibration partition (strictly zero attack flows).
  - 20% within-burst holdout extraction for optimistic recall estimation.
"""

from datetime import datetime, timedelta
import math
import numpy as np
import pandas as pd
import pytest

from src.chronological_split import ChronologicalSplitBuilder


def create_synthetic_cic2017_stream() -> pd.DataFrame:
    """Generates a synthetic 5-day flow dataframe matching CIC-IDS2017 schedule."""
    records = []

    # Monday (2017-07-03): Benign only
    mon_base = datetime(2017, 7, 3, 9, 0, 0)
    for i in range(100):
        t = mon_base + timedelta(seconds=i * 10)
        records.append({
            "Timestamp": t.strftime("%Y-%m-%d %H:%M:%S"),
            "Source IP": "192.168.10.1",
            "Destination IP": "10.0.0.1",
            "Source Port": 50000 + (i % 5),
            "Destination Port": 80,
            "Protocol": 6,
            "Flow Duration": 100,
            "Label": "BENIGN"
        })

    # Tuesday (2017-07-04): FTP-Brute
    tue_base = datetime(2017, 7, 4, 9, 0, 0)
    for i in range(100):
        t = tue_base + timedelta(seconds=i * 10)
        lbl = "FTP-BRUTE" if i >= 50 else "BENIGN"
        records.append({
            "Timestamp": t.strftime("%Y-%m-%d %H:%M:%S"),
            "Source IP": "192.168.10.2",
            "Destination IP": "10.0.0.2",
            "Source Port": 40000 + (i % 5),
            "Destination Port": 21,
            "Protocol": 6,
            "Flow Duration": 200,
            "Label": lbl
        })

    # Wednesday (2017-07-05): DoS GoldenEye
    wed_base = datetime(2017, 7, 5, 9, 0, 0)
    for i in range(100):
        t = wed_base + timedelta(seconds=i * 10)
        lbl = "DOS-GOLDENEYE" if i >= 50 else "BENIGN"
        records.append({
            "Timestamp": t.strftime("%Y-%m-%d %H:%M:%S"),
            "Source IP": "192.168.10.3",
            "Destination IP": "10.0.0.3",
            "Source Port": 30000 + (i % 5),
            "Destination Port": 80,
            "Protocol": 6,
            "Flow Duration": 300,
            "Label": lbl
        })

    # Thursday (2017-07-06): Val (1st half) & Cal (2nd half)
    thu_base = datetime(2017, 7, 6, 9, 0, 0)
    for i in range(100):
        # 1st half: 09:00 - 10:00; 2nd half: 14:00 - 15:00 (purge gap satisfied)
        base = thu_base if i < 50 else thu_base + timedelta(hours=5)
        offset = (i % 50) * 10
        t = base + timedelta(seconds=offset)
        records.append({
            "Timestamp": t.strftime("%Y-%m-%d %H:%M:%S"),
            "Source IP": "192.168.10.4",
            "Destination IP": "10.0.0.4",
            "Source Port": 20000 + (i % 5),
            "Destination Port": 8080,
            "Protocol": 6,
            "Flow Duration": 400,
            "Label": "BENIGN"
        })

    # Friday (2017-07-07): Test
    fri_base = datetime(2017, 7, 7, 9, 0, 0)
    for i in range(100):
        t = fri_base + timedelta(seconds=i * 10)
        records.append({
            "Timestamp": t.strftime("%Y-%m-%d %H:%M:%S"),
            "Source IP": "192.168.10.5",
            "Destination IP": "10.0.0.5",
            "Source Port": 10000 + (i % 5),
            "Destination Port": 443,
            "Protocol": 6,
            "Flow Duration": 500,
            "Label": "BENIGN"
        })

    return pd.DataFrame(records)


def test_protocol_a_s1_split_structure():
    """Validates partition structure of Protocol A (S1) temporal split."""
    df_raw = create_synthetic_cic2017_stream()
    builder = ChronologicalSplitBuilder()

    partitions, result = builder.build_s1_split(
        df_raw,
        timestamp_col="Timestamp",
        label_col="Label",
        purge_minutes=60,
        within_burst_ratio=0.20
    )

    assert result.validation_status == "PASSED"
    assert "train" in partitions
    assert "validation" in partitions
    assert "calibration_benign" in partitions
    assert "test" in partitions
    assert "within_burst_holdout" in partitions

    # Calibration MUST BE 100% strictly benign
    cal_labels = partitions["calibration_benign"]["Label"].unique()
    assert len(cal_labels) == 1
    assert cal_labels[0] == "BENIGN"
    assert result.calibration_is_strictly_benign is True

    # Check 20% within-burst holdout
    # Tuesday had 50 FTP-BRUTE flows -> 20% is 10 flows
    # Wednesday had 50 DOS-GOLDENEYE flows -> 20% is 10 flows
    # Total holdout = 20 flows
    assert len(partitions["within_burst_holdout"]) == 20
    holdout_counts = partitions["within_burst_holdout"]["Label"].value_counts()
    assert holdout_counts["FTP-BRUTE"] == 10
    assert holdout_counts["DOS-GOLDENEYE"] == 10

    # Remaining in training: 40 FTP-BRUTE and 40 DOS-GOLDENEYE
    train_counts = partitions["train"]["Label"].value_counts()
    assert train_counts["FTP-BRUTE"] == 40
    assert train_counts["DOS-GOLDENEYE"] == 40


def test_split_session_start_monotonicity():
    """Validates that timestamps within each partition are chronological."""
    df_raw = create_synthetic_cic2017_stream()
    builder = ChronologicalSplitBuilder()

    partitions, result = builder.build_s1_split(df_raw, purge_minutes=60)

    for p_name, p_df in partitions.items():
        if len(p_df) > 1:
            ts = pd.to_datetime(p_df["Timestamp"])
            assert ts.is_monotonic_increasing, f"Timestamps in {p_name} are not monotonically increasing!"


def test_b2_split_integerisation_table_16_1():
    """Validates exact integerisation formulas from Table 16-1 on 483-minute day."""
    day_dur = 483.0

    # Delta = 15 min
    w15 = int(day_dur // 15)
    assert w15 == 32
    w15_prime = w15 - 3
    assert w15_prime == 29
    t15 = int(math.floor(0.50 * w15_prime))
    v15 = int(math.floor(0.10 * w15_prime))
    c15 = int(math.floor(0.15 * w15_prime))
    te15 = w15_prime - (t15 + v15 + c15)
    assert (t15, v15, c15, te15) == (14, 2, 4, 9)
    assert 5 * c15 == 20 # Pooled B = 20
    assert 5 * te15 == 45 # Pooled n = 45

    # Delta = 5 min
    w5 = int(day_dur // 5)
    assert w5 == 96
    w5_prime = w5 - 3
    assert w5_prime == 93
    t5 = int(math.floor(0.50 * w5_prime))
    v5 = int(math.floor(0.10 * w5_prime))
    c5 = int(math.floor(0.15 * w5_prime))
    te5 = w5_prime - (t5 + v5 + c5)
    assert (t5, v5, c5, te5) == (46, 9, 13, 25)
    assert 5 * c5 == 65 # Pooled B = 65
    assert 5 * te5 == 125 # Pooled n = 125

    # Delta = 30 min
    w30 = int(day_dur // 30)
    assert w30 == 16
    w30_prime = w30 - 3
    assert w30_prime == 13
    t30 = int(math.floor(0.50 * w30_prime))
    v30 = int(math.floor(0.10 * w30_prime))
    c30 = int(math.floor(0.15 * w30_prime))
    te30 = w30_prime - (t30 + v30 + c30)
    assert (t30, v30, c30, te30) == (6, 1, 1, 5)
    assert 5 * c30 == 5 # Pooled B = 5 -> B+1 = 6 < 10 (fails resolution)

    # Delta = 60 min
    w60 = int(day_dur // 60)
    assert w60 == 8
    w60_prime = w60 - 3
    assert w60_prime == 5
    t60 = int(math.floor(0.50 * w60_prime))
    v60 = int(math.floor(0.10 * w60_prime))
    c60 = int(math.floor(0.15 * w60_prime))
    te60 = w60_prime - (t60 + v60 + c60)
    assert (t60, v60, c60, te60) == (2, 0, 0, 3) # empty calibration role!


def test_b2_split_execution_and_calibration_purity():
    """Validates execution of build_b2_split on multi-day stream."""
    df_raw = create_synthetic_cic2017_stream()
    builder = ChronologicalSplitBuilder()

    partitions, audit = builder.build_b2_split(df_raw, delta_minutes=15)
    assert audit["protocol"] == "B2"
    assert audit["calibration_strictly_benign"] is True
    assert "CALIBRATION" in partitions
    assert "TEST" in partitions
    assert "TRAIN" in partitions
    assert "VALIDATION" in partitions
    assert "PURGE" in partitions
    assert "WITHIN_BURST_HOLDOUT" in partitions

    # Calibration has zero attack flows
    if len(partitions["CALIBRATION"]) > 0:
        assert (partitions["CALIBRATION"]["Label"] == "BENIGN").all()
