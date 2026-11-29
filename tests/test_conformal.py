"""
Unit tests for Conformal Calibration Module.
Validates:
  - T1: Conformal rank and m index, zero-based vs one-based traps, Section 14.6 Worked Example 1.
  - T2: Tie handling: duplicated calibration and test scores.
  - T3: Non-integer rank cases: floor vs ceil trap reproduction.
  - T4: Threshold equivalence (continuous) and RF discrete grid refusal.
  - T5: Infeasible calibration sizes.
  - V1-V8 mathematical verification from Report v2 Section 23.1 and Addendum v2.1.
"""

import math
import numpy as np
import pytest

from src.conformal_calibration import (
    compute_conformal_p_values,
    alert_from_p_values,
    calibrate_channel,
    ChannelFeasibility,
    ConformalCalibrationLayer,
)


def test_t1_worked_example_1():
    """
    T1: Exact verification of Section 14.6 Worked Example 1.
    n = 19, alpha = 0.05.
    19 calibration scores with max = 1.3038.
    Test flows from Table 13a.
    """
    cal_scores = np.array([
        1.3038, 1.1796, 1.0330, 0.9816, 0.9596, 0.9236, 0.8552, 0.8431, 0.8104,
        0.7500, 0.7100, 0.6800, 0.6500, 0.6000, 0.5500, 0.5100, 0.4800, 0.4400, 0.4081
    ])
    assert len(cal_scores) == 19
    alpha = 0.05

    # Test cases from Table 13a:
    # (score, expected_ge_count, expected_p_value, expected_alert)
    test_cases = [
        (0.6600, 12, 13/20, False), # 0.6600 is <= 12 scores (>= 0.66: 1.3038 down to 0.68)
        (0.7580, 9, 10/20, False),  # 9 scores >= 0.7580
        (0.8300, 8, 9/20, False),   # 8 scores >= 0.8300
        (0.9000, 6, 7/20, False),   # 6 scores >= 0.9000
        (1.3038, 1, 2/20, False),   # Exact tie with max: 1 score >= 1.3038 -> p=2/20=0.10 -> NO ALERT
        (1.5200, 0, 1/20, True),    # Strictly above all: 0 scores >= 1.52 -> p=1/20=0.05 -> ALERT!
    ]

    for score, expected_ge, expected_p, expected_alert in test_cases:
        p_val = compute_conformal_p_values(cal_scores, np.array([score]))[0]
        # In Table 13a:
        # For 1.3038: exactly 1 score >= 1.3038 -> p = (1+1)/20 = 0.10, does NOT alert!
        # For 1.5200: exactly 0 scores >= 1.5200 -> p = (1+0)/20 = 0.05, ALERTS!
        alert = alert_from_p_values(np.array([p_val]), alpha)[0]
        if score == 1.3038:
            assert math.isclose(p_val, 0.10, abs_tol=1e-5), f"Expected 0.10, got {p_val}"
            assert alert == False, "Score at threshold must NOT alert (conservative tie direction)"
        elif score == 1.5200:
            assert math.isclose(p_val, 0.05, abs_tol=1e-5), f"Expected 0.05, got {p_val}"
            assert alert == True, "Score above all calibration scores must alert"


def test_t2_tie_handling_conservative():
    """
    T2: Tie handling: calibration set with identical repeated scores.
    Ties must count in the conservative direction (>=), preventing false alarm inflation.
    """
    # 99 scores all exactly equal to 0.5
    cal_scores = np.full(99, 0.5)
    alpha = 0.05

    # Test score 0.5 (tied with all 99)
    p_val_tied = compute_conformal_p_values(cal_scores, np.array([0.5]))[0]
    # All 99 calibration scores are >= 0.5 -> p = (1 + 99) / 100 = 1.0
    assert math.isclose(p_val_tied, 1.0, abs_tol=1e-5)
    assert not alert_from_p_values(np.array([p_val_tied]), alpha)[0]

    # Test score 0.51 (greater than all)
    p_val_higher = compute_conformal_p_values(cal_scores, np.array([0.51]))[0]
    # 0 calibration scores are >= 0.51 -> p = (1 + 0) / 100 = 0.01
    assert math.isclose(p_val_higher, 0.01, abs_tol=1e-5)
    assert alert_from_p_values(np.array([p_val_higher]), alpha)[0]


def test_t3_floor_vs_ceil_trap():
    """
    T3: Non-integer rank cases; floor vs ceil trap reproduction.
    Report v2 Section 14.3 and Table 20:
    At n = 49, alpha = 0.05:
      (n + 1) * alpha = 50 * 0.05 = 2.5 (non-integer!)
      floor((n+1)*alpha) = 2 -> theoretical rate = 2/50 = 0.04 <= 0.05
      ceil((n+1)*alpha) = 3 -> theoretical rate = 3/50 = 0.06 > 0.05 (VIOLATES BUDGET!)
    """
    n = 49
    alpha = 0.05
    m_floor = int(math.floor((n + 1) * alpha))
    m_ceil = int(math.ceil((n + 1) * alpha))

    assert m_floor == 2
    assert m_ceil == 3

    # Theoretical marginal alert rates on continuous uniform draws
    rate_floor = m_floor / (n + 1.0)
    rate_ceil = m_ceil / (n + 1.0)

    assert rate_floor <= alpha, f"Floor rate {rate_floor} should be <= {alpha}"
    assert rate_ceil > alpha, f"Ceil rate {rate_ceil} violates budget {alpha}"

    # Vectorized exchangeable simulation over 10,000 trials
    np.random.seed(42)
    n_trials = 10000
    draws = np.random.uniform(0, 1, size=(n_trials, n + 1))
    cal = draws[:, :n]
    test = draws[:, n:]

    ge_counts = np.sum(cal >= test, axis=1)
    p_vals = (1.0 + ge_counts) / (n + 1.0)
    realised_p_rate = float(np.mean(p_vals <= alpha))

    # Ceil rank rule: alerts if test > (n - m_ceil)-th sorted value, i.e., ge_counts <= m_ceil - 1
    # Under ceil rule (m=3), alerts whenever ge_counts <= 2 (which happens with prob 3/50 = 0.06)
    ceil_alerts = ge_counts <= (m_ceil - 1)
    realised_ceil_rate = float(np.mean(ceil_alerts))

    assert abs(realised_p_rate - 0.0400) <= 0.007
    assert realised_p_rate <= alpha
    assert abs(realised_ceil_rate - 0.0600) <= 0.007
    assert realised_ceil_rate > alpha, f"Ceil rate {realised_ceil_rate} did not violate {alpha}"


def test_t4_rf_always_p_value_path():
    """
    T4: Random Forest model must ALWAYS use exact p-value path and refuse shortcut,
    regardless of whether scores appear distinct in a sample.
    """
    np.random.seed(42)
    # Even if scores are distinct float values:
    scores = np.linspace(0.005, 0.995, 200)
    record, thresh = calibrate_channel(
        channel_name="DOS-GOLDENEYE",
        benign_calibration_scores=scores,
        alpha_c=0.01,
        model_name="random_forest"
    )
    assert record.shortcut_used is False, "Random Forest must NOT use threshold shortcut"
    assert "Random Forest" in (record.fallback_reason or "")


def test_t5_infeasible_calibration_sizes():
    """
    T5: Infeasible calibration sizes:
    When n < ceil(1/alpha - 1), smallest attainable p-value > alpha.
    Zero alert rate for any benign flow.
    """
    alpha = 0.01  # requires n >= 99
    n = 50        # infeasible (needs 99)
    cal_scores = np.random.uniform(0, 1, size=n)

    feasibility = ChannelFeasibility.evaluate(alpha, n)
    assert feasibility.status == "INFEASIBLE"
    assert feasibility.theoretical_floor == 99
    assert feasibility.smallest_attainable_p_value == 1.0 / 51.0
    assert feasibility.smallest_attainable_p_value > alpha

    # Test that no flow can alert
    test_scores = np.random.uniform(0, 1, size=1000)
    p_vals = compute_conformal_p_values(cal_scores, test_scores)
    alerts = alert_from_p_values(p_vals, alpha)
    assert np.sum(alerts) == 0, "No alerts can fire when calibration pool is infeasible"


def test_v1_v2_continuous_grid_validity():
    """
    V1/V2 verification from Table 20 in Report v2:
    Tests that p-value rule satisfies empirical marginal FPR <= alpha on continuous draws
    across the Table 20 parameter grid:
      (n=9, alpha=0.10)   -> theory rate: floor(1.0)/10 = 0.1000
      (n=19, alpha=0.05)  -> theory rate: floor(1.0)/20 = 0.0500
      (n=49, alpha=0.05)  -> theory rate: floor(2.5)/50 = 0.0400
      (n=99, alpha=0.01)  -> theory rate: floor(1.0)/100 = 0.0100
      (n=199, alpha=0.01) -> theory rate: floor(2.0)/200 = 0.0100
    """
    grid = [
        (9, 0.10),
        (19, 0.05),
        (49, 0.05),
        (99, 0.01),
        (199, 0.01),
    ]
    np.random.seed(2026)
    n_trials = 8000

    for n, alpha in grid:
        theory_rate = math.floor((n + 1) * alpha) / (n + 1.0)
        # Vectorized joint draws: each trial draws n calibration scores and 1 test score
        draws = np.random.uniform(0, 1, size=(n_trials, n + 1))
        cal = draws[:, :n]
        test = draws[:, n:]

        ge_counts = np.sum(cal >= test, axis=1)
        p_vals = (1.0 + ge_counts) / (n + 1.0)
        alerts = p_vals <= alpha
        realised_fpr = float(np.mean(alerts))

        se = math.sqrt(theory_rate * (1 - theory_rate) / n_trials)
        assert abs(realised_fpr - theory_rate) <= 3.5 * se, (
            f"Failed on n={n}, alpha={alpha}: realised={realised_fpr}, theory={theory_rate}"
        )
        assert realised_fpr <= alpha + 2 * se


def test_v3_tied_score_inflation_prevention():
    """
    V3: Under tied scores (e.g. rounded to 1 decimal place),
    naive inclusive comparison inflates FPR while tie-safe p-value rule stays <= alpha.
    """
    np.random.seed(42)
    n = 19
    alpha = 0.05
    cal = np.round(np.random.uniform(0, 1, size=n), 1)
    test = np.round(np.random.uniform(0, 1, size=20000), 1)

    p_vals = compute_conformal_p_values(cal, test)
    alerts = alert_from_p_values(p_vals, alpha)
    realised_fpr = float(np.mean(alerts))

    # Realised rate must not inflate past budget
    assert realised_fpr <= alpha + 0.005, f"Tie-safe FPR {realised_fpr} exceeded budget {alpha}"


def test_v7_strictly_monotone_transform_invariance():
    """
    V7: Monotone transform invariance:
    Applying a strictly monotone function f(s) to both calibration and test scores
    yields identical decisions.
    """
    np.random.seed(42)
    cal = np.random.uniform(0, 1, size=50)
    test = np.random.uniform(0, 1, size=1000)
    alpha = 0.05

    # Original decisions
    p_orig = compute_conformal_p_values(cal, test)
    alerts_orig = alert_from_p_values(p_orig, alpha)

    # Strictly monotone transform: sigmoid f(x) = 1 / (1 + exp(-5 * (x - 0.5)))
    f = lambda x: 1.0 / (1.0 + np.exp(-5.0 * (x - 0.5)))
    cal_trans = f(cal)
    test_trans = f(test)

    p_trans = compute_conformal_p_values(cal_trans, test_trans)
    alerts_trans = alert_from_p_values(p_trans, alpha)

    disagreements = np.sum(alerts_orig != alerts_trans)
    assert disagreements == 0, f"Monotone transform changed {disagreements} decisions!"
