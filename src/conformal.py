"""
Alias module for conformal calibration to satisfy Gate 6 specification.
"""
from src.conformal_calibration import (
    ChannelFeasibility,
    ChannelCalibrationRecord,
    compute_conformal_p_values,
    alert_from_p_values,
    calibrate_channel,
    ConformalCalibrationLayer,
)

__all__ = [
    "ChannelFeasibility",
    "ChannelCalibrationRecord",
    "compute_conformal_p_values",
    "alert_from_p_values",
    "calibrate_channel",
    "ConformalCalibrationLayer",
]
