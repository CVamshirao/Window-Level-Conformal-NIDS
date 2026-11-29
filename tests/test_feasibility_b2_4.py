"""
Synthetic Test Suite for B2-4 Window Feasibility Audit across Candidate Deltas.
Validates resolution floor, efficiency floor, and role integrality floor.
"""

import pytest

from phase4_confirmatory.scripts.window_feasibility_audit_b2_4 import (
    audit_b2_4_window_feasibility,
    CANONICAL_DAY_DURATIONS,
    WindowLengthFeasibility,
    FeasibilityFloorResult
)


def test_feasibility_15min_primary():
    """
    Validates that Delta=15 minutes satisfies all three floors:
    - Resolution floor (B >= 9, B=14 clean retained)
    - Role integrality floor (n_cal >= 1, n_test >= 1 for all days)
    - Efficiency floor (mean flows per window sufficient)
    """
    report = audit_b2_4_window_feasibility(candidate_lengths=[15])
    delta_15 = report["candidate_lengths"]["15min"]

    assert delta_15["window_length_minutes"] == 15
    assert delta_15["role"] == "PRIMARY"
    assert delta_15["overall_status"] == "FEASIBLE"
    assert delta_15["resolution_floor"]["passed"] is True
    assert delta_15["role_integrality_floor"]["passed"] is True
    assert delta_15["efficiency_floor"]["passed"] is True
    assert delta_15["pooled_B_nominal"] == 20
    assert delta_15["pooled_B_clean"] == 14
    assert delta_15["tolerated_violations_k"] == 0


def test_feasibility_5min_sensitivity():
    """
    Validates that Delta=5 minutes satisfies all three floors and is designated
    as a FEASIBLE sensitivity evaluation arm.
    """
    report = audit_b2_4_window_feasibility(candidate_lengths=[5])
    delta_5 = report["candidate_lengths"]["5min"]

    assert delta_5["window_length_minutes"] == 5
    assert delta_5["role"] == "SENSITIVITY"
    assert delta_5["overall_status"] == "FEASIBLE"
    assert delta_5["resolution_floor"]["passed"] is True
    assert delta_5["role_integrality_floor"]["passed"] is True
    assert delta_5["efficiency_floor"]["passed"] is True
    assert delta_5["pooled_B_nominal"] == 69
    assert delta_5["pooled_B_clean"] >= 50


def test_feasibility_30min_infeasible():
    """
    Validates that Delta=30 minutes fails the resolution floor:
    B = 4 clean calibration windows, so B + 1 = 5 < 10 (fails delta_joint=0.10).
    """
    report = audit_b2_4_window_feasibility(candidate_lengths=[30])
    delta_30 = report["candidate_lengths"]["30min"]

    assert delta_30["window_length_minutes"] == 30
    assert delta_30["role"] == "SENSITIVITY"
    assert delta_30["overall_status"] == "INFEASIBLE"
    assert delta_30["resolution_floor"]["passed"] is False
    assert "Fails resolution floor" in delta_30["rationale"]


def test_feasibility_60min_escalation_only():
    """
    Validates that Delta=60 minutes fails both resolution and role integrality floors:
    B = 0 clean calibration windows (resolution fails), and n_cal=0 on 7-hour days (integrality fails).
    """
    report = audit_b2_4_window_feasibility(candidate_lengths=[60])
    delta_60 = report["candidate_lengths"]["60min"]

    assert delta_60["window_length_minutes"] == 60
    assert delta_60["role"] == "ESCALATION_ONLY"
    assert delta_60["overall_status"] == "INFEASIBLE"
    assert delta_60["resolution_floor"]["passed"] is False
    assert delta_60["role_integrality_floor"]["passed"] is False


def test_full_feasibility_audit_report():
    """Validates the full feasibility audit suite across all four candidate deltas."""
    report = audit_b2_4_window_feasibility(candidate_lengths=[5, 15, 30, 60])
    
    assert report["primary_window_length_minutes"] == 15
    assert len(report["candidate_lengths"]) == 4
    assert report["candidate_lengths"]["15min"]["overall_status"] == "FEASIBLE"
    assert report["candidate_lengths"]["5min"]["overall_status"] == "FEASIBLE"
    assert report["candidate_lengths"]["30min"]["overall_status"] == "INFEASIBLE"
    assert report["candidate_lengths"]["60min"]["overall_status"] == "INFEASIBLE"
