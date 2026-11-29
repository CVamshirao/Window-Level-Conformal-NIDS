"""
Evaluation Metrics and Statistical Uncertainty Module.
Dissertation: Per-Attack-Type False-Alarm Budgets by Split-Conformal Calibration
              for Flow-Based Network Intrusion Detection

Authority:
  - Methodology Report v2 (Section 21: Table 18)
  - Addendum v2.1 (Correction 3: Dependence, Exchangeability Unit and Bootstrap Uncertainty)

Key Rules:
  - Accuracy is strictly banned from main results tables (prevalences > 80% make it misleading).
  - Primary intervals: Moving-block bootstrap (5-min blocks) over time-ordered benign flows.
  - Wilson score interval is retained as secondary/descriptive with pseudo-replication caveat.
  - Staleness rule: point estimate > alpha_c AND one-sided 95% lower bootstrap bound > alpha_c.
"""

from dataclasses import dataclass, asdict
import math
from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np
from scipy import stats


@dataclass
class ConfidenceInterval:
    lower: float
    upper: float
    confidence_level: float = 0.95
    method: str = "wilson"


def compute_wilson_ci(
    successes: int,
    total: int,
    confidence_level: float = 0.95
) -> ConfidenceInterval:
    """
    Computes Wilson score interval for a binomial proportion.
    Retained as secondary/descriptive with pseudo-replication caveat attached.
    """
    if total <= 0:
        return ConfidenceInterval(lower=0.0, upper=0.0, confidence_level=confidence_level, method="wilson")

    p = float(successes) / float(total)
    z = stats.norm.ppf(1.0 - (1.0 - confidence_level) / 2.0)
    z2 = z * z
    n = float(total)

    denominator = 1.0 + z2 / n
    center = (p + z2 / (2.0 * n)) / denominator
    spread = z * math.sqrt((p * (1.0 - p) + z2 / (4.0 * n)) / n) / denominator

    lower = float(max(0.0, center - spread))
    upper = float(min(1.0, center + spread))

    return ConfidenceInterval(
        lower=lower,
        upper=upper,
        confidence_level=confidence_level,
        method="wilson"
    )


def compute_moving_block_bootstrap_ci(
    time_series_indicators: np.ndarray,
    block_size: int = 300,
    n_resamples: int = 1000,
    confidence_level: float = 0.95
) -> ConfidenceInterval:
    """
    Moving-block bootstrap over time-ordered binary indicator series.
    Preserves short-range temporal dependence (e.g., bursts and scans).
    """
    arr = np.asarray(time_series_indicators, dtype=np.float64)
    n = len(arr)
    if n < block_size or n == 0:
        # Fallback to standard bootstrap if fewer than 1 block
        means = [np.mean(np.random.choice(arr, size=n, replace=True)) for _ in range(n_resamples)]
        alpha = 1.0 - confidence_level
        return ConfidenceInterval(
            lower=float(np.percentile(means, 100.0 * (alpha / 2.0))),
            upper=float(np.percentile(means, 100.0 * (1.0 - alpha / 2.0))),
            confidence_level=confidence_level,
            method="bootstrap_resample"
        )

    num_blocks = n - block_size + 1
    blocks = [arr[i : i + block_size] for i in range(num_blocks)]
    k = int(math.ceil(n / block_size))

    boot_means = []
    for _ in range(n_resamples):
        selected_idx = np.random.randint(0, num_blocks, size=k)
        sampled = np.concatenate([blocks[idx] for idx in selected_idx])[:n]
        boot_means.append(np.mean(sampled))

    alpha = 1.0 - confidence_level
    lower = float(np.percentile(boot_means, 100.0 * (alpha / 2.0)))
    upper = float(np.percentile(boot_means, 100.0 * (1.0 - alpha / 2.0)))

    return ConfidenceInterval(
        lower=max(0.0, lower),
        upper=min(1.0, upper),
        confidence_level=confidence_level,
        method="moving_block_bootstrap"
    )


@dataclass
class ChannelEvaluationMetrics:
    channel_name: str
    n_benign_tested: int
    false_alarms: int
    realised_fpr: float
    budget_alpha: float
    wilson_ci: ConfidenceInterval
    alerts_per_100k_benign: float
    is_staleness_violation: bool
    n_attack_tested: Optional[int] = None
    true_positives: Optional[int] = None
    recall: Optional[float] = None
    recall_ci: Optional[ConfidenceInterval] = None


@dataclass
class SystemEvaluationMetrics:
    joint_budget: float
    n_benign_flows: int
    joint_alert_count: int
    realised_joint_alert_rate: float
    union_bound_respected: bool
    expected_firing_channels: float
    per_channel_metrics: Dict[str, ChannelEvaluationMetrics]


def compute_channel_fpr(
    alerts_on_benign: np.ndarray,
    budget_alpha: float,
    channel_name: str
) -> ChannelEvaluationMetrics:
    """
    Computes per-channel realised false positive rate on benign test flows.
    """
    arr = np.asarray(alerts_on_benign, dtype=bool)
    n = len(arr)
    fps = int(np.sum(arr))
    fpr = float(fps) / float(n) if n > 0 else 0.0

    ci = compute_wilson_ci(fps, n)
    alerts_per_100k = fpr * 100000.0

    # Staleness rule: point estimate > alpha AND lower CI > alpha
    staleness = bool((fpr > budget_alpha) and (ci.lower > budget_alpha))

    return ChannelEvaluationMetrics(
        channel_name=channel_name,
        n_benign_tested=n,
        false_alarms=fps,
        realised_fpr=fpr,
        budget_alpha=budget_alpha,
        wilson_ci=ci,
        alerts_per_100k_benign=alerts_per_100k,
        is_staleness_violation=staleness
    )


def compute_channel_recall(
    alerts_on_attack: np.ndarray,
    channel_name: str
) -> Tuple[int, int, float, ConfidenceInterval]:
    """
    Computes per-channel recall on attack flows.
    """
    arr = np.asarray(alerts_on_attack, dtype=bool)
    n_atk = len(arr)
    tps = int(np.sum(arr))
    rec = float(tps) / float(n_atk) if n_atk > 0 else 0.0
    ci = compute_wilson_ci(tps, n_atk)
    return n_atk, tps, rec, ci
