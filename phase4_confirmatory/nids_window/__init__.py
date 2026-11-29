"""
NIDS Window Subpackage: B2-4 Within-Day Four-Role Chronological Splitting.
"""
from phase4_confirmatory.nids_window.day_split_b2_4 import (
    DaySplitB2_4,
    B2_4_DayIntegerisation,
    compute_b2_4_integerisation,
    generate_b2_4_window_roles,
    split_day_b2_4
)

__all__ = [
    "DaySplitB2_4",
    "B2_4_DayIntegerisation",
    "compute_b2_4_integerisation",
    "generate_b2_4_window_roles",
    "split_day_b2_4"
]
