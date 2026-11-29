import json
import pandas as pd
import numpy as np

manifest_path = "deliverables/bigflow_cohort_design/revised_pure_cse_audit/audit_manifests/pure_cse_windows_manifest_v2.json"
with open(manifest_path) as f:
    windows = json.load(f)

df_w = pd.DataFrame(windows)
df_w["start_dt"] = pd.to_datetime(df_w["start_time"])
df_w["end_dt"] = pd.to_datetime(df_w["end_time"])
df_w["date"] = df_w["start_dt"].dt.date
df_w["hour"] = df_w["start_dt"].dt.hour

cal_clean = df_w[(df_w["b2_role"] == "CALIBRATION") & (df_w["is_clean_benign"])].copy()
test_clean = df_w[(df_w["b2_role"] == "TEST") & (df_w["is_clean_benign"])].copy()

cal_all = df_w[df_w["b2_role"] == "CALIBRATION"].copy()
test_all = df_w[df_w["b2_role"] == "TEST"].copy()

def get_stats(series, label):
    return {
        "Cohort": label,
        "N": len(series),
        "Mean": float(np.mean(series)),
        "Std": float(np.std(series, ddof=1)),
        "Min": float(np.min(series)),
        "Q1_25": float(np.percentile(series, 25)),
        "Median": float(np.median(series)),
        "Q3_75": float(np.percentile(series, 75)),
        "Max": float(np.max(series)),
        "IQR": float(np.percentile(series, 75) - np.percentile(series, 25)),
        "Sum": int(np.sum(series))
    }

print("=== COMPARISON 1: STRICTLY COMPARABLE CLEAN BENIGN WINDOWS ===")
stats_c1 = [
    get_stats(cal_clean["total_flows"], "Clean Calibration Windows (B=53)"),
    get_stats(test_clean["total_flows"], "Clean Test Windows (N=41)")
]
df_c1 = pd.DataFrame(stats_c1)
print(df_c1.to_string(index=False))

print("\n--- Date Distributions (Clean Windows) ---")
print("Clean Calibration by Date:")
print(cal_clean.groupby("date").agg(windows=("window_id", "count"), total_flows=("total_flows", "sum"), mean_flows=("total_flows", "mean"), median_flows=("total_flows", "median")))
print("\nClean Test by Date:")
print(test_clean.groupby("date").agg(windows=("window_id", "count"), total_flows=("total_flows", "sum"), mean_flows=("total_flows", "mean"), median_flows=("total_flows", "median")))

print("\n--- Session Distributions (Clean Windows) ---")
print("Clean Calibration by Session:")
print(cal_clean.groupby("session_id").agg(windows=("window_id", "count"), total_flows=("total_flows", "sum"), mean_flows=("total_flows", "mean"), median_flows=("total_flows", "median")))
print("\nClean Test by Session:")
print(test_clean.groupby("session_id").agg(windows=("window_id", "count"), total_flows=("total_flows", "sum"), mean_flows=("total_flows", "mean"), median_flows=("total_flows", "median")))

print("\n=== COMPARISON 2: ALL CALIBRATION VS ALL TEST WINDOWS (DESCRIPTIVE) ===")
stats_c2 = [
    get_stats(cal_all["total_flows"], "All Calibration Windows (Total Flows, N=72)"),
    get_stats(cal_all["benign_flows"], "All Calibration Windows (Benign Flows, N=72)"),
    get_stats(test_all["total_flows"], "All Test Windows (Total Flows, N=120)"),
    get_stats(test_all["benign_flows"], "All Test Windows (Benign Flows, N=120)"),
]
df_c2 = pd.DataFrame(stats_c2)
print(df_c2.to_string(index=False))

print("\n--- Date Distributions (All Windows) ---")
print("All Calibration by Date:")
print(cal_all.groupby("date").agg(windows=("window_id", "count"), clean_w=("is_clean_benign", "sum"), total_flows=("total_flows", "sum"), benign_flows=("benign_flows", "sum"), attack_flows=("attack_flows", "sum")))
print("\nAll Test by Date:")
print(test_all.groupby("date").agg(windows=("window_id", "count"), clean_w=("is_clean_benign", "sum"), total_flows=("total_flows", "sum"), benign_flows=("benign_flows", "sum"), attack_flows=("attack_flows", "sum")))

print("\n--- Session Distributions (All Windows) ---")
print("All Calibration by Session:")
print(cal_all.groupby("session_id").agg(windows=("window_id", "count"), clean_w=("is_clean_benign", "sum"), total_flows=("total_flows", "sum"), benign_flows=("benign_flows", "sum"), attack_flows=("attack_flows", "sum")))
print("\nAll Test by Session:")
print(test_all.groupby("session_id").agg(windows=("window_id", "count"), clean_w=("is_clean_benign", "sum"), total_flows=("total_flows", "sum"), benign_flows=("benign_flows", "sum"), attack_flows=("attack_flows", "sum")))

