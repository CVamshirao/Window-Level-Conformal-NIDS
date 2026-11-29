import json

split_manifest = {
    "manifest_version": "Phase_2_v1.0",
    "design_standard": "NIDS_Methodology_Final_v3.2.3",
    "experimental_phase": "Phase 2 Combined CIC-IDS2017 + CSE-CIC-IDS2018 NIDS",
    "common_feature_schema": {
        "feature_count": 73,
        "feature_selection_rule": "Exact 1:1 intersection of canonical CICFlowMeter statistical features; Destination Port and Source Port strictly excluded to prevent port-shortcut learning.",
        "dropped_features": [
            "Destination Port (Shortcut prevention per v3.2.3)",
            "Source Port (Absent in 2018 CSVs; ephemeral client port)",
            "Fwd Header Length.1 (Duplicated in 2017; omitted in 2018)",
            "Flow ID (Identifier)",
            "Src IP (Identifier)",
            "Dst IP (Identifier)",
            "Timestamp (Temporal metadata preserved separately for Tier 2 stateful tracking)"
        ]
    },
    "duplicate_prevention_policy": {
        "bigflow_v2_2_status": "EXCLUDED FROM TRAINING",
        "reason": "BigFlow V2.2 (NF-CSE-CIC-IDS2018-v3) is an nProbe NetFlow extraction of the identical raw PCAPs that comprise the official AWS CSE-CIC-IDS2018 CSVs. Co-mingling both would cause near-duplicate/identical flow double counting and schema incompatibility (55 NetFlow features vs 73 CICFlowMeter features). BigFlow V2.2 remains frozen as a supplementary empirical audit only."
    },
    "attack_channel_harmonization": {
        "BENIGN": {"2017_label": "BENIGN", "2018_label": "Benign", "canonical_channel": "BENIGN"},
        "DOS-HULK": {"2017_label": "DoS Hulk", "2018_label": "DoS attacks-Hulk", "canonical_channel": "DOS-HULK"},
        "DOS-GOLDENEYE": {"2017_label": "DoS GoldenEye", "2018_label": "DoS attacks-GoldenEye", "canonical_channel": "DOS-GOLDENEYE"},
        "DOS-SLOWLORIS": {"2017_label": "DoS Slowloris", "2018_label": "DoS attacks-Slowloris", "canonical_channel": "DOS-SLOWLORIS"},
        "DOS-SLOWHTTPTEST": {"2017_label": "DoS Slowhttptest", "2018_label": "DoS attacks-SlowHTTPTest", "canonical_channel": "DOS-SLOWHTTPTEST"},
        "DDOS": {"2017_label": "DDoS", "2018_label": ["DDOS attack-HOIC", "DDoS attacks-LOIC-HTTP", "DDOS attack-LOIC-UDP"], "canonical_channel": "DDOS"},
        "FTP-BRUTE": {"2017_label": "FTP-Patator", "2018_label": "FTP-BruteForce", "canonical_channel": "FTP-BRUTE"},
        "SSH-BRUTE": {"2017_label": "SSH-Patator", "2018_label": "SSH-Bruteforce", "canonical_channel": "SSH-BRUTE"},
        "WEB": {"2017_label": ["Web Attack - Brute Force", "Web Attack - XSS", "Web Attack - Sql Injection"], "2018_label": ["Brute Force -Web", "Brute Force -XSS", "SQL Injection"], "canonical_channel": "WEB"},
        "BOT": {"2017_label": "Bot", "2018_label": "Bot", "canonical_channel": "BOT"},
        "PORTSCAN": {"2017_label": "PortScan", "2018_label": "N/A (Source 2017 only)", "canonical_channel": "PORTSCAN"},
        "INFILTRATION": {"2017_label": "Infiltration", "2018_label": "Infilteration", "canonical_channel": "INFILTRATION (Excluded-Tiny in conformal)"},
        "HEARTBLEED": {"2017_label": "Heartbleed", "2018_label": "N/A (Source 2017 only)", "canonical_channel": "HEARTBLEED (Excluded-Tiny in conformal)"}
    },
    "dataset_splits": {
        "CIC-IDS2017": {
            "train": {
                "role": "TRAIN",
                "days": ["Monday (2017-07-03)", "Tuesday (2017-07-04)", "Wednesday early (2017-07-05)", "Thursday Web (2017-07-06)", "Friday Botnet early (2017-07-07)"],
                "total_flows": 1037302,
                "benign_flows": 1035835,
                "attack_flows": 1467,
                "source_path": "data/processed/train_primary.parquet"
            },
            "validation": {
                "role": "VAL",
                "days": ["Thursday Web intermediate", "Wednesday DoS intermediate", "Friday Botnet intermediate"],
                "total_flows": 77429,
                "benign_flows": 77359,
                "attack_flows": 70,
                "source_path": "data/processed/val.parquet"
            },
            "calibration": {
                "role": "CALIBRATION",
                "days": ["Wednesday remainder", "Thursday remainder", "Monday remainder"],
                "windows_total": 20,
                "clean_retained_windows": 14,
                "contaminated_dropped_windows": 6,
                "total_benign_flows": 287690,
                "source_path": "data/processed/cal.parquet"
            },
            "holdout_validation": {
                "role": "HOLDOUT_SENSITIVITY",
                "days": ["Friday Botnet holdout"],
                "total_flows": 52918,
                "bot_flows": 366,
                "source_path": "data/processed/holdout.parquet"
            },
            "test": {
                "role": "TEST_INDEPENDENT",
                "days": ["Friday afternoon (2017-07-07)"],
                "total_windows": 44,
                "total_flows": 992327,
                "benign_flows": 702570,
                "attack_flows": 289757,
                "attacks_present": ["DDOS (128027)", "PORTSCAN (158558)", "SSH-BRUTE (3143)", "INFILTRATION (18)", "HEARTBLEED (11)"],
                "source_path": "data/processed/test.parquet"
            }
        },
        "CSE-CIC-IDS2018": {
            "train": {
                "role": "TRAIN",
                "days": [
                    "Wednesday 14-02-2018 (FTP/SSH Brute early 60%)",
                    "Thursday 15-02-2018 (DoS GoldenEye early 60%)",
                    "Friday 16-02-2018 (DoS SlowHTTPTest/Hulk early 60%)",
                    "Thuesday 20-02-2018 (DDoS LOIC full campaign)",
                    "Thursday 22-02-2018 (Web Attacks full campaign)",
                    "Wednesday 28-02-2018 (Infiltration full campaign)",
                    "Friday 02-03-2018 (Botnet early 60%)"
                ],
                "benign_capping_strategy": "time_distributed_systematic_sampling (max 2,000,000 benign flows)",
                "random_seed": 2026,
                "target_flows": "~3,500,000 flows"
            },
            "validation": {
                "role": "VAL",
                "days": ["10% chronological slice following 15-min purge from 14-Feb, 15-Feb, 16-Feb, 02-Mar"],
                "target_flows": "~300,000 flows"
            },
            "calibration": {
                "role": "CALIBRATION",
                "days": ["Clean benign 15-minute windows from 14-Feb, 15-Feb, 22-Feb, 02-Mar following purge buffers"],
                "target_clean_windows": 53,
                "capping_permitted": False,
                "target_benign_flows": "~200,000 flows"
            },
            "test": {
                "role": "TEST_INDEPENDENT",
                "days": [
                    "Wednesday 21-02-2018 (DDoS HOIC full campaign - out-of-session evaluation)",
                    "Friday 23-02-2018 (Web Attacks full campaign - out-of-session evaluation)",
                    "Thursday 01-03-2018 (Infiltration full campaign - out-of-session evaluation)",
                    "Remaining 20% held-out test windows from 14-Feb, 15-Feb, 16-Feb, 02-Mar (Botnet)"
                ],
                "capping_permitted": False,
                "target_flows": "~2,500,000 flows"
            }
        }
    },
    "purge_rules": {
        "inter_partition_purge_minutes": 15,
        "inter_campaign_purge_minutes": 60,
        "enforcement": "Quarantined buffer flows discarded to prevent TCP flow straddling and session temporal autocorrelation."
    },
    "cross_dataset_evaluation_protocol": {
        "model_configurations": [
            {"id": "M_2017", "training_data": "CIC-IDS2017 Train", "features": 73},
            {"id": "M_2018", "training_data": "CSE-CIC-IDS2018 Train", "features": 73},
            {"id": "M_COMBINED", "training_data": "CIC-IDS2017 + CSE-CIC-IDS2018 Train", "features": 73}
        ],
        "test_evaluations": [
            {"eval_id": "TEST_2017", "test_set": "CIC-IDS2017 Test (44 windows, 992327 flows)", "metrics": ["Accuracy", "F1", "FPR", "Window Breach Rate", "Botnet PR-AUC"]},
            {"eval_id": "TEST_2018", "test_set": "CSE-CIC-IDS2018 Test (~2500000 flows)", "metrics": ["Accuracy", "F1", "FPR", "Window Breach Rate", "Botnet PR-AUC"]}
        ],
        "reporting_rule": "All test metrics must be reported independently for 2017 Test and 2018 Test. Never merge test sets into a pooled aggregate metric."
    },
    "conformal_calibration_guarantee_boundary": {
        "intra_dataset_calibration": "Certified under finite-sample conformal guarantee with pre-registered feasibility gate (B >= 14, k*=0, delta=0.05).",
        "cross_dataset_transfer": "Exchangeability is mathematically not guaranteed across distinct enterprise architectures (UNB university network vs AWS EC2 cloud VPC). Cross-dataset conformal bounds must be designated as uncertified empirical stress-tests."
    }
}

with open('deliverables/phase_2/manifests/PHASE_2_SPLIT_MANIFEST.json', 'w') as f:
    json.dump(split_manifest, f, indent=2)

with open('PHASE_2_SPLIT_MANIFEST.json', 'w') as f:
    json.dump(split_manifest, f, indent=2)

print("Saved PHASE_2_SPLIT_MANIFEST.json successfully.")

