"""
Synthetic Test Suite for B2-4 Attack Channel Support Audit (Gate 3).
Validates support tier classification, holdout subtraction, and policy exclusions.
"""

import json
import os
import pandas as pd
import pytest

from src.support_audit import (
    audit_b2_4_support,
    audit_from_dataframe,
    classify_channel_tier,
    CANONICAL_B2_RAW_TRAIN_COUNTS,
    CANONICAL_B2_HOLDOUT_COUNTS,
    B2SupportAuditReport
)


def test_canonical_b2_support_classification():
    """Validates canonical B2-4 channel tiers and active class head designations."""
    report = audit_b2_4_support()

    # Active channels: exactly 6
    assert set(report.active_attack_channels) == {
        "FTP-BRUTE", "DOS-SLOWLORIS", "DOS-SLOWHTTPTEST", "DOS-GOLDENEYE", "WEB", "BOT"
    }

    # Tier A: effective >= 5000
    assert set(report.tier_a_channels) == {"FTP-BRUTE", "DOS-GOLDENEYE"}

    # Tier B: 1000 <= effective < 5000
    assert set(report.tier_b_channels) == {"DOS-SLOWLORIS", "DOS-SLOWHTTPTEST", "WEB", "BOT"}

    # Tier C: effective < 1000
    assert set(report.tier_c_channels) == {"SSH-BRUTE", "DDOS", "PORTSCAN", "EXCLUDED-TINY"}

    # Policy excluded: DoS Hulk
    assert report.policy_excluded_channels == ["DOS-HULK"]


def test_dos_hulk_policy_exclusion():
    """
    Validates that DoS Hulk is strictly excluded by policy (Correction 4)
    regardless of raw flow volume.
    """
    tier, status, treatment = classify_channel_tier(
        channel_name="DOS-HULK",
        raw_train_flows=231073,
        within_burst_holdout_flows=46214,
        policy_excluded=True
    )

    assert tier == "POLICY_EXCLUDED"
    assert status == "EXCLUDED"
    assert "generator defect" in treatment


def test_tier_boundaries():
    """Validates exact threshold boundary behavior for Tier A, B, and C."""
    # 5,000 effective -> Tier A
    tier, status, _ = classify_channel_tier("TEST-A", 6250, 1250)  # effective = 5000
    assert tier == "TIER_A"
    assert status == "ACTIVE"

    # 4,999 effective -> Tier B
    tier, status, _ = classify_channel_tier("TEST-B-HIGH", 6249, 1250)  # effective = 4999
    assert tier == "TIER_B"
    assert status == "ACTIVE"

    # 1,000 effective -> Tier B
    tier, status, _ = classify_channel_tier("TEST-B-LOW", 1250, 250)  # effective = 1000
    assert tier == "TIER_B"
    assert status == "ACTIVE"

    # 999 effective -> Tier C
    tier, status, _ = classify_channel_tier("TEST-C", 1249, 250)  # effective = 999
    assert tier == "TIER_C"
    assert status == "EXCLUDED"


def test_audit_from_synthetic_dataframe():
    """Validates computing support audit directly from a synthetic DataFrame."""
    records = []
    # 7,000 flows of Attack1 (holdout 20% = 1400 -> 5600 effective -> Tier A)
    for _ in range(7000):
        records.append({"Label": "FTP-Patator"})
    # 2,000 flows of Attack2 (holdout 20% = 400 -> 1600 effective -> Tier B)
    for _ in range(2000):
        records.append({"Label": "Web Attack \x96 Brute Force"})
    # 500 flows of Attack3 (holdout 20% = 100 -> 400 effective -> Tier C)
    for _ in range(500):
        records.append({"Label": "SSH-Patator"})

    df = pd.DataFrame(records)
    report = audit_from_dataframe(df)

    assert "FTP-BRUTE" in report.tier_a_channels
    assert "WEB" in report.tier_b_channels
    assert "SSH-BRUTE" in report.tier_c_channels


def test_verification_against_deliverable_b2():
    """Validates that generated audit matches deliverables/phase_A/support_audit_B2.json."""
    deliverable_path = "deliverables/phase_A/support_audit_B2.json"
    if os.path.exists(deliverable_path):
        with open(deliverable_path, "r", encoding="utf-8") as f:
            deliverable = json.load(f)
        
        report = audit_b2_4_support()
        assert report.split_protocol == deliverable["split_protocol"]
        assert report.active_attack_channels == deliverable["active_attack_channels"]
        assert report.tier_a_channels == deliverable["tier_a_channels"]
        assert report.tier_b_channels == deliverable["tier_b_channels"]
        assert report.tier_c_channels == deliverable["tier_c_channels"]
        assert report.policy_excluded_channels == deliverable["policy_excluded_channels"]
