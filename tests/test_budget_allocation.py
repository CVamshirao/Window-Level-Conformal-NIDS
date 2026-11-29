"""
Unit tests for Budget Allocation Module.
Validates:
  - T12: Joint budget allocation sums, union bound on correlated channels.
  - S1 primary allocation weights from Addendum Table A10-1.
  - Section 16.1 Table 13b Worked Example 2 (infeasible channel reallocation).
"""

import math
import numpy as np
import pytest

from src.budget_allocation import (
    allocate_uniform,
    allocate_severity_weighted,
    BudgetAllocationResult,
)
from src.conformal_calibration import ConformalCalibrationLayer


def test_uniform_allocation_sums_and_floors():
    """Validates uniform allocation sums to alpha_joint and computes correct floors."""
    channels = ["DOS-GOLDENEYE", "DOS-SLOWLORIS", "DOS-SLOWHTTPTEST", "FTP-BRUTE", "SSH-BRUTE"]
    res = allocate_uniform(channels, alpha_joint=0.01)

    assert res.is_valid
    assert math.isclose(res.sum_alpha, 0.01, abs_tol=1e-7)
    assert len(res.channel_budgets) == 5
    for ch in channels:
        assert math.isclose(res.channel_budgets[ch], 0.002, abs_tol=1e-7)
        info = res.details[ch]
        # Theoretical floor: ceil(1/0.002 - 1) = ceil(500 - 1) = 499
        assert info.theoretical_min_pool == 499
        # Practical floor: ceil(10/0.002) = 5000
        assert info.practical_min_pool == 5000


def test_s1_severity_weighted_table_a10_1():
    """
    Validates S1 primary severity-weighted allocation from Addendum v2.1 Table A10-1.
    Weights:
      DOS-GOLDENEYE: 1.0
      DOS-SLOWLORIS: 1.0
      DOS-SLOWHTTPTEST: 1.0
      FTP-BRUTE: 1.2
      SSH-BRUTE: 1.2
      Sum: 5.4
    Expected:
      DoS: alpha_c = 1.0 * 0.01 / 5.4 = 0.00185... min pool = 539
      Brute: alpha_c = 1.2 * 0.01 / 5.4 = 0.00222... min pool = 449
    """
    weights = {
        "DOS-GOLDENEYE": 1.0,
        "DOS-SLOWLORIS": 1.0,
        "DOS-SLOWHTTPTEST": 1.0,
        "FTP-BRUTE": 1.2,
        "SSH-BRUTE": 1.2
    }
    res = allocate_severity_weighted(weights, alpha_joint=0.01)

    assert res.is_valid
    assert math.isclose(res.sum_alpha, 0.01, abs_tol=1e-5)

    # Check DoS channels
    for ch in ["DOS-GOLDENEYE", "DOS-SLOWLORIS", "DOS-SLOWHTTPTEST"]:
        alpha = res.channel_budgets[ch]
        assert math.isclose(alpha, 0.00185185, abs_tol=1e-5)
        # ceil(1/0.00185185 - 1) = ceil(540 - 1) = 539
        assert res.details[ch].theoretical_min_pool == 539

    # Check Brute channels
    for ch in ["FTP-BRUTE", "SSH-BRUTE"]:
        alpha = res.channel_budgets[ch]
        assert math.isclose(alpha, 0.00222222, abs_tol=1e-5)
        # ceil(1/0.00222222 - 1) = ceil(450 - 1) = 449
        assert res.details[ch].theoretical_min_pool == 449


def test_worked_example_2_infeasibility_reallocation():
    """
    Section 16.1 Worked Example 2 from Methodology Report v2 (Table 13b):
    Four channels: alpha_joint = 0.05
    Weights: [0.020, 0.015, 0.010, 0.005]
    Pools: C1: 500, C2: 300, C3: 200, C4: 150
    Min pools: [49, 66, 99, 199] -> C4 needs 199 but has 150 -> INFEASIBLE.
    Resolution rule (ii):
      Raise C4 to smallest 4-decimal budget supported:
      ceil(1/151 * 10000)/10000 = 0.0067
      Excess (0.0067 - 0.0050 = 0.0017) taken from widest pool (C1):
      C1 becomes 0.0200 - 0.0017 = 0.0183
      Final budgets: [0.0183, 0.0150, 0.0100, 0.0067]
      Sum: 0.0500 exact!
    """
    weights = {"C1": 0.020, "C2": 0.015, "C3": 0.010, "C4": 0.005}
    pool_sizes = {"C1": 500, "C2": 300, "C3": 200, "C4": 150}

    res = allocate_severity_weighted(
        weights=weights,
        alpha_joint=0.05,
        pool_sizes=pool_sizes,
        enforce_feasibility=True
    )

    assert res.is_valid
    assert res.reallocation_logged is True
    assert math.isclose(res.channel_budgets["C4"], 0.0067, abs_tol=1e-5)
    assert math.isclose(res.channel_budgets["C1"], 0.0183, abs_tol=1e-5)
    assert math.isclose(res.channel_budgets["C2"], 0.0150, abs_tol=1e-5)
    assert math.isclose(res.channel_budgets["C3"], 0.0100, abs_tol=1e-5)
    assert math.isclose(res.sum_alpha, 0.0500, abs_tol=1e-5)

    # After reallocation, all channels must be feasible
    for ch in ["C1", "C2", "C3", "C4"]:
        assert res.details[ch].feasible is True


def test_t12_union_bound_on_correlated_channels():
    """
    T12: Simulates 4 correlated channels under joint budget 0.05.
    Validates that P(at least one channel alerts) <= sum(alpha_c) <= alpha_joint.
    """
    np.random.seed(42)
    n_cal = 500
    n_test = 20000
    channels = ["C1", "C2", "C3", "C4"]
    alpha_joint = 0.05

    alloc = allocate_uniform(channels, alpha_joint=alpha_joint)
    alpha_c_map = alloc.channel_budgets

    # Generate correlated scores using shared latent factor
    latent_cal = np.random.uniform(0, 1, size=n_cal)
    latent_test = np.random.uniform(0, 1, size=n_test)

    cal_dict = {}
    test_dict = {}
    for ch in channels:
        noise_cal = np.random.uniform(0, 1, size=n_cal)
        noise_test = np.random.uniform(0, 1, size=n_test)
        # 70% shared latent, 30% idiosyncratic noise
        cal_dict[ch] = 0.7 * latent_cal + 0.3 * noise_cal
        test_dict[ch] = 0.7 * latent_test + 0.3 * noise_test

    layer = ConformalCalibrationLayer(channels, alpha_c_map)
    layer.fit(cal_dict)
    preds = layer.predict(test_dict)

    joint_rate = preds["joint_alert_rate"]
    sum_alpha = alloc.sum_alpha

    # Union bound: P(any alert) <= sum(alpha_c) = alpha_joint
    assert joint_rate <= sum_alpha + 0.005, (
        f"Joint alert rate {joint_rate} violated union bound {sum_alpha}"
    )
    # Expected number of firing channels <= sum(alpha_c)
    assert preds["expected_firing_channels"] <= sum_alpha + 0.005
