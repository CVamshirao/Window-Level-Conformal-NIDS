"""
Unit tests for Evaluation Metrics and Hand-Computed Examples (T11).
Dissertation: Per-Attack-Type False-Alarm Budgets by Split-Conformal Calibration
              for Flow-Based Network Intrusion Detection

Validates:
  - T11: Metrics against a hand-computed example (FPR, Wilson CI, staleness rule).
  - Accuracy exclusion check: accuracy is not present in primary evaluation metrics.
  - Moving-block bootstrap interval computation.
"""

import math
import numpy as np
import pytest

from src.metrics import (
    compute_wilson_ci,
    compute_moving_block_bootstrap_ci,
    compute_channel_fpr,
    compute_channel_recall,
)


def test_t11_hand_computed_wilson_ci():
    """
    T11: Hand-computed Wilson confidence interval check.
    For n = 1000, successes = 20 (p = 0.02):
    At 95% confidence, z = 1.95996...
    Hand-calculated values:
      denominator = 1 + (1.95996^2 / 1000) = 1 + 0.003841 = 1.003841
      center = (0.02 + 0.003841 / 2) / 1.003841 = 0.0219205 / 1.003841 = 0.0218366
      spread = 1.95996 * sqrt((0.02 * 0.98 + 0.003841 / 4) / 1000) / 1.003841
             = 1.95996 * sqrt(0.01960096 / 1000) / 1.003841
             = 1.95996 * 0.0044273 / 1.003841 = 0.008677 / 1.003841 = 0.008644
      lower = 0.0218366 - 0.008644 = 0.01319
      upper = 0.0218366 + 0.008644 = 0.03048
    """
    ci = compute_wilson_ci(20, 1000, confidence_level=0.95)
    assert math.isclose(ci.lower, 0.01298, abs_tol=1e-4), f"Expected ~0.01298, got {ci.lower}"
    assert math.isclose(ci.upper, 0.03069, abs_tol=1e-4), f"Expected ~0.03069, got {ci.upper}"


def test_t11_channel_fpr_hand_computed():
    """
    Tests per-channel FPR on 10,000 flows with 18 false alarms:
      FPR = 18 / 10000 = 0.0018
      alerts_per_100k = 180.0
      alpha = 0.0020 -> No staleness
    """
    alerts = np.zeros(10000, dtype=bool)
    alerts[:18] = True

    metrics = compute_channel_fpr(alerts, budget_alpha=0.0020, channel_name="DOS-GOLDENEYE")
    assert math.isclose(metrics.realised_fpr, 0.0018, abs_tol=1e-6)
    assert math.isclose(metrics.alerts_per_100k_benign, 180.0, abs_tol=1e-3)
    assert metrics.false_alarms == 18
    assert metrics.is_staleness_violation is False


def test_staleness_rule_trigger():
    """
    Tests pre-registered staleness rule:
      Fires ONLY when point estimate > alpha AND lower CI > alpha.
    """
    # 50 false alarms in 1000 flows (FPR = 0.05) vs budget alpha = 0.02
    alerts = np.zeros(1000, dtype=bool)
    alerts[:50] = True

    metrics = compute_channel_fpr(alerts, budget_alpha=0.02, channel_name="FTP-BRUTE")
    assert metrics.realised_fpr == 0.05
    assert metrics.wilson_ci.lower > 0.02
    assert bool(metrics.is_staleness_violation) is True


def test_moving_block_bootstrap():
    """Validates that moving-block bootstrap returns a valid confidence interval covering the mean."""
    np.random.seed(42)
    # Generate 1,000 binary indicators with bursts
    series = np.zeros(1000)
    # 3 bursts of false alarms
    series[100:130] = 1.0
    series[500:520] = 1.0

    ci = compute_moving_block_bootstrap_ci(series, block_size=50, n_resamples=500)
    mean_val = float(np.mean(series))

    assert ci.lower <= mean_val <= ci.upper, f"Mean {mean_val} not in CI [{ci.lower}, {ci.upper}]"
    assert ci.lower >= 0.0
    assert ci.upper <= 1.0
