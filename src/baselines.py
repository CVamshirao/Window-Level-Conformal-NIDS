"""
Decision Layers D0-D4 and Competitor Baselines.
Dissertation: Per-Attack-Type False-Alarm Budgets by Split-Conformal Calibration
              for Flow-Based Network Intrusion Detection

Authority:
  - Methodology Report v2 (Section 17.2, Table 15; Section 20, Table 17)
  - All decision layers consume identical frozen model scores.
"""

from typing import Any, Dict, List, Optional, Tuple
import numpy as np
import pandas as pd

from src.conformal_calibration import ConformalCalibrationLayer, compute_conformal_p_values, alert_from_p_values


def evaluate_d0_argmax(
    predicted_probs: np.ndarray,
    class_names: List[str],
    benign_class_name: str = "BENIGN"
) -> Dict[str, Any]:
    """
    D0: Conventional multiclass decisions:
      Argmax prediction; alert iff predicted class != BENIGN.
    """
    pred_idx = np.argmax(predicted_probs, axis=1)
    predicted_labels = [class_names[i] for i in pred_idx]
    alerts = np.array([lbl.upper() != benign_class_name.upper() for lbl in predicted_labels])

    return {
        "layer": "D0",
        "predicted_labels": predicted_labels,
        "joint_alerts": alerts,
        "joint_alert_rate": float(np.mean(alerts))
    }


def evaluate_d1_global_threshold(
    predicted_probs: np.ndarray,
    class_names: List[str],
    tau: float,
    benign_class_name: str = "BENIGN"
) -> Dict[str, Any]:
    """
    D1: Global probability threshold:
      Alert iff max(attack_probability) >= tau.
    """
    benign_idx = [i for i, c in enumerate(class_names) if c.upper() == benign_class_name.upper()]
    b_idx = benign_idx[0] if benign_idx else 0

    # Max attack probability
    attack_cols = [i for i in range(len(class_names)) if i != b_idx]
    max_attack_prob = np.max(predicted_probs[:, attack_cols], axis=1)
    alerts = max_attack_prob >= tau

    return {
        "layer": "D1",
        "tau": tau,
        "joint_alerts": alerts,
        "joint_alert_rate": float(np.mean(alerts))
    }


def evaluate_d2_per_class_tuned(
    predicted_probs: np.ndarray,
    class_names: List[str],
    per_class_tau: Dict[str, float],
    benign_class_name: str = "BENIGN"
) -> Dict[str, Any]:
    """
    D2: Per-class tuned thresholds non-conformal (Cha et al. 2026 competitor):
      Channel c alerts iff P(Y = c | x) >= tau_c.
    """
    channel_alerts: Dict[str, np.ndarray] = {}
    joint_alert = np.zeros(len(predicted_probs), dtype=bool)

    for i, ch in enumerate(class_names):
        if ch.upper() == benign_class_name.upper():
            continue
        tau = per_class_tau.get(ch, 0.5)
        alerts = predicted_probs[:, i] >= tau
        channel_alerts[ch] = alerts
        joint_alert = joint_alert | alerts

    return {
        "layer": "D2",
        "per_class_tau": per_class_tau,
        "channel_alerts": channel_alerts,
        "joint_alerts": joint_alert,
        "joint_alert_rate": float(np.mean(joint_alert))
    }


def evaluate_d3_pooled_conformal(
    benign_cal_probs: np.ndarray,
    test_probs: np.ndarray,
    class_names: List[str],
    alpha_joint: float = 0.01,
    benign_class_name: str = "BENIGN"
) -> Dict[str, Any]:
    """
    D3: Pooled binary split-conformal:
      Pooled attack score s(x) = 1 - P(Y = BENIGN | x) = sum_{c in attack} P(Y = c | x).
      Single conformal threshold at alpha_joint on benign calibration flows.
    """
    benign_idx = [i for i, c in enumerate(class_names) if c.upper() == benign_class_name.upper()]
    b_idx = benign_idx[0] if benign_idx else 0

    cal_scores = 1.0 - benign_cal_probs[:, b_idx]
    test_scores = 1.0 - test_probs[:, b_idx]

    p_vals = compute_conformal_p_values(cal_scores, test_scores)
    alerts = alert_from_p_values(p_vals, alpha_joint)

    return {
        "layer": "D3",
        "alpha_joint": alpha_joint,
        "p_values": p_vals,
        "joint_alerts": alerts,
        "joint_alert_rate": float(np.mean(alerts))
    }


def evaluate_d4_per_attack_type_conformal(
    calibration_layer: ConformalCalibrationLayer,
    test_scores_dict: Dict[str, np.ndarray]
) -> Dict[str, Any]:
    """
    D4: Proposed per-attack-type split-conformal layer:
      Tie-safe conformal p-values, per-channel false alarm budgets alpha_c,
      joint budget accounting, and multi-fire attribution.
    """
    preds = calibration_layer.predict(test_scores_dict)
    preds["layer"] = "D4"
    return preds
