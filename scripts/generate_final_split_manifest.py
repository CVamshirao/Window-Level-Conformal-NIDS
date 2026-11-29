import json

final_split_manifest = {
    "manifest_version": "Phase_2_Final_v2.0",
    "methodology_governance": "NIDS_Methodology_Final_v3.2.3",
    "status": "FROZEN_PRETRAINING_SPECIFICATION",
    "class_taxonomy": {
        "num_monitored_channels": 6,
        "background_class": "BENIGN (Class 0)",
        "monitored_attack_channels": [
            {"channel_id": 1, "name": "FTP-BRUTE", "eval_metric": "Recall / Conformal Budget"},
            {"channel_id": 2, "name": "DOS-SLOWLORIS", "eval_metric": "Recall / Conformal Budget"},
            {"channel_id": 3, "name": "DOS-SLOWHTTPTEST", "eval_metric": "Recall / Conformal Budget"},
            {"channel_id": 4, "name": "DOS-GOLDENEYE", "eval_metric": "Recall / Conformal Budget"},
            {"channel_id": 5, "name": "WEB", "eval_metric": "Recall / Conformal Budget"},
            {"channel_id": 6, "name": "BOT", "eval_metric": "Recall / Conformal Budget"}
        ],
        "open_world_categories": [
            {"name": "DOS-HULK", "treatment": "Separately evaluated open-world category; omitted from primary K=6 training loss."},
            {"name": "DDOS", "treatment": "Separately evaluated open-world category; out-of-session evaluation."},
            {"name": "PORTSCAN", "treatment": "Separately evaluated open-world category; 2017 Friday test evaluation."},
            {"name": "SSH-BRUTE", "treatment": "Separately evaluated open-world category."},
            {"name": "INFILTRATION", "treatment": "Excluded-Tiny category in 2017; out-of-session evaluation in 2018."},
            {"name": "HEARTBLEED", "treatment": "Excluded-Tiny category (N=11)."}
        ]
    },
    "feature_schema": {
        "num_features": 73,
        "derivation": "Canonical 74-feature baseline minus Source Port (omitted in 2018 CSVs; client ephemeral port). Destination Port strictly excluded in both datasets to prevent port-shortcut learning.",
        "schema_manifest": "PHASE_2_FINAL_FEATURE_SCHEMA.csv"
    },
    "preprocessing_and_imputation": {
        "fitting_scope": "TRAINING_SPLIT_ONLY",
        "frozen_parameters": {
            "flow_bytes_s_imputation": "Fitted on Training split medians only",
            "flow_packets_s_imputation": "Fitted on Training split medians only",
            "throughput_clipping": "Fitted on Training split 99.9th percentiles only"
        },
        "evaluation_rule": "Validation, Calibration, and Test splits transformed using frozen training parameters without refitting. Zero data leakage."
    },
    "conformal_calibration_parameters": {
        "primary_delta_joint": 0.10,
        "sensitivity_delta_joint": 0.05,
        "target_false_alarm_budget": "k* = 0 false alarms per 15-minute window",
        "m1_union_bound_allocation": {
            "num_channels": 6,
            "primary_delta_c": 0.016666666666666666,
            "sensitivity_delta_c": 0.008333333333333333,
            "formula": "delta_c = delta_joint / K = 0.10 / 6"
        },
        "b_cal_windows": {
            "CIC-IDS2017": {
                "clean_calibration_windows": 14,
                "j_order_statistic_m2_primary": 1,
                "j_order_statistic_m1_primary": 0,
                "m1_calibrated_rule": "tau_c = max_{b=1..14} S_b (due to j=0, zero window breaches allowed)",
                "m2_feasibility_gate_rule": "If validation-derived quantile path fails compliance on calibration windows, fallback to M1 is mandatory."
            },
            "CSE-CIC-IDS2018": {
                "clean_calibration_windows": 53,
                "j_order_statistic_m2_primary": 5,
                "j_order_statistic_m1_primary": 0,
                "m1_calibrated_rule": "tau_c = max_{b=1..53} S_b (due to j=0, zero window breaches allowed)",
                "m2_feasibility_gate_rule": "Evaluated against 53 clean calibration windows. Fallback to M1 if gate fails."
            }
        },
        "cross_dataset_certification_boundary": {
            "certification_status": "UNCERTIFIED_EXPLORATORY_STRESS_TEST",
            "statistical_justification": "Conformal finite-sample guarantees require exchangeability between calibration and test data. Cross-dataset transfer across distinct network architectures (UNB university network vs AWS EC2 cloud VPC) violates exchangeability. Formal validity cannot be certified cross-dataset."
        }
    },
    "chronological_partitions": {
        "CIC-IDS2017": {
            "train": {
                "date_boundaries": "2017-07-03 09:00:00 to 2017-07-07 10:30:00",
                "days": ["Monday (all)", "Tuesday (09:00-12:00 FTP)", "Wednesday (09:00-11:00 DoS)", "Thursday (09:00-12:00 Web)", "Friday (09:00-10:30 Botnet early)"],
                "total_flows": 1037302,
                "benign_flows": 1035835,
                "monitored_attack_flows": 1467,
                "bot_flows": 1467
            },
            "purge_1": {"duration": "15 minutes (2017-07-07 10:30:00 to 10:45:00)", "flows": "Quarantined buffer flows"},
            "validation": {
                "date_boundaries": "2017-07-07 10:45:00 to 11:30:00",
                "total_flows": 77429,
                "benign_flows": 77359,
                "monitored_attack_flows": 70,
                "bot_flows": 70
            },
            "purge_2": {"duration": "15 minutes (2017-07-07 11:30:00 to 11:45:00)", "flows": "Quarantined buffer flows"},
            "calibration": {
                "date_boundaries": "2017-07-05 to 2017-07-07 (clean benign remainder windows)",
                "total_windows": 20,
                "clean_retained_windows": 14,
                "contaminated_dropped_windows": 6,
                "total_benign_flows": 287690,
                "bot_flows": 0
            },
            "holdout_sensitivity": {
                "date_boundaries": "2017-07-07 11:45:00 to 12:30:00",
                "total_flows": 52918,
                "bot_flows": 366
            },
            "test": {
                "date_boundaries": "2017-07-07 13:00:00 to 17:00:00",
                "total_windows": 44,
                "total_flows": 992327,
                "benign_flows": 702570,
                "attacks": ["DDOS (128027)", "PORTSCAN (158558)", "SSH-BRUTE (3143)", "INFILTRATION (18)", "HEARTBLEED (11)"]
            }
        },
        "CSE-CIC-IDS2018": {
            "train": {
                "date_boundaries": "2018-02-14 09:00 to 2018-03-02 12:00",
                "days": [
                    "Wednesday 14-02-2018 09:00-14:00 (FTP-Brute early 60%)",
                    "Thursday 15-02-2018 09:00-14:00 (DoS GoldenEye early 60%)",
                    "Friday 16-02-2018 09:00-14:00 (DoS SlowHTTPTest/Hulk early 60%)",
                    "Thuesday 20-02-2018 09:00-17:00 (DDoS LOIC full campaign)",
                    "Thursday 22-02-2018 09:00-17:00 (Web Attacks full campaign - Day A)",
                    "Wednesday 28-02-2018 09:00-17:00 (Infiltration full campaign - Day A)",
                    "Friday 02-03-2018 09:00-13:30 (Botnet early 60%)"
                ],
                "benign_capping": "Capped at 2,000,000 flows using time-distributed systematic sampling (seed 2026)",
                "target_flows": "~3,500,000 flows"
            },
            "purge_buffers": {
                "quarantine_rule": "15-minute buffers between intra-day train, validation, calibration, and test intervals. Quarantined flows discarded to prevent TCP flow straddling."
            },
            "validation": {
                "date_boundaries": "Intermediate 10% chronological slices from 14-Feb, 15-Feb, 16-Feb, 02-Mar",
                "target_flows": "~300,000 flows"
            },
            "calibration": {
                "date_boundaries": "Clean benign 15-minute windows following purge buffers from 14-Feb, 15-Feb, 22-Feb, 02-Mar",
                "clean_windows_count": 53,
                "capping": "UNCAPPED",
                "target_benign_flows": "~200,000 flows"
            },
            "test": {
                "date_boundaries": "2018-02-21, 2018-02-23, 2018-03-01 full campaigns + remaining 20% held-out test windows",
                "days": [
                    "Wednesday 21-02-2018 (DDoS HOIC full campaign - out-of-session evaluation)",
                    "Friday 23-02-2018 (Web Attacks full campaign - Day B out-of-session evaluation)",
                    "Thursday 01-03-2018 (Infiltration full campaign - Day B out-of-session evaluation)",
                    "Held-out test windows (remaining 20%) from 14-Feb, 15-Feb, 16-Feb, 02-Mar (Botnet)"
                ],
                "capping": "UNCAPPED (100% evaluated)",
                "target_flows": "~2,500,000 flows"
            }
        }
    }
}

with open('deliverables/phase_2/manifests/PHASE_2_FINAL_SPLIT_MANIFEST.json', 'w') as f:
    json.dump(final_split_manifest, f, indent=2)

with open('PHASE_2_FINAL_SPLIT_MANIFEST.json', 'w') as f:
    json.dump(final_split_manifest, f, indent=2)

print("Saved PHASE_2_FINAL_SPLIT_MANIFEST.json successfully.")

