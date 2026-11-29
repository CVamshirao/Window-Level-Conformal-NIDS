"""
Synthetic Test Suite for B2-4 Four-Role Within-Day Temporal Split.
Validates integerisation, session reassembly, calibration purity, and 20% holdout.
"""

from datetime import datetime, timedelta
import pandas as pd
import pytest

from phase4_confirmatory.nids_window.day_split_b2_4 import (
    compute_b2_4_integerisation,
    generate_b2_4_window_roles,
    split_day_b2_4,
    DaySplitB2_4,
    B2_4_DayIntegerisation
)


def test_b2_4_integerisation_15min_canonical():
    """Validates B2-4 integerisation for Delta=15 across all five canonical days."""
    canonical_days = {
        "Monday": 485.6,
        "Tuesday": 487.0,
        "Wednesday": 508.0,
        "Thursday": 485.0,
        "Friday": 483.0
    }
    
    # Monday: W=32, W'=29, 14/2/4/9
    mon = compute_b2_4_integerisation(canonical_days["Monday"], delta_minutes=15, day_name="Monday")
    assert mon.complete_windows_W == 32
    assert mon.post_purge_W_prime == 29
    assert mon.train_windows == 14
    assert mon.val_windows == 2
    assert mon.cal_windows_nominal == 4
    assert mon.test_windows_n == 9
    assert mon.purge_windows == 3

    # Wednesday: W=33, W'=30, 15/3/4/8
    wed = compute_b2_4_integerisation(canonical_days["Wednesday"], delta_minutes=15, day_name="Wednesday")
    assert wed.complete_windows_W == 33
    assert wed.post_purge_W_prime == 30
    assert wed.train_windows == 15
    assert wed.val_windows == 3
    assert wed.cal_windows_nominal == 4
    assert wed.test_windows_n == 8
    assert wed.purge_windows == 3

    # Friday: W=32, W'=29, 14/2/4/9
    fri = compute_b2_4_integerisation(canonical_days["Friday"], delta_minutes=15, day_name="Friday")
    assert fri.complete_windows_W == 32
    assert fri.post_purge_W_prime == 29
    assert fri.train_windows == 14
    assert fri.val_windows == 2
    assert fri.cal_windows_nominal == 4
    assert fri.test_windows_n == 9

    # Corpus Totals
    all_integ = [compute_b2_4_integerisation(dur, delta_minutes=15, day_name=day) for day, dur in canonical_days.items()]
    total_train = sum(d.train_windows for d in all_integ)
    total_purge = sum(d.purge_windows for d in all_integ)
    total_val = sum(d.val_windows for d in all_integ)
    total_cal = sum(d.cal_windows_nominal for d in all_integ)
    total_test = sum(d.test_windows_n for d in all_integ)
    total_complete = sum(d.complete_windows_W for d in all_integ)

    assert total_train == 71
    assert total_purge == 15
    assert total_val == 11
    assert total_cal == 20
    assert total_test == 44
    assert total_complete == 161


def test_b2_4_integerisation_candidate_deltas():
    """
    Validates integerisation calculation for candidate window lengths matching
    frozen Table 16-1 (W' = W - 3, reserving 1 window per boundary = 3 purge windows total).
    """
    # 5 min on Monday (485.6 min): W = floor(485.6 / 5) = 97
    # Frozen Table 16-1 reserves 3 purge windows total: W' = 97 - 3 = 94
    # n_train = floor(0.50 * 94) = 47
    # n_val = floor(0.10 * 94) = 9
    # n_cal = floor(0.15 * 94) = 14
    # n_test = 94 - (47 + 9 + 14) = 24
    res_5 = compute_b2_4_integerisation(485.6, delta_minutes=5, day_name="Monday")
    assert res_5.complete_windows_W == 97
    assert res_5.purge_windows == 3
    assert res_5.post_purge_W_prime == 94
    assert res_5.train_windows == 47
    assert res_5.val_windows == 9
    assert res_5.cal_windows_nominal == 14
    assert res_5.test_windows_n == 24

    # 30 min on Monday (485.6 min): W = floor(485.6 / 30) = 16
    # W' = 16 - 3 = 13
    # n_train = floor(0.50 * 13) = 6
    # n_val = floor(0.10 * 13) = 1
    # n_cal = floor(0.15 * 13) = 1
    # n_test = 13 - (6 + 1 + 1) = 5
    res_30 = compute_b2_4_integerisation(485.6, delta_minutes=30, day_name="Monday")
    assert res_30.complete_windows_W == 16
    assert res_30.purge_windows == 3
    assert res_30.post_purge_W_prime == 13
    assert res_30.train_windows == 6
    assert res_30.val_windows == 1
    assert res_30.cal_windows_nominal == 1
    assert res_30.test_windows_n == 5


def test_session_reassembly_synthetic():
    """
    Validates that a multi-flow session starting in Window 1 and extending into Window 2
    is wholly assigned to Window 1 (no straddling across window boundaries).
    """
    base_time = datetime(2017, 7, 3, 9, 0, 0)
    
    # Session: 5-tuple matching, flow 1 at 09:14:45, flow 2 at 09:15:15 (gap 30s <= 60s timeout)
    # Window length 15 min => 09:14:45 is in Window 0, 09:15:15 would be in Window 1 if split independently.
    # But because it is part of the same session, both must receive assigned_role="TRAIN".
    # We add a flow at end of day to span full 480 minutes so integerisation produces standard 32 windows.
    df_synthetic = pd.DataFrame([
        {
            "Source IP": "192.168.1.10",
            "Destination IP": "10.0.0.1",
            "Source Port": 50000,
            "Destination Port": 80,
            "Protocol": 6,
            "Timestamp": (base_time + timedelta(minutes=14, seconds=45)).strftime("%Y-%m-%d %H:%M:%S"),
            "Label": "BENIGN"
        },
        {
            "Source IP": "192.168.1.10",
            "Destination IP": "10.0.0.1",
            "Source Port": 50000,
            "Destination Port": 80,
            "Protocol": 6,
            "Timestamp": (base_time + timedelta(minutes=15, seconds=15)).strftime("%Y-%m-%d %H:%M:%S"),
            "Label": "BENIGN"
        },
        # Control flow: a different session starting in Window 1 (at 09:16:00)
        {
            "Source IP": "192.168.1.99",
            "Destination IP": "10.0.0.1",
            "Source Port": 50001,
            "Destination Port": 80,
            "Protocol": 6,
            "Timestamp": (base_time + timedelta(minutes=16, seconds=0)).strftime("%Y-%m-%d %H:%M:%S"),
            "Label": "BENIGN"
        },
        # Anchor flow at 480 min to establish day duration
        {
            "Source IP": "192.168.1.1",
            "Destination IP": "10.0.0.1",
            "Source Port": 12345,
            "Destination Port": 80,
            "Protocol": 6,
            "Timestamp": (base_time + timedelta(minutes=480)).strftime("%Y-%m-%d %H:%M:%S"),
            "Label": "BENIGN"
        }
    ])

    splitter = DaySplitB2_4(delta_minutes=15, session_timeout_seconds=60)
    partitions, audit_meta = splitter.split_day(df_synthetic, day_name="Monday")

    train_df = partitions["TRAIN"]
    # All three test session flows fall into the first 14 windows (TRAIN role)
    assert len(train_df) == 3
    # Check session_start_time for the multi-flow session is identical
    s1_flows = train_df[train_df["Source IP"] == "192.168.1.10"]
    assert len(s1_flows) == 2
    assert s1_flows["session_start_time"].iloc[0] == s1_flows["session_start_time"].iloc[1]


def test_calibration_purity_enforcement():
    """
    Validates that attack flows occurring during calibration window interval
    are stripped out from CALIBRATION partition into CALIBRATION_DROPPED_ATTACKS.
    """
    base_time = datetime(2017, 7, 3, 8, 55, 58)
    # Calibration starts at window 18 (0-based) for Monday (14 train + 1 p1 + 2 val + 1 p2 = 18th window -> idx 18)
    cal_start = base_time + timedelta(minutes=18 * 15)
    
    records = []
    # 1 flow in TRAIN to establish start time at 08:55:58
    records.append({
        "Source IP": "192.168.1.1",
        "Destination IP": "10.0.0.1",
        "Source Port": 10000,
        "Destination Port": 80,
        "Protocol": 6,
        "Timestamp": base_time.strftime("%Y-%m-%d %H:%M:%S"),
        "Label": "BENIGN"
    })
    # Benign flows in CALIBRATION
    for i in range(10):
        t = cal_start + timedelta(minutes=2 + i)
        records.append({
            "Source IP": "192.168.1.2",
            "Destination IP": "10.0.0.1",
            "Source Port": 50000 + i,
            "Destination Port": 80,
            "Protocol": 6,
            "Timestamp": t.strftime("%Y-%m-%d %H:%M:%S"),
            "Label": "BENIGN"
        })
    # Contaminating attack flows in CALIBRATION
    for i in range(3):
        t = cal_start + timedelta(minutes=15 + i)
        records.append({
            "Source IP": "172.16.0.1",
            "Destination IP": "192.168.10.50",
            "Source Port": 40000 + i,
            "Destination Port": 80,
            "Protocol": 6,
            "Timestamp": t.strftime("%Y-%m-%d %H:%M:%S"),
            "Label": "DOS-GOLDENEYE"
        })
    # 1 flow in TEST to set duration
    records.append({
        "Source IP": "192.168.1.3",
        "Destination IP": "10.0.0.1",
        "Source Port": 20000,
        "Destination Port": 80,
        "Protocol": 6,
        "Timestamp": (base_time + timedelta(minutes=480)).strftime("%Y-%m-%d %H:%M:%S"),
        "Label": "BENIGN"
    })

    df = pd.DataFrame(records)
    partitions, audit_meta = split_day_b2_4(df, delta_minutes=15, day_name="Monday")

    cal_subset = partitions["CALIBRATION"]
    dropped = partitions["CALIBRATION_DROPPED_ATTACKS"]

    assert len(cal_subset) == 10
    assert (cal_subset["Label"] == "BENIGN").all()
    assert len(dropped) == 3
    assert (dropped["Label"] == "DOS-GOLDENEYE").all()


def test_within_burst_holdout_extraction():
    """
    Validates that the chronological last 20% of attack bursts in TRAIN
    are extracted as WITHIN_BURST_HOLDOUT.
    """
    base_t = datetime(2017, 7, 4, 8, 53, 0)
    records = []
    
    # 100 flows of FTP-BRUTE inside TRAIN (first 14 windows = 210 min)
    for i in range(100):
        t = base_t + timedelta(seconds=i * 60) # within first 100 minutes
        records.append({
            "Source IP": "172.16.0.1",
            "Destination IP": "192.168.10.50",
            "Source Port": 30000 + i,
            "Destination Port": 21,
            "Protocol": 6,
            "Timestamp": t.strftime("%Y-%m-%d %H:%M:%S"),
            "Label": "FTP-BRUTE"
        })
    
    # 1 benign flow at end of day to set duration to 480 min
    records.append({
        "Source IP": "192.168.1.1",
        "Destination IP": "10.0.0.1",
        "Source Port": 12345,
        "Destination Port": 80,
        "Protocol": 6,
        "Timestamp": (base_t + timedelta(minutes=480)).strftime("%Y-%m-%d %H:%M:%S"),
        "Label": "BENIGN"
    })

    df = pd.DataFrame(records)
    partitions, audit_meta = split_day_b2_4(df, delta_minutes=15, day_name="Tuesday", within_burst_ratio=0.20)

    train_retained = partitions["TRAIN"]
    holdout = partitions["WITHIN_BURST_HOLDOUT"]

    train_attacks = train_retained[train_retained["Label"] == "FTP-BRUTE"]
    assert len(train_attacks) == 80
    assert len(holdout) == 20
    assert train_attacks["Timestamp"].max() < holdout["Timestamp"].min()
