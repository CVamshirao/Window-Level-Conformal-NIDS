"""
Per-Attack-Type Split-Conformal Calibration Module.
Dissertation: Per-Attack-Type False-Alarm Budgets by Split-Conformal Calibration
              for Flow-Based Network Intrusion Detection

Authority:
  - NIDS_Conformal_Budgets_Addendum_v2.1_Supervisor_Corrections.pdf (Correction 7)
  - NIDS_Conformal_FalseAlarm_Budgets_Methodology_Report_v2_MultiModel_MultiDataset.pdf (Section 14)

Mathematical formulation:
  For channel c with benign calibration scores s_1, ..., s_n:
    p_c(x) = (1 + sum_{i=1..n} 1[s_i >= s_c(x)]) / (n_c + 1)
  Channel c alerts iff p_c(x) <= alpha_c.
  Ties are counted conservatively with >=.
"""

from dataclasses import dataclass, field
import logging
import math
from typing import Any, Dict, List, Optional, Tuple, Union
import numpy as np

logger = logging.getLogger(__name__)


@dataclass
class ChannelFeasibility:
    """Feasibility assessment for a calibration pool under budget alpha_c."""
    alpha_c: float
    n_calibration: int
    theoretical_floor: int  # ceil(1/alpha_c - 1)
    practical_floor: int    # ceil(10/alpha_c)
    status: str             # 'FEASIBLE', 'FRAGILE', 'INFEASIBLE'
    smallest_attainable_p_value: float

    @classmethod
    def evaluate(cls, alpha_c: float, n_calibration: int) -> "ChannelFeasibility":
        if alpha_c <= 0.0 or alpha_c >= 1.0:
            raise ValueError(f"alpha_c must be in (0, 1), got {alpha_c}")
        if n_calibration < 0:
            raise ValueError(f"n_calibration cannot be negative, got {n_calibration}")

        theoretical_floor = int(math.ceil(1.0 / alpha_c - 1.0))
        practical_floor = int(math.ceil(10.0 / alpha_c))
        smallest_p = 1.0 / (n_calibration + 1) if n_calibration >= 0 else 1.0

        if n_calibration < theoretical_floor:
            status = "INFEASIBLE"
        elif n_calibration < practical_floor:
            status = "FRAGILE"
        else:
            status = "FEASIBLE"

        return cls(
            alpha_c=alpha_c,
            n_calibration=n_calibration,
            theoretical_floor=theoretical_floor,
            practical_floor=practical_floor,
            status=status,
            smallest_attainable_p_value=smallest_p
        )


@dataclass
class ChannelCalibrationRecord:
    """Immutable calibration record for one channel."""
    channel_name: str
    alpha_c: float
    n_calibration: int
    threshold: Optional[float]
    m_rank: Optional[int]
    feasibility: ChannelFeasibility
    distinct_scores: bool
    shortcut_used: bool
    fallback_reason: Optional[str]
    rule_version: str = "Addendum_v2.1_TieSafe"


def compute_conformal_p_values(
    calibration_scores: np.ndarray,
    test_scores: np.ndarray
) -> np.ndarray:
    """
    Computes exact tie-safe conformal p-values for arbitrary test scores.
    Formula:
      p_c(x) = (1 + sum_{i=1..n} 1[s_i >= s_c(x)]) / (n + 1)
    Ties count in the conservative direction (>=).

    Parameters:
      calibration_scores: 1D array of benign calibration scores
      test_scores: 1D array of incoming test scores to evaluate

    Returns:
      1D array of conformal p-values in (0, 1]
    """
    cal = np.asarray(calibration_scores, dtype=np.float64)
    test = np.asarray(test_scores, dtype=np.float64)
    n = len(cal)
    if n == 0:
        raise ValueError("Calibration set cannot be empty.")

    # Sort calibration scores for fast binary search
    sorted_cal = np.sort(cal)
    # searchsorted with side='left': index of first element >= score
    # Number of elements >= score is n - idx
    idx = np.searchsorted(sorted_cal, test, side="left")
    ge_counts = n - idx

    p_values = (1.0 + ge_counts) / (n + 1.0)
    return p_values


def alert_from_p_values(p_values: np.ndarray, alpha_c: float) -> np.ndarray:
    """
    Evaluates alerting rule from exact p-values:
      alert iff p_c(x) <= alpha_c
    """
    return np.asarray(p_values) <= alpha_c


def calibrate_channel(
    channel_name: str,
    benign_calibration_scores: np.ndarray,
    alpha_c: float,
    model_name: Optional[str] = None
) -> Tuple[ChannelCalibrationRecord, Optional[float]]:
    """
    Calibrates a single attack channel under budget alpha_c according to
    Addendum v2.1 Correction 7.

    Rules:
      1. Feasibility checked against theoretical and practical floors.
      2. Random Forest MUST always use the exact p-value path (shortcut refused).
      3. Threshold shortcut permitted only if:
         (i) All n scores distinct (nunique == n)
         (ii) m = floor((n + 1) * alpha_c) >= 1
         (iii) Strict boundary convention: fires iff s(x) > threshold
         (iv) Equivalence guard passes:
              p-value at threshold does NOT alert (p > alpha_c)
              p-value at threshold + eps DOES alert (p <= alpha_c)
      4. Otherwise, threshold is recorded for reference/cross-check, but alerting
         must route through p-value path.

    Returns:
      (record, threshold_value)
    """
    cal = np.asarray(benign_calibration_scores, dtype=np.float64)
    n = len(cal)
    feasibility = ChannelFeasibility.evaluate(alpha_c, n)

    if feasibility.status == "INFEASIBLE":
        logger.warning(
            f"Channel {channel_name} is INFEASIBLE: n={n} < floor={feasibility.theoretical_floor}. "
            f"Smallest p-value {feasibility.smallest_attainable_p_value} > {alpha_c}."
        )

    # Calculate m rank
    m = int(math.floor((n + 1) * alpha_c))

    # Check distinctness
    nunique = len(np.unique(cal))
    is_distinct = (nunique == n)

    is_rf = False
    if model_name and "random_forest" in model_name.lower():
        is_rf = True

    shortcut_used = False
    fallback_reason = None
    threshold: Optional[float] = None

    if m >= 1 and n >= m:
        # m-th largest calibration score (1-indexed descending)
        sorted_desc = np.sort(cal)[::-1]
        threshold = float(sorted_desc[m - 1])

    if is_rf:
        shortcut_used = False
        fallback_reason = "Random Forest vote grid is discrete by construction; shortcut refused by Correction 7."
    elif not is_distinct:
        shortcut_used = False
        fallback_reason = f"Tied calibration scores present ({nunique} unique of {n}); shortcut refused."
    elif m < 1:
        shortcut_used = False
        fallback_reason = f"m = floor((n + 1) * alpha_c) = {m} < 1; threshold shortcut infeasible."
    else:
        # Check runtime equivalence guard
        eps = 1e-9
        # Score exactly at threshold: should NOT alert under tie-safe rule
        p_at_thresh = float(compute_conformal_p_values(cal, np.array([threshold]))[0])
        alerts_at_thresh = (p_at_thresh <= alpha_c)

        # Score just above threshold: MUST alert
        p_above_thresh = float(compute_conformal_p_values(cal, np.array([threshold + eps]))[0])
        alerts_above_thresh = (p_above_thresh <= alpha_c)

        if (not alerts_at_thresh) and alerts_above_thresh:
            shortcut_used = True
        else:
            shortcut_used = False
            fallback_reason = (
                f"Runtime equivalence guard failed: alerts_at_thresh={alerts_at_thresh}, "
                f"alerts_above_thresh={alerts_above_thresh}."
            )

    record = ChannelCalibrationRecord(
        channel_name=channel_name,
        alpha_c=alpha_c,
        n_calibration=n,
        threshold=threshold,
        m_rank=m if m >= 1 else None,
        feasibility=feasibility,
        distinct_scores=is_distinct,
        shortcut_used=shortcut_used,
        fallback_reason=fallback_reason
    )

    return record, threshold


class ConformalCalibrationLayer:
    """
    Multichannel Conformal Calibration Layer.
    Manages per-channel thresholds and exact tie-safe alerting.
    """

    def __init__(
        self,
        channel_names: List[str],
        alpha_c_map: Dict[str, float],
        model_name: Optional[str] = None
    ):
        self.channel_names = list(channel_names)
        self.alpha_c_map = dict(alpha_c_map)
        self.model_name = model_name
        self.records: Dict[str, ChannelCalibrationRecord] = {}
        self.thresholds: Dict[str, Optional[float]] = {}
        self.calibration_pools: Dict[str, np.ndarray] = {}
        self.is_calibrated = False

    def fit(self, benign_scores_df_or_dict: Union[Dict[str, np.ndarray], Any]) -> "ConformalCalibrationLayer":
        """
        Fits calibration layer on benign-only calibration scores.
        benign_scores_df_or_dict maps channel_name -> 1D array of scores.
        """
        for ch in self.channel_names:
            if ch not in self.alpha_c_map:
                raise KeyError(f"Missing budget alpha_c for channel '{ch}'")

            if isinstance(benign_scores_df_or_dict, dict):
                scores = np.asarray(benign_scores_df_or_dict[ch], dtype=np.float64)
            else:
                scores = np.asarray(benign_scores_df_or_dict[ch].values, dtype=np.float64)

            self.calibration_pools[ch] = scores
            record, thresh = calibrate_channel(
                channel_name=ch,
                benign_calibration_scores=scores,
                alpha_c=self.alpha_c_map[ch],
                model_name=self.model_name
            )
            self.records[ch] = record
            self.thresholds[ch] = thresh

        self.is_calibrated = True
        return self

    def predict(
        self,
        test_scores_dict: Union[Dict[str, np.ndarray], Any]
    ) -> Dict[str, Any]:
        """
        Evaluates test scores across all channels.
        Always uses exact tie-safe p-values as ground truth.
        """
        if not self.is_calibrated:
            raise RuntimeError("ConformalCalibrationLayer must be fit before calling predict.")

        n_samples = None
        p_values_dict: Dict[str, np.ndarray] = {}
        alerts_dict: Dict[str, np.ndarray] = {}

        for ch in self.channel_names:
            if isinstance(test_scores_dict, dict):
                s = np.asarray(test_scores_dict[ch], dtype=np.float64)
            else:
                s = np.asarray(test_scores_dict[ch].values, dtype=np.float64)

            if n_samples is None:
                n_samples = len(s)
            elif len(s) != n_samples:
                raise ValueError(f"Inconsistent sample length for channel {ch}: {len(s)} vs {n_samples}")

            cal_scores = self.calibration_pools[ch]
            p_vals = compute_conformal_p_values(cal_scores, s)
            p_values_dict[ch] = p_vals
            alerts_dict[ch] = alert_from_p_values(p_vals, self.alpha_c_map[ch])

        # Joint alert: flow alerts if at least one channel alerts
        joint_alert = np.zeros(n_samples, dtype=bool)
        for ch in self.channel_names:
            joint_alert = joint_alert | alerts_dict[ch]

        # Multi-fire attribution: count firing channels and rank by p-value
        firing_counts = np.zeros(n_samples, dtype=np.int32)
        for ch in self.channel_names:
            firing_counts += alerts_dict[ch].astype(np.int32)

        return {
            "p_values": p_values_dict,
            "alerts": alerts_dict,
            "joint_alert": joint_alert,
            "firing_counts": firing_counts,
            "expected_firing_channels": float(np.mean(firing_counts)),
            "joint_alert_rate": float(np.mean(joint_alert))
        }
