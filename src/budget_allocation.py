"""
Budget Allocation Module for Per-Attack-Type False-Alarm Budgets.
Dissertation: Per-Attack-Type False-Alarm Budgets by Split-Conformal Calibration
              for Flow-Based Network Intrusion Detection

Authority:
  - Addendum v2.1 (Correction 2, Section A3, Section A10)
  - Methodology Report v2 (Section 16, Section 16.1 Worked Example 2)
"""

from dataclasses import dataclass, asdict
import json
import logging
import math
from typing import Dict, List, Optional, Tuple, Union

logger = logging.getLogger(__name__)


@dataclass
class ChannelBudgetInfo:
    channel_name: str
    alpha_c: float
    severity_weight: Optional[float]
    n_calibration_available: Optional[int]
    theoretical_min_pool: int
    practical_min_pool: int
    feasible: bool
    reallocated: bool = False
    notes: str = ""


@dataclass
class BudgetAllocationResult:
    alpha_joint: float
    allocation_method: str
    channel_budgets: Dict[str, float]
    details: Dict[str, ChannelBudgetInfo]
    sum_alpha: float
    is_valid: bool
    reallocation_logged: bool = False


def allocate_uniform(
    channel_names: List[str],
    alpha_joint: float = 0.01,
    pool_sizes: Optional[Dict[str, int]] = None
) -> BudgetAllocationResult:
    """
    Uniform allocation: alpha_c = alpha_joint / K.
    """
    if not channel_names:
        raise ValueError("Channel names list cannot be empty.")
    if alpha_joint <= 0.0:
        raise ValueError("alpha_joint must be positive.")

    K = len(channel_names)
    alpha_c = alpha_joint / float(K)

    budgets: Dict[str, float] = {}
    details: Dict[str, ChannelBudgetInfo] = {}

    for ch in channel_names:
        budgets[ch] = alpha_c
        n_avail = pool_sizes.get(ch) if pool_sizes else None
        theo_floor = int(math.ceil(1.0 / alpha_c - 1.0))
        prac_floor = int(math.ceil(10.0 / alpha_c))
        is_feasible = (n_avail >= theo_floor) if n_avail is not None else True

        details[ch] = ChannelBudgetInfo(
            channel_name=ch,
            alpha_c=alpha_c,
            severity_weight=None,
            n_calibration_available=n_avail,
            theoretical_min_pool=theo_floor,
            practical_min_pool=prac_floor,
            feasible=is_feasible,
            notes="Uniform split"
        )

    sum_alpha = sum(budgets.values())
    is_valid = math.isclose(sum_alpha, alpha_joint, rel_tol=1e-7, abs_tol=1e-7)

    return BudgetAllocationResult(
        alpha_joint=alpha_joint,
        allocation_method="uniform",
        channel_budgets=budgets,
        details=details,
        sum_alpha=sum_alpha,
        is_valid=is_valid
    )


def allocate_severity_weighted(
    weights: Dict[str, float],
    alpha_joint: float = 0.01,
    pool_sizes: Optional[Dict[str, int]] = None,
    enforce_feasibility: bool = True
) -> BudgetAllocationResult:
    """
    Pre-registered severity-weighted allocation:
      alpha_c = w_c * alpha_joint / sum(w)
    If enforce_feasibility is True and pool_sizes is provided:
      Implements resolution rule (ii) from Report v2 Section 16.1 Worked Example 2:
      If a channel is infeasible (n_c < 1/alpha_c - 1), raise its alpha_c to the smallest
      supported budget and adjust the widest channel's budget to preserve exact sum.
    """
    if not weights:
        raise ValueError("Weights cannot be empty.")
    if alpha_joint <= 0.0:
        raise ValueError("alpha_joint must be positive.")

    total_weight = sum(weights.values())
    if total_weight <= 0.0:
        raise ValueError("Sum of weights must be positive.")

    raw_budgets: Dict[str, float] = {}
    for ch, w in weights.items():
        raw_budgets[ch] = (w * alpha_joint) / total_weight

    reallocation_logged = False
    final_budgets = dict(raw_budgets)

    if enforce_feasibility and pool_sizes:
        # Check feasibility and apply resolution rule (ii)
        for ch, n in pool_sizes.items():
            if ch not in final_budgets:
                continue
            cur_alpha = final_budgets[ch]
            theo_needed = int(math.ceil(1.0 / cur_alpha - 1.0))
            if n < theo_needed:
                # Infeasible: smallest 4-decimal budget supported:
                # ceil(1/(n+1) * 10^4) / 10^4
                min_alpha = math.ceil((1.0 / (n + 1.0)) * 10000.0) / 10000.0
                delta = min_alpha - cur_alpha
                if delta > 0:
                    # Find widest pool channel to absorb deficit
                    widest_ch = max(pool_sizes.keys(), key=lambda k: pool_sizes[k])
                    if widest_ch != ch and final_budgets[widest_ch] > delta:
                        final_budgets[ch] = min_alpha
                        final_budgets[widest_ch] -= delta
                        reallocation_logged = True
                        logger.info(
                            f"Reallocated budget: {ch} raised by {delta:.4f} to {min_alpha:.4f}, "
                            f"deducted from {widest_ch}."
                        )

    details: Dict[str, ChannelBudgetInfo] = {}
    for ch, a in final_budgets.items():
        n_avail = pool_sizes.get(ch) if pool_sizes else None
        theo_floor = int(math.ceil(1.0 / a - 1.0))
        prac_floor = int(math.ceil(10.0 / a))
        is_feasible = (n_avail >= theo_floor) if n_avail is not None else True

        details[ch] = ChannelBudgetInfo(
            channel_name=ch,
            alpha_c=a,
            severity_weight=weights[ch],
            n_calibration_available=n_avail,
            theoretical_min_pool=theo_floor,
            practical_min_pool=prac_floor,
            feasible=is_feasible,
            reallocated=reallocation_logged and (a != raw_budgets[ch]),
            notes=f"Weight: {weights[ch]}"
        )

    sum_alpha = sum(final_budgets.values())
    is_valid = math.isclose(sum_alpha, alpha_joint, rel_tol=1e-5, abs_tol=1e-5)

    return BudgetAllocationResult(
        alpha_joint=alpha_joint,
        allocation_method="severity_weighted",
        channel_budgets=final_budgets,
        details=details,
        sum_alpha=sum_alpha,
        is_valid=is_valid,
        reallocation_logged=reallocation_logged
    )


def save_allocation_manifest(result: BudgetAllocationResult, output_path: str) -> None:
    """Saves machine-readable budget allocation JSON."""
    data = {
        "alpha_joint": result.alpha_joint,
        "allocation_method": result.allocation_method,
        "sum_alpha": result.sum_alpha,
        "is_valid": result.is_valid,
        "reallocation_logged": result.reallocation_logged,
        "channel_budgets": result.channel_budgets,
        "details": {k: asdict(v) for k, v in result.details.items()}
    }
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
