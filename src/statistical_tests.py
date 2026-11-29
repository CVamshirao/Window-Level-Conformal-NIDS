"""
Statistical Inference, Bootstrap, and Staleness Testing Module.
Dissertation: Per-Attack-Type False-Alarm Budgets by Split-Conformal Calibration
              for Flow-Based Network Intrusion Detection

Authority:
  - Addendum v2.1 (Correction 3: Dependence, Exchangeability Unit and Bootstrap Uncertainty)
  - Methodology Report v2 (Section 18, 23.2, 23.3: Pseudo-replication caveat)
"""

from dataclasses import dataclass
import math
from typing import Any, Dict, List, Optional, Tuple
import numpy as np
from scipy import stats

from src.metrics import ConfidenceInterval, compute_wilson_ci, compute_moving_block_bootstrap_ci


@dataclass
class StalenessAuditResult:
    channel_name: str
    observed_fpr: float
    budget_alpha: float
    interval_method: str
    ci_lower: float
    ci_upper: float
    is_stale: bool
    num_blocks: int
    note: str


def evaluate_channel_staleness(
    binary_indicator_series: np.ndarray,
    budget_alpha: float,
    channel_name: str,
    block_length_flows: int = 300,
    confidence_level: float = 0.95
) -> StalenessAuditResult:
    """
    Evaluates whether a detection channel is stale according to Addendum v2.1 Correction 3:
      - Primary: Moving-block bootstrap over time-ordered benign flows.
      - Staleness declared ONLY when point estimate > alpha_c AND one-sided 95% lower bound > alpha_c.
      - Fallback: If fewer than 30 usable time blocks are available, fallback to Wilson lower bound
        with the documented pseudo-replication caveat.
    """
    arr = np.asarray(binary_indicator_series, dtype=np.float64)
    n = len(arr)
    num_blocks = n // block_length_flows if block_length_flows > 0 else 0
    obs_fpr = float(np.mean(arr)) if n > 0 else 0.0

    if num_blocks >= 30:
        # Use moving-block bootstrap
        ci = compute_moving_block_bootstrap_ci(
            arr,
            block_size=block_length_flows,
            n_resamples=1000,
            confidence_level=confidence_level
        )
        method = f"moving_block_bootstrap ({num_blocks} blocks)"
        note = "Primary dependence-aware moving-block bootstrap."
    else:
        # Fallback to Wilson score interval
        successes = int(np.sum(arr))
        ci = compute_wilson_ci(successes, n, confidence_level=confidence_level)
        method = f"wilson_fallback (insufficient blocks: {num_blocks} < 30)"
        note = "Documented fallback due to < 30 time blocks; carries pseudo-replication caveat."

    is_stale = (obs_fpr > budget_alpha) and (ci.lower > budget_alpha)

    return StalenessAuditResult(
        channel_name=channel_name,
        observed_fpr=obs_fpr,
        budget_alpha=budget_alpha,
        interval_method=method,
        ci_lower=ci.lower,
        ci_upper=ci.upper,
        is_stale=is_stale,
        num_blocks=num_blocks,
        note=note
    )


def paired_block_bootstrap_delta(
    series_frozen: np.ndarray,
    series_recalibrated: np.ndarray,
    block_size: int = 300,
    n_resamples: int = 1000
) -> ConfidenceInterval:
    """
    Paired block bootstrap on identical test flows to measure delta (FPR_frozen - FPR_recalibrated).
    """
    if len(series_frozen) != len(series_recalibrated):
        raise ValueError("Series lengths must match for paired bootstrap.")

    delta_series = np.asarray(series_frozen, dtype=np.float64) - np.asarray(series_recalibrated, dtype=np.float64)
    return compute_moving_block_bootstrap_ci(delta_series, block_size=block_size, n_resamples=n_resamples)
