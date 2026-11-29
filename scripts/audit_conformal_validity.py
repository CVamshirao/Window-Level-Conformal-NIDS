import json
import pandas as pd
import numpy as np

manifest_path = "deliverables/bigflow_cohort_design/revised_pure_cse_audit/audit_manifests/pure_cse_windows_manifest.json"
with open(manifest_path) as f:
    windows = json.load(f)

df_w = pd.DataFrame(windows)
df_w["start_dt"] = pd.to_datetime(df_w["start_time"])
df_w["end_dt"] = pd.to_datetime(df_w["end_time"])
df_w["date"] = df_w["start_dt"].dt.date
df_w["hour"] = df_w["start_dt"].dt.hour

# 1. Clean Calibration Windows
cal_clean = df_w[(df_w["b2_role"] == "CALIBRATION") & (df_w["is_clean_benign"])].copy()
print("=== 53 CLEAN CALIBRATION WINDOWS AUDIT ===")
print(f"Total count: {len(cal_clean)}")
print(f"Total flows: {cal_clean['total_flows'].sum():,}")
print("\nDistribution by Date:")
print(cal_clean.groupby("date").agg(
    windows=("window_id", "count"),
    min_flows=("total_flows", "min"),
    mean_flows=("total_flows", "mean"),
    max_flows=("total_flows", "max"),
    total_flows=("total_flows", "sum")
))

print("\nDistribution by Session:")
print(cal_clean.groupby("session_id").agg(
    windows=("window_id", "count"),
    min_flows=("total_flows", "min"),
    mean_flows=("total_flows", "mean"),
    max_flows=("total_flows", "max"),
    total_flows=("total_flows", "sum")
))

# 2. Test Benign Windows
test_clean = df_w[(df_w["b2_role"] == "TEST") & (df_w["is_clean_benign"])].copy()
print("\n=== TEST CLEAN BENIGN WINDOWS AUDIT ===")
print(f"Total count: {len(test_clean)}")
print(f"Total flows: {test_clean['total_flows'].sum():,}")
print("\nDistribution by Date:")
print(test_clean.groupby("date").agg(
    windows=("window_id", "count"),
    min_flows=("total_flows", "min"),
    mean_flows=("total_flows", "mean"),
    max_flows=("total_flows", "max"),
    total_flows=("total_flows", "sum")
))

# 3. Distribution Comparison: Calibration Clean vs Test Clean
def summarize_dist(series, name):
    return {
        "Name": name,
        "N": len(series),
        "Mean": series.mean(),
        "Std": series.std(),
        "Min": series.min(),
        "Q25": series.quantile(0.25),
        "Median": series.median(),
        "Q75": series.quantile(0.75),
        "Max": series.max(),
        "IQR": series.quantile(0.75) - series.quantile(0.25)
    }

stats_cal = summarize_dist(cal_clean["total_flows"], "Clean Calibration Windows")
stats_test_clean = summarize_dist(test_clean["total_flows"], "Clean Test Windows")
# Also all test windows benign flow count
stats_test_benign = summarize_dist(df_w[df_w["b2_role"] == "TEST"]["benign_flows"], "All Test Windows (Benign Flows)")

df_stats = pd.DataFrame([stats_cal, stats_test_clean, stats_test_benign])
print("\n=== FLOW COUNT DISTRIBUTION COMPARISON ===")
print(df_stats.to_string(index=False))

# Hourly diurnal distribution
print("\nHourly distribution - Clean Calibration:")
print(cal_clean["hour"].value_counts().sort_index().to_dict())

print("\nHourly distribution - Clean Test:")
print(test_clean["hour"].value_counts().sort_index().to_dict())

# Temporal gap between calibration and test
cal_end = cal_clean["end_dt"].max()
test_start = df_w[df_w["b2_role"] == "TEST"]["start_dt"].min()
print(f"\nCalibration End: {cal_end}")
print(f"Test Start:        {test_start}")
print(f"Separation:        {test_start - cal_end}")

