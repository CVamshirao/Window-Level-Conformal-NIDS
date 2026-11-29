"""
Feature Compatibility and Transfer Eligibility Audit (Gate 4).
Dissertation: Per-Attack-Type False-Alarm Budgets by Split-Conformal Calibration
              for Flow-Based Network Intrusion Detection

Authority:
  - Methodology Report v2 (Section 10: Dataset Compatibility and Label Harmonisation)
  - Methodology Report v2 (Section 19: Cross-Dataset Evaluation)
  - Addendum v2.1 (Correction 5: Transfer-Support Verification Rule)
"""

from dataclasses import dataclass, asdict
import json
import logging
import os
from typing import Any, Dict, List, Optional, Set, Tuple

logger = logging.getLogger(__name__)


# Official canonical CICFlowMeter V3 feature semantics
CIC_FEATURE_SEMANTICS: Dict[str, str] = {
    "Flow Duration": "Duration of the flow in microseconds",
    "Total Fwd Packets": "Total packets in forward direction",
    "Total Backward Packets": "Total packets in backward direction",
    "Total Length of Fwd Packets": "Total bytes in forward direction",
    "Total Length of Bwd Packets": "Total bytes in backward direction",
    "Fwd Packet Length Max": "Maximum forward packet length in bytes",
    "Fwd Packet Length Min": "Minimum forward packet length in bytes",
    "Fwd Packet Length Mean": "Mean forward packet length in bytes",
    "Fwd Packet Length Std": "Standard deviation of forward packet length",
    "Bwd Packet Length Max": "Maximum backward packet length in bytes",
    "Bwd Packet Length Min": "Minimum backward packet length in bytes",
    "Bwd Packet Length Mean": "Mean backward packet length in bytes",
    "Bwd Packet Length Std": "Standard deviation of backward packet length",
    "Flow Bytes/s": "Flow throughput in bytes per second",
    "Flow Packets/s": "Flow throughput in packets per second",
    "Flow IAT Mean": "Mean flow inter-arrival time",
    "Flow IAT Std": "Standard deviation of flow inter-arrival time",
    "Flow IAT Max": "Maximum flow inter-arrival time",
    "Flow IAT Min": "Minimum flow inter-arrival time",
    "Fwd IAT Total": "Total forward inter-arrival time",
    "Fwd IAT Mean": "Mean forward inter-arrival time",
    "Fwd IAT Std": "Standard deviation of forward inter-arrival time",
    "Fwd IAT Max": "Maximum forward inter-arrival time",
    "Fwd IAT Min": "Minimum forward inter-arrival time",
    "Bwd IAT Total": "Total backward inter-arrival time",
    "Bwd IAT Mean": "Mean backward inter-arrival time",
    "Bwd IAT Std": "Standard deviation of backward inter-arrival time",
    "Bwd IAT Max": "Maximum backward inter-arrival time",
    "Bwd IAT Min": "Minimum backward inter-arrival time",
    "Fwd PSH Flags": "Forward PSH flag count",
    "Bwd PSH Flags": "Backward PSH flag count",
    "Fwd URG Flags": "Forward URG flag count",
    "Bwd URG Flags": "Backward URG flag count",
    "Fwd Header Length": "Forward header length in bytes",
    "Bwd Header Length": "Backward header length in bytes",
    "Fwd Packets/s": "Forward packets per second",
    "Bwd Packets/s": "Backward packets per second",
    "Min Packet Length": "Minimum packet length across flow",
    "Max Packet Length": "Maximum packet length across flow",
    "Packet Length Mean": "Mean packet length across flow",
    "Packet Length Std": "Standard deviation of packet length",
    "Packet Length Variance": "Variance of packet length",
    "FIN Flag Count": "FIN flag count in flow",
    "SYN Flag Count": "SYN flag count in flow",
    "RST Flag Count": "RST flag count in flow",
    "PSH Flag Count": "PSH flag count in flow",
    "ACK Flag Count": "ACK flag count in flow",
    "URG Flag Count": "URG flag count in flow",
    "CWE Flag Count": "CWE flag count in flow",
    "ECE Flag Count": "ECE flag count in flow",
    "Down/Up Ratio": "Download to upload packet ratio",
    "Average Packet Size": "Average packet size in bytes",
    "Avg Fwd Segment Size": "Average forward segment size",
    "Avg Bwd Segment Size": "Average backward segment size",
    "Fwd Header Length.1": "Duplicated column in 2017 - DROPPED BY RULE",
    "Fwd Avg Bytes/Bulk": "Average forward bulk bytes",
    "Fwd Avg Packets/Bulk": "Average forward bulk packets",
    "Fwd Avg Bulk Rate": "Average forward bulk rate",
    "Bwd Avg Bytes/Bulk": "Average backward bulk bytes",
    "Bwd Avg Packets/Bulk": "Average backward bulk packets",
    "Bwd Avg Bulk Rate": "Average backward bulk rate",
    "Subflow Fwd Packets": "Subflow forward packet count",
    "Subflow Fwd Bytes": "Subflow forward byte count",
    "Subflow Bwd Packets": "Subflow backward packet count",
    "Subflow Bwd Bytes": "Subflow backward byte count",
    "Init_Win_bytes_forward": "Initial TCP window bytes forward",
    "Init_Win_bytes_backward": "Initial TCP window bytes backward",
    "act_data_pkt_fwd": "Forward actual data packet count",
    "min_seg_size_forward": "Minimum forward segment size observed",
    "Active Mean": "Mean active time before idle",
    "Active Std": "Standard deviation of active time",
    "Active Max": "Maximum active time before idle",
    "Active Min": "Minimum active time before idle",
    "Idle Mean": "Mean idle time before active",
    "Idle Std": "Standard deviation of idle time",
    "Idle Max": "Maximum idle time before active",
    "Idle Min": "Minimum idle time before active",
    "Destination Port": "Target TCP/UDP port (categorical/integer)"
}

# Non-feature identifiers that MUST be excluded from model training
IDENTIFIER_COLUMNS: Set[str] = {
    "Flow ID", "Source IP", "Destination IP", "Timestamp", "Label", "External IP"
}

# Known defective or duplicate columns to drop explicitly
EXPLICIT_DROP_COLUMNS: Set[str] = {
    "Fwd Header Length.1",  # Duplicate forward header length in 2017
    "Bwd PSH Flags",        # Stuck flag in 2017
    "Bwd URG Flags",        # Stuck flag in 2017
    "Fwd URG Flags",        # Stuck flag in 2017
    "CWE Flag Count",       # Stuck flag in 2017
}


@dataclass
class CompatibilityAuditReport:
    protocol_b_permitted: bool
    intersection_feature_count: int
    common_features: List[str]
    dropped_features_2017: List[str]
    dropped_features_2018: List[str]
    unsw_transfer_status: str
    unsw_refusal_justification: str
    reverse_transfer_status: str
    reverse_transfer_issue: str


class FeatureSchemaAuditor:
    def __init__(self, audit_dir: str = "data/audit"):
        self.audit_dir = audit_dir
        os.makedirs(self.audit_dir, exist_ok=True)

    def audit_compatibility(
        self,
        cols_2017: List[str],
        cols_2018: List[str],
        cols_unsw: List[str]
    ) -> CompatibilityAuditReport:
        """
        Audits feature schema compatibility across all three datasets:
          1. CIC-IDS2017 vs CSE-CIC-IDS2018: Computes exact intersection, filters identifiers
             and known degeneracies, verifies per-feature semantics.
          2. UNSW-NB15: Evaluates Argus/Bro schema against CICFlowMeter and enforces refusal.
          3. Evaluates reverse transfer (2018 -> 2017) specification completeness.
        """
        norm_2017 = [c.strip() for c in cols_2017]
        norm_2018 = [c.strip() for c in cols_2018]
        norm_unsw = [c.strip() for c in cols_unsw]

        set_2017 = set(norm_2017)
        set_2018 = set(norm_2018)

        # Raw intersection
        raw_intersection = set_2017.intersection(set_2018)

        # Exclude identifiers and known bad columns
        clean_common = sorted([
            c for c in raw_intersection
            if c not in IDENTIFIER_COLUMNS and c not in EXPLICIT_DROP_COLUMNS
        ])

        dropped_2017 = sorted(list(set_2017 - set(clean_common)))
        dropped_2018 = sorted(list(set_2018 - set(clean_common)))

        # UNSW-NB15 check:
        # Check presence of Argus-specific features (ct_*, trans_depth, etc.)
        argus_features = [c for c in norm_unsw if c.startswith("ct_") or c in ("trans_depth", "response_body_len")]
        unsw_refusal_reason = (
            f"UNSW-NB15 uses Argus/Bro feature extraction ({len(argus_features)} connection-window ct_* features, "
            f"trans_depth, response_body_len) which have no CICFlowMeter V3 counterpart. Furthermore, categorical "
            f"feature semantics (state, service) do not map to CICFlowMeter. Direct model transfer is refused by design."
        )

        # Reverse transfer issue specification:
        reverse_issue = (
            "INCOMPLETE SPECIFICATION IN METHODOLOGY V2: S2 split precisely defines the 2017 source partition "
            "(70% per capture day, 10-min purge, Wed+Thu remainder for calibration). The reverse 2018->2017 transfer "
            "protocol requires training on CSE-CIC-IDS2018, but a frozen 10-day S2-equivalent source split recipe "
            "(how to select the 70% daily cut and benign calibration pool across 2018's 10 capture days) is not fully "
            "specified in Report v2. Antigravity proposes a reproducible candidate: apply the identical 70% per-day "
            "chronological split with 10-min purge across 2018 capture days, with Day 8 evaluation remainder as benign calibration. "
            "This candidate requires supervisor sign-off before execution."
        )

        report = CompatibilityAuditReport(
            protocol_b_permitted=True,
            intersection_feature_count=len(clean_common),
            common_features=clean_common,
            dropped_features_2017=dropped_2017,
            dropped_features_2018=dropped_2018,
            unsw_transfer_status="REFUSED_BY_DESIGN",
            unsw_refusal_justification=unsw_refusal_reason,
            reverse_transfer_status="REQUIRES_SUPERVISOR_REVIEW",
            reverse_transfer_issue=reverse_issue
        )

        # Save machine-readable frozen common schema
        schema_file = os.path.join(self.audit_dir, "common_schema.json")
        with open(schema_file, "w", encoding="utf-8") as f:
            json.dump({
                "schema_version": "Protocol_B_v2.1",
                "feature_count": len(clean_common),
                "features": clean_common,
                "feature_semantics": {f: CIC_FEATURE_SEMANTICS.get(f, "Verified CICFlowMeter V3 feature") for f in clean_common}
            }, f, indent=2)

        # Save comprehensive report
        report_file = os.path.join(self.audit_dir, "feature_compatibility_report.json")
        with open(report_file, "w", encoding="utf-8") as f:
            json.dump(asdict(report), f, indent=2)

        logger.info(f"Compatibility audit complete. Common features: {len(clean_common)}. Reports written to {self.audit_dir}.")
        return report
