"""
Training-Support-Gated Attack Channel Module (Gate 3).
Dissertation: Per-Attack-Type False-Alarm Budgets by Split-Conformal Calibration
              for Flow-Based Network Intrusion Detection

Authority:
  - Addendum v2.1 (Correction 1: Training-Support-Gated Channel Design, Section A2)
  - Addendum v2.1 (Correction 4: DoS Hulk Exclusion Policy, Section A5)
  - Addendum v2.1 (Correction 5: Transfer-Support Verification Rule, Section A6)

Support Tiers:
  - Tier A: n_train >= 5,000 (Full per-channel claims permitted)
  - Tier B: 1,000 <= n_train < 5,000 (Restricted claims, mandatory CIs, small-support flag)
  - Tier C: n_train < 1,000 (Removed from active label space; NO class head, NO recall column,
            reporting recall for Tier C is a hard error, never a zero)

Discipline:
  - Every result row must carry an audit support stamp (n_train, tier).
  - An unstamped or Tier-C recall claim must crash the results writer!
"""

from dataclasses import dataclass, asdict
import json
import logging
import os
from typing import Any, Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)


@dataclass
class ChannelSupportStamp:
    channel_name: str
    dataset: str
    split_id: str
    n_train: int
    tier: str  # "TIER_A", "TIER_B", "TIER_C"
    model_head_permitted: bool
    recall_claim_permitted: bool
    limitations: Optional[str]


@dataclass
class SplitSupportAudit:
    dataset: str
    split_id: str
    channels: Dict[str, ChannelSupportStamp]
    active_channels: List[str]
    restricted_channels: List[str]
    excluded_tier_c_channels: List[str]
    total_train_flows: int


def classify_support_tier(n_train: int) -> Tuple[str, bool, bool, Optional[str]]:
    """
    Classifies training support into Tier A, B, or C.
    Returns: (tier_str, model_head_permitted, recall_claim_permitted, limitations)
    """
    if n_train >= 5000:
        return "TIER_A", True, True, None
    elif n_train >= 1000:
        return (
            "TIER_B",
            True,
            True,
            "Small-support channel: mandatory confidence intervals and small-support warning."
        )
    else:
        return (
            "TIER_C",
            False,
            False,
            "Insufficient training support (<1,000 flows): excluded from label space and recall claims."
        )


class AttackChannelSupportAuditor:
    def __init__(self, audit_dir: str = "data/audit"):
        self.audit_dir = audit_dir
        os.makedirs(self.audit_dir, exist_ok=True)

    def audit_support(
        self,
        dataset: str,
        split_id: str,
        observed_train_counts: Dict[str, int],
        policy_exclusions: Optional[Dict[str, str]] = None
    ) -> SplitSupportAudit:
        """
        Audits training support for every channel under the specified split.
        Applies pre-registered tiers and policy exclusions (e.g. DoS Hulk Correction 4).
        """
        stamps: Dict[str, ChannelSupportStamp] = {}
        active_channels: List[str] = []
        restricted_channels: List[str] = []
        excluded_channels: List[str] = []

        total_train = sum(observed_train_counts.values())

        for ch, count in observed_train_counts.items():
            if ch.upper() == "BENIGN":
                continue

            tier, head_ok, recall_ok, lim = classify_support_tier(count)

            # Check explicit policy exclusions (e.g., DoS Hulk in 2017 primary)
            if policy_exclusions and ch in policy_exclusions:
                tier = "EXCLUDED_BY_POLICY"
                head_ok = False
                recall_ok = False
                lim = policy_exclusions[ch]

            stamp = ChannelSupportStamp(
                channel_name=ch,
                dataset=dataset,
                split_id=split_id,
                n_train=count,
                tier=tier,
                model_head_permitted=head_ok,
                recall_claim_permitted=recall_ok,
                limitations=lim
            )
            stamps[ch] = stamp

            if tier == "TIER_A":
                active_channels.append(ch)
            elif tier == "TIER_B":
                restricted_channels.append(ch)
            else:
                excluded_channels.append(ch)

        audit = SplitSupportAudit(
            dataset=dataset,
            split_id=split_id,
            channels=stamps,
            active_channels=active_channels,
            restricted_channels=restricted_channels,
            excluded_tier_c_channels=excluded_channels,
            total_train_flows=total_train
        )

        out_path = os.path.join(self.audit_dir, f"support_audit_{dataset.lower().replace('-', '_')}_{split_id.lower()}.json")
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump({
                "dataset": audit.dataset,
                "split_id": audit.split_id,
                "total_train_flows": audit.total_train_flows,
                "active_channels": audit.active_channels,
                "restricted_channels": audit.restricted_channels,
                "excluded_tier_c_channels": audit.excluded_tier_c_channels,
                "channels": {k: asdict(v) for k, v in audit.channels.items()}
            }, f, indent=2)

        logger.info(f"Support audit saved to {out_path}")
        return audit

    @staticmethod
    def validate_result_row(
        row: Dict[str, Any],
        support_stamp: ChannelSupportStamp
    ) -> None:
        """
        Results writer guard:
        Every result row reporting recall for a channel MUST carry a verified support stamp.
        An unstamped claim or a Tier-C recall claim crashes the writer immediately.
        """
        if "n_train" not in row or "support_tier" not in row:
            raise RuntimeError(
                f"SUPPORT STAMP VIOLATION: Result row for channel '{row.get('channel')}' "
                f"lacks mandatory (n_train, support_tier) stamp."
            )

        if row.get("support_tier") in ("TIER_C", "EXCLUDED_BY_POLICY"):
            if "recall" in row and row["recall"] is not None:
                raise RuntimeError(
                    f"SUPPORT GATING VIOLATION: Attempted to report recall for channel "
                    f"'{row.get('channel')}' with support tier {row.get('support_tier')}. "
                    f"Tier-C channels must be removed from label space; reporting recall is prohibited."
                )

        if not support_stamp.recall_claim_permitted:
            if "recall" in row and row["recall"] is not None:
                raise RuntimeError(
                    f"SUPPORT GATING VIOLATION: Support stamp prohibits recall claim for "
                    f"'{support_stamp.channel_name}' (n_train={support_stamp.n_train})."
                )
