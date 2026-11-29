import pyarrow.parquet as pq
import pandas as pd
import numpy as np
import json
from collections import Counter

# Load the exact window manifest
manifest_path = "deliverables/bigflow_cohort_design/revised_pure_cse_audit/audit_manifests/pure_cse_windows_manifest.json"
with open(manifest_path) as f:
    windows = json.load(f)

df_w = pd.DataFrame(windows)

print(f"Total windows: {len(df_w)}")
print("Role counts:")
print(df_w["b2_role"].value_counts())

# Group by role
roles = ["TRAIN", "PURGE_1", "VALIDATION", "PURGE_2", "CALIBRATION", "PURGE_3", "TEST"]
role_summary = {}

for r in roles:
    sub = df_w[df_w["b2_role"] == r]
    tot_flows = sub["total_flows"].sum()
    b_flows = sub["benign_flows"].sum()
    a_flows = sub["attack_flows"].sum()
    n_windows = len(sub)
    n_clean = sub["is_clean_benign"].sum()
    n_atk = n_windows - n_clean
    
    # Class breakdown
    atk_counter = Counter()
    for w in sub.to_dict(orient="records"):
        for atk, c in w["attacks"].items():
            atk_counter[atk] += c
            
    role_summary[r] = {
        "num_windows": n_windows,
        "clean_windows": int(n_clean),
        "attack_windows": int(n_atk),
        "total_flows": int(tot_flows),
        "benign_flows": int(b_flows),
        "attack_flows": int(a_flows),
        "attacks": dict(atk_counter)
    }

# Specifically for CALIBRATION, split into retained (clean) vs dropped (contaminated per D14)
cal_sub = df_w[df_w["b2_role"] == "CALIBRATION"]
cal_clean = cal_sub[cal_sub["is_clean_benign"]]
cal_dropped = cal_sub[~cal_sub["is_clean_benign"]]

role_summary["CALIBRATION_RETAINED_CLEAN"] = {
    "num_windows": len(cal_clean),
    "total_flows": int(cal_clean["total_flows"].sum()),
    "benign_flows": int(cal_clean["benign_flows"].sum()),
    "attack_flows": int(cal_clean["attack_flows"].sum()),
    "attacks": {}
}

cal_drop_attacks = Counter()
for w in cal_dropped.to_dict(orient="records"):
    for atk, c in w["attacks"].items():
        cal_drop_attacks[atk] += c

role_summary["CALIBRATION_DROPPED_D14"] = {
    "num_windows": len(cal_dropped),
    "total_flows": int(cal_dropped["total_flows"].sum()),
    "benign_flows": int(cal_dropped["benign_flows"].sum()),
    "attack_flows": int(cal_dropped["attack_flows"].sum()),
    "attacks": dict(cal_drop_attacks)
}

print("\n--- COMPLETE ARITHMETIC LEDGER ---")
tot_flows_check = sum(role_summary[r]["total_flows"] for r in roles)
tot_benign_check = sum(role_summary[r]["benign_flows"] for r in roles)
tot_attack_check = sum(role_summary[r]["attack_flows"] for r in roles)

print(f"Total flows across all 7 roles: {tot_flows_check:,}")
print(f"Total benign across all 7 roles: {tot_benign_check:,}")
print(f"Total attack across all 7 roles: {tot_attack_check:,}")
print(f"Sum Benign + Attack = {tot_benign_check + tot_attack_check:,}")

for r in roles:
    s = role_summary[r]
    print(f"\nRole: {r}")
    print(f"  Windows: {s['num_windows']} (Clean: {s['clean_windows']}, Attack: {s['attack_windows']})")
    print(f"  Flows: {s['total_flows']:,} (Benign: {s['benign_flows']:,}, Attack: {s['attack_flows']:,})")
    if s['attacks']:
        print(f"  Attacks: {s['attacks']}")

print("\nCALIBRATION Detailed Split:")
print(f"  Clean Retained: {role_summary['CALIBRATION_RETAINED_CLEAN']['num_windows']} windows, {role_summary['CALIBRATION_RETAINED_CLEAN']['total_flows']:,} flows (all benign)")
print(f"  Dropped per D14: {role_summary['CALIBRATION_DROPPED_D14']['num_windows']} windows, {role_summary['CALIBRATION_DROPPED_D14']['total_flows']:,} flows ({role_summary['CALIBRATION_DROPPED_D14']['benign_flows']:,} benign, {role_summary['CALIBRATION_DROPPED_D14']['attack_flows']:,} attack: {role_summary['CALIBRATION_DROPPED_D14']['attacks']})")

