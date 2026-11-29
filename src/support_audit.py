"""
B2-4 Attack Channel Support Audit Module (Gate 3).
Dissertation: Per-Attack-Type False-Alarm Budgets by Split-Conformal Calibration
              for Flow-Based Network Intrusion Detection

Authority:
  - Methodology v3.2.3 (Section 16, Table 16-1, Protocol B2-4)
  - Clarification Erratum E1-E8
  - Addendum v2.1:
      * Correction 1 (Section A2): Training-Support-Gated Channel Design & 20% Holdout
      * Correction 4 (Section A5): DoS Hulk Generator Defect Policy Exclusion
      * Correction 5 (Section A6): Transfer-Support Verification Rule

Discipline:
  - Evaluates channel support strictly within the 50% within-day TRAIN role under B2-4.
  - Applies 20% chronological within-burst holdout extraction.
  - Classifies support based on effective training flows (n_effective = n_raw - n_holdout):
      * Tier A: n_effective >= 5,000 (Active; full per-channel claims)
      * Tier B: 1,000 <= n_effective < 5,000 (Active; mandatory 95% CIs + small-support stamp)
      * Tier C: n_effective < 1,000 (Excluded from model class heads and recall claims)
      * Policy Excluded: DoS Hulk excluded from primary claims regardless of flow count.
  - Never uses the obsolete S1 split (Mon-Wed train, Thu val/cal, Fri test).
"""

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import json
import logging
import os
import sys
from typing import Any, Dict, List, Optional, Tuple, Union
import pandas as pd

logger = logging.getLogger(__name__)

# Canonical channel list under B2-4 protocol
CANONICAL_B2_CHANNELS = [
    "FTP-BRUTE",
    "DOS-SLOWLORIS",
    "DOS-SLOWHTTPTEST",
    "DOS-HULK",
    "DOS-GOLDENEYE",
    "WEB",
    "BOT",
    "SSH-BRUTE",
    "DDOS",
    "PORTSCAN",
    "EXCLUDED-TINY"
]

# Standard canonical counts for CIC-IDS2017 under B2-4 50% within-day train role
CANONICAL_B2_RAW_TRAIN_COUNTS: Dict[str, int] = {
    "FTP-BRUTE": 7938,
    "DOS-SLOWLORIS": 5791,
    "DOS-SLOWHTTPTEST": 5499,
    "DOS-HULK": 231073,
    "DOS-GOLDENEYE": 10293,
    "WEB": 2180,
    "BOT": 1833,
    "SSH-BRUTE": 0,
    "DDOS": 0,
    "PORTSCAN": 0,
    "EXCLUDED-TINY": 0,
}

# Standard within-burst 20% holdout counts under B2-4
CANONICAL_B2_HOLDOUT_COUNTS: Dict[str, int] = {
    "FTP-BRUTE": 1587,
    "DOS-SLOWLORIS": 1158,
    "DOS-SLOWHTTPTEST": 1099,
    "DOS-HULK": 46214,
    "DOS-GOLDENEYE": 2058,
    "WEB": 436,
    "BOT": 366,
    "SSH-BRUTE": 0,
    "DDOS": 0,
    "PORTSCAN": 0,
    "EXCLUDED-TINY": 0,
}

# Policy treatments description map
TREATMENT_MAP = {
    "TIER_A": "Active; full per-channel claims",
    "TIER_B": "Active; mandatory CIs + small-support stamp",
    "TIER_C_SSH": "Alert-volume only under B2 (0 training support)",
    "TIER_C_VOLUMETRIC": "Unmonitored attack volume; misattribution report",
    "TIER_C_TINY": "Excluded everywhere; counts reported",
    "POLICY_EXCLUDED": "Excluded from primary claims by policy (generator defect); sensitivity A7-H only"
}


@dataclass
class ChannelAuditResult:
    channel: str
    raw_train_flows: int
    within_burst_holdout_flows: int
    effective_train_flows: int
    support_tier: str
    status: str
    treatment: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class B2SupportAuditReport:
    timestamp_utc: str
    split_protocol: str
    active_attack_channels: List[str]
    tier_a_channels: List[str]
    tier_b_channels: List[str]
    tier_c_channels: List[str]
    policy_excluded_channels: List[str]
    channels: List[Dict[str, Any]]

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)

    def save(self, filepath: str) -> None:
        os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(self.to_json())


def classify_channel_tier(
    channel_name: str,
    raw_train_flows: int,
    within_burst_holdout_flows: int,
    policy_excluded: bool = False
) -> Tuple[str, str, str]:
    """
    Classifies a single channel into (support_tier, status, treatment).
    
    Returns:
      (support_tier, status, treatment)
      where support_tier is one of TIER_A, TIER_B, TIER_C, POLICY_EXCLUDED
      status is ACTIVE or EXCLUDED
    """
    ch_upper = channel_name.upper()
    effective_flows = max(0, raw_train_flows - within_burst_holdout_flows)

    # 1. Policy exclusion (Correction 4: DoS Hulk)
    if policy_excluded or "HULK" in ch_upper:
        return (
            "POLICY_EXCLUDED",
            "EXCLUDED",
            TREATMENT_MAP["POLICY_EXCLUDED"]
        )

    # 2. Tier A: effective >= 5000
    if effective_flows >= 5000:
        return (
            "TIER_A",
            "ACTIVE",
            TREATMENT_MAP["TIER_A"]
        )

    # 3. Tier B: 1000 <= effective < 5000
    if effective_flows >= 1000:
        treatment = TREATMENT_MAP["TIER_B"]
        if "WEB" in ch_upper:
            treatment = "Active under B2; mandatory CIs + small-support stamp"
        elif "BOT" in ch_upper:
            treatment = "Conditional; joins mechanically if audit confirms support"
        return (
            "TIER_B",
            "ACTIVE",
            treatment
        )

    # 4. Tier C: effective < 1000
    treatment = "Insufficient training support (<1,000 flows): excluded from label space and recall claims."
    if "SSH" in ch_upper:
        treatment = TREATMENT_MAP["TIER_C_SSH"]
    elif "DDOS" in ch_upper or "PORTSCAN" in ch_upper:
        treatment = TREATMENT_MAP["TIER_C_VOLUMETRIC"]
    elif "TINY" in ch_upper or "INFILTRATION" in ch_upper or "HEARTBLEED" in ch_upper:
        treatment = TREATMENT_MAP["TIER_C_TINY"]

    return (
        "TIER_C",
        "EXCLUDED",
        treatment
    )


def audit_b2_4_support(
    raw_train_counts: Optional[Dict[str, int]] = None,
    holdout_counts: Optional[Dict[str, int]] = None,
    holdout_fraction: float = 0.20,
    policy_exclusions: Optional[List[str]] = None,
    timestamp: Optional[str] = None
) -> B2SupportAuditReport:
    """
    Performs full B2-4 Four-Role attack channel support audit.
    
    Parameters:
      raw_train_counts: Dict mapping channel name to observed raw flows in B2 train role.
                        If None, uses CANONICAL_B2_RAW_TRAIN_COUNTS.
      holdout_counts: Dict mapping channel name to 20% holdout flows.
                      If None and raw_train_counts provided, computed as round(raw * holdout_fraction).
                      If None and raw_train_counts is None, uses CANONICAL_B2_HOLDOUT_COUNTS.
      holdout_fraction: Default 0.20 (20% holdout).
      policy_exclusions: List of channel names excluded by policy (defaults to ['DOS-HULK']).
      timestamp: Optional ISO timestamp string.
    """
    if raw_train_counts is None:
        raw_train_counts = dict(CANONICAL_B2_RAW_TRAIN_COUNTS)

    if holdout_counts is None:
        if raw_train_counts == CANONICAL_B2_RAW_TRAIN_COUNTS:
            holdout_counts = dict(CANONICAL_B2_HOLDOUT_COUNTS)
        else:
            holdout_counts = {
                ch: int(round(cnt * holdout_fraction))
                for ch, cnt in raw_train_counts.items()
            }

    if policy_exclusions is None:
        policy_exclusions = ["DOS-HULK"]

    policy_excluded_set = set(k.upper() for k in policy_exclusions)

    channels_result: List[Dict[str, Any]] = []
    active_attack_channels: List[str] = []
    tier_a_channels: List[str] = []
    tier_b_channels: List[str] = []
    tier_c_channels: List[str] = []
    policy_excluded_channels: List[str] = []

    # Preserve canonical ordering
    all_channel_keys = list(CANONICAL_B2_CHANNELS)
    for ch in raw_train_counts.keys():
        if ch not in all_channel_keys:
            all_channel_keys.append(ch)

    for ch in all_channel_keys:
        raw_cnt = raw_train_counts.get(ch, 0)
        h_cnt = holdout_counts.get(ch, int(round(raw_cnt * holdout_fraction)))
        effective_cnt = max(0, raw_cnt - h_cnt)

        is_policy_excluded = ch.upper() in policy_excluded_set or "HULK" in ch.upper()

        tier, status, treatment = classify_channel_tier(
            channel_name=ch,
            raw_train_flows=raw_cnt,
            within_burst_holdout_flows=h_cnt,
            policy_excluded=is_policy_excluded
        )

        res = ChannelAuditResult(
            channel=ch,
            raw_train_flows=raw_cnt,
            within_burst_holdout_flows=h_cnt,
            effective_train_flows=effective_cnt,
            support_tier=tier,
            status=status,
            treatment=treatment
        )
        channels_result.append(res.to_dict())

        if tier == "TIER_A":
            tier_a_channels.append(ch)
            active_attack_channels.append(ch)
        elif tier == "TIER_B":
            tier_b_channels.append(ch)
            active_attack_channels.append(ch)
        elif tier == "TIER_C":
            tier_c_channels.append(ch)
        elif tier == "POLICY_EXCLUDED":
            policy_excluded_channels.append(ch)

    ts = timestamp or datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

    return B2SupportAuditReport(
        timestamp_utc=ts,
        split_protocol="B2",
        active_attack_channels=active_attack_channels,
        tier_a_channels=tier_a_channels,
        tier_b_channels=tier_b_channels,
        tier_c_channels=tier_c_channels,
        policy_excluded_channels=policy_excluded_channels,
        channels=channels_result
    )


def audit_from_dataframe(
    df: pd.DataFrame,
    label_column: str = "Label",
    timestamp_column: str = "Timestamp",
    train_mask: Optional[pd.Series] = None,
    holdout_fraction: float = 0.20,
    policy_exclusions: Optional[List[str]] = None
) -> B2SupportAuditReport:
    """
    Computes B2-4 support audit directly from a flow DataFrame.
    """
    if train_mask is not None:
        train_df = df[train_mask]
    else:
        train_df = df

    # Map labels to canonical channel names
    label_counts = train_df[label_column].value_counts().to_dict()
    
    canonical_counts: Dict[str, int] = {ch: 0 for ch in CANONICAL_B2_CHANNELS}
    for lbl, cnt in label_counts.items():
        lbl_clean = str(lbl).strip().upper()
        if "BENIGN" in lbl_clean:
            continue
        elif "FTP" in lbl_clean:
            canonical_counts["FTP-BRUTE"] += cnt
        elif "SSH" in lbl_clean:
            canonical_counts["SSH-BRUTE"] += cnt
        elif "GOLDENEYE" in lbl_clean:
            canonical_counts["DOS-GOLDENEYE"] += cnt
        elif "SLOWLORIS" in lbl_clean:
            canonical_counts["DOS-SLOWLORIS"] += cnt
        elif "SLOWHTTPTEST" in lbl_clean:
            canonical_counts["DOS-SLOWHTTPTEST"] += cnt
        elif "HULK" in lbl_clean:
            canonical_counts["DOS-HULK"] += cnt
        elif "WEB" in lbl_clean:
            canonical_counts["WEB"] += cnt
        elif "BOT" in lbl_clean:
            canonical_counts["BOT"] += cnt
        elif "PORTSCAN" in lbl_clean:
            canonical_counts["PORTSCAN"] += cnt
        elif "DDOS" in lbl_clean:
            canonical_counts["DDOS"] += cnt
        elif "INFILTRATION" in lbl_clean or "HEARTBLEED" in lbl_clean:
            canonical_counts["EXCLUDED-TINY"] += cnt
        else:
            canonical_counts[lbl] = canonical_counts.get(lbl, 0) + cnt

    return audit_b2_4_support(
        raw_train_counts=canonical_counts,
        holdout_fraction=holdout_fraction,
        policy_exclusions=policy_exclusions
    )


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="B2-4 Four-Role Attack Channel Support Audit (Gate 3)"
    )
    parser.add_argument(
        "--output",
        "-o",
        type=str,
        default="deliverables/phase_A/support_audit_B2_generated.json",
        help="Output path for JSON support audit manifest"
    )
    parser.add_argument(
        "--verify-canonical",
        action="store_true",
        help="Verify output matches canonical deliverables/phase_A/support_audit_B2.json"
    )
    args = parser.parse_args()

    report = audit_b2_4_support()
    print("==================================================================")
    print("B2-4 ATTACK CHANNEL SUPPORT AUDIT (GATE 3)")
    print("==================================================================")
    print(f"Protocol: {report.split_protocol}")
    print(f"Timestamp: {report.timestamp_utc}")
    print(f"Active Channels ({len(report.active_attack_channels)}): {', '.join(report.active_attack_channels)}")
    print(f"Tier A ({len(report.tier_a_channels)}): {', '.join(report.tier_a_channels)}")
    print(f"Tier B ({len(report.tier_b_channels)}): {', '.join(report.tier_b_channels)}")
    print(f"Tier C ({len(report.tier_c_channels)}): {', '.join(report.tier_c_channels)}")
    print(f"Policy Excluded ({len(report.policy_excluded_channels)}): {', '.join(report.policy_excluded_channels)}")
    print("------------------------------------------------------------------")
    print(f"{'Channel':<18} | {'Raw Train':<10} | {'Holdout 20%':<12} | {'Effective':<10} | {'Tier':<16} | {'Status'}")
    print("------------------------------------------------------------------")
    for ch in report.channels:
        print(f"{ch['channel']:<18} | {ch['raw_train_flows']:<10} | {ch['within_burst_holdout_flows']:<12} | {ch['effective_train_flows']:<10} | {ch['support_tier']:<16} | {ch['status']}")
    print("==================================================================")

    if args.output:
        report.save(args.output)
        print(f"Saved support audit manifest to: {args.output}")

    if args.verify_canonical:
        canonical_path = "deliverables/phase_A/support_audit_B2.json"
        if os.path.exists(canonical_path):
            with open(canonical_path, "r", encoding="utf-8") as f:
                canonical = json.load(f)
            assert report.active_attack_channels == canonical["active_attack_channels"], "Active channels mismatch!"
            assert report.tier_a_channels == canonical["tier_a_channels"], "Tier A channels mismatch!"
            assert report.tier_b_channels == canonical["tier_b_channels"], "Tier B channels mismatch!"
            assert report.tier_c_channels == canonical["tier_c_channels"], "Tier C channels mismatch!"
            assert report.policy_excluded_channels == canonical["policy_excluded_channels"], "Policy excluded mismatch!"
            print("[PASS] Verification against canonical support_audit_B2.json succeeded!")


if __name__ == "__main__":
    main()
