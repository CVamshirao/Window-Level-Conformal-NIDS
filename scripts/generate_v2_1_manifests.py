import json
import os
import pandas as pd
import numpy as np

out_dir = "deliverables/bigflow_cohort_design/revised_pure_cse_audit"
manifest_dir = os.path.join(out_dir, "audit_manifests")

# Load V2.0 manifests to preserve base accounting
with open(os.path.join(manifest_dir, "pure_cse_role_ledger_v2.json")) as f:
    ledger_v2 = json.load(f)

with open(os.path.join(manifest_dir, "pure_cse_windows_manifest_v2.json")) as f:
    windows_v2 = json.load(f)

df_w = pd.DataFrame(windows_v2)
df_w["start_dt"] = pd.to_datetime(df_w["start_time"])
df_w["end_dt"] = pd.to_datetime(df_w["end_time"])
df_w["date"] = df_w["start_dt"].dt.date

cal_clean = df_w[(df_w["b2_role"] == "CALIBRATION") & (df_w["is_clean_benign"])].copy()
test_clean = df_w[(df_w["b2_role"] == "TEST") & (df_w["is_clean_benign"])].copy()
cal_all = df_w[df_w["b2_role"] == "CALIBRATION"].copy()
test_all = df_w[df_w["b2_role"] == "TEST"].copy()

def get_stats_dict(s):
    return {
        "N": len(s),
        "mean": round(float(np.mean(s)), 4),
        "std": round(float(np.std(s, ddof=1)), 4),
        "min": float(np.min(s)),
        "q1_25": float(np.percentile(s, 25)),
        "median": float(np.median(s)),
        "q3_75": float(np.percentile(s, 75)),
        "max": float(np.max(s)),
        "iqr": float(np.percentile(s, 75) - np.percentile(s, 25)),
        "sum": int(np.sum(s))
    }

drift_analysis = {
    "manifest_version": "v2.1",
    "comparison_1_comparable_clean_benign_windows": {
        "description": "Strict comparison between certified clean benign calibration windows and clean benign test windows",
        "calibration_clean_pool_B": get_stats_dict(cal_clean["total_flows"]),
        "test_clean_pool": get_stats_dict(test_clean["total_flows"]),
        "date_distribution": {
            "calibration_clean": cal_clean.groupby("date").agg(windows=("window_id", "count"), total_flows=("total_flows", "sum"), median_flows=("total_flows", "median")).to_dict(orient="index"),
            "test_clean": test_clean.groupby("date").agg(windows=("window_id", "count"), total_flows=("total_flows", "sum"), median_flows=("total_flows", "median")).to_dict(orient="index")
        },
        "session_distribution": {
            "calibration_clean": cal_clean.groupby("session_id").agg(windows=("window_id", "count"), total_flows=("total_flows", "sum"), median_flows=("total_flows", "median")).to_dict(orient="index"),
            "test_clean": test_clean.groupby("session_id").agg(windows=("window_id", "count"), total_flows=("total_flows", "sum"), median_flows=("total_flows", "median")).to_dict(orient="index")
        }
    },
    "comparison_2_all_windows_descriptive": {
        "description": "Descriptive macro-scale comparison across all calibration windows and all test windows",
        "all_calibration_windows_total_flows": get_stats_dict(cal_all["total_flows"]),
        "all_calibration_windows_benign_flows": get_stats_dict(cal_all["benign_flows"]),
        "all_test_windows_total_flows": get_stats_dict(test_all["total_flows"]),
        "all_test_windows_benign_flows": get_stats_dict(test_all["benign_flows"]),
        "date_distribution": {
            "all_calibration": cal_all.groupby("date").agg(windows=("window_id", "count"), clean_windows=("is_clean_benign", "sum"), total_flows=("total_flows", "sum"), benign_flows=("benign_flows", "sum"), attack_flows=("attack_flows", "sum")).to_dict(orient="index"),
            "all_test": test_all.groupby("date").agg(windows=("window_id", "count"), clean_windows=("is_clean_benign", "sum"), total_flows=("total_flows", "sum"), benign_flows=("benign_flows", "sum"), attack_flows=("attack_flows", "sum")).to_dict(orient="index")
        }
    },
    "interpretation_and_limitations": {
        "exchangeability_status": "VIOLATED. Extreme operational and diurnal drift between calibration epoch and test epoch.",
        "conformal_guarantee": "No theoretical finite-sample marginal coverage guarantee holds. Conformal calibration functions as an empirical heuristic threshold.",
        "held_out_attack_categories": "Bot and Infilteration must be treated methodologically as held-out attack categories resulting from the day-by-day split, not assumed to be natural zero-day exploits.",
        "role_of_bigflow": "Empirical supplementary drift study. CIC-IDS2017 remains the primary dissertation experiment under methodology v3.2.3."
    }
}

# Convert date keys to strings for JSON
def convert_keys(obj):
    if isinstance(obj, dict):
        return {str(k): convert_keys(v) for k, v in obj.items()}
    return obj

with open(os.path.join(manifest_dir, "pure_cse_drift_comparison_v2_1.json"), "w") as f:
    json.dump(convert_keys(drift_analysis), f, indent=2)

# V2.1 Summary Manifest
summary_v2_1 = {
    "manifest_version": "v2.1",
    "cohort_name": "NF-CSE-CIC-IDS2018-v3 Pure Sub-Cohort",
    "dataset": "BigFlow-NIDS Version 2",
    "source_dataset": "NF-CSE-CIC-IDS2018-v3",
    "source_purity": "100.0% pure NF-CSE-CIC-IDS2018-v3 (Zero foreign records)",
    "discrepancy_reconciliations": {
        "partition_50_interval_reconciliation": {
            "interval_row_bounds": "0 to 7209",
            "total_rows_in_interval": 7210,
            "selected_cse_rows": 6804,
            "foreign_unsw_nb15_rows": 406,
            "arithmetic_identity": "6804 CSE + 406 NB15 = 7210 total rows",
            "note_on_405": "405 was an off-by-one fencepost error (7209 - 6804 = 405 instead of 7209 - 0 + 1 - 6804 = 406)."
        },
        "partition_49_exact_segmentation": {
            "total_rows": 1000000,
            "pure_cse_prefix": "Rows 0 to 954,340 (954,341 rows, 100.0% pure CSE)",
            "interleaved_tail": "Rows 954,341 to 999,999 (45,659 rows: 42,921 CSE, 2,738 UNSW-NB15)",
            "total_foreign_rows_2015": 2738,
            "total_cse_rows_strict": 997262,
            "row_242351_status": "Row 242351 (Feb 22 2018, destination 172.31.67.50) is an authentic CSE flow. Excluded under old prefix heuristic (yielding 997,261 CSE); included under strict ground truth (yielding 997,262 CSE)."
        },
        "exact_integer_segment_sums": {
            "heuristic_v2_0": {
                "part_48": 672263,
                "part_49_internal": 991848,
                "part_50_internal": 6781,
                "internal_sum": 1670892,
                "part_49_external": 5413,
                "part_50_external": 23,
                "external_sum": 5436,
                "cohort_total": 1676328,
                "exact_difference": 5436
            },
            "reported_in_prompt_explanation": {
                "preliminary_part_49_internal_reported": 991849,
                "preliminary_sum": 1670893,
                "preliminary_total": 1676328,
                "difference": 5435,
                "explanation": "1676328 - 1670893 = 5435. The 1-flow discrepancy (5435 vs 5436) arose from mixing the strict internal count for Part 49 (991,849, containing row 242351) with the heuristic cohort total (1676328, lacking row 242351)."
            }
        }
    },
    "cohort_flow_accounting": {
        "cohort_total_flows_v2_0": 1676328,
        "cohort_total_flows_v2_1_strict": 1676329,
        "total_benign_flows": 1459389,
        "total_attack_flows": 216939,
        "total_15m_windows": 486,
        "clean_windows_total": 307,
        "attack_windows_total": 179,
        "clean_calibration_pool_B": 53,
        "order_statistic_rank_floor_met": True
    },
    "methodology_status": {
        "primary_dissertation_experiment": "CIC-IDS2017 under methodology v3.2.3 (FROZEN AND UNMODIFIED)",
        "bigflow_experiment_scope": "Empirical supplementary domain-shift study (ZERO MODEL TRAINING)",
        "conformal_validity_qualification": "Empirical heuristic thresholding; finite-sample coverage guarantee not claimed due to demonstrated exchangeability violation."
    }
}

with open(os.path.join(manifest_dir, "pure_cse_summary_v2_1.json"), "w") as f:
    json.dump(summary_v2_1, f, indent=2)

# Copy V2 role ledger to V2.1 with updated metadata
ledger_v2_1 = ledger_v2.copy()
ledger_v2_1["manifest_version"] = "v2.1"
ledger_v2_1["methodology_scope"] = "Empirical supplementary drift study (CIC-IDS2017 remains primary under v3.2.3)"
with open(os.path.join(manifest_dir, "pure_cse_role_ledger_v2_1.json"), "w") as f:
    json.dump(ledger_v2_1, f, indent=2)

print("Generated all V2.1 manifests successfully!")

