import os
import json
import pyarrow.parquet as pq
import pandas as pd
import numpy as np
from collections import Counter

out_dir = "deliverables/bigflow_cohort_design/revised_pure_cse_audit"
manifest_dir = os.path.join(out_dir, "audit_manifests")
os.makedirs(manifest_dir, exist_ok=True)

# 1. Load Part 48, 49, 50
dfs = []
for p in [48, 49, 50]:
    fp = f"deliverables/bigflow_cohort_design/colab_empirical_audit/data/merged_part_{p}.parquet"
    table = pq.read_table(fp, columns=["FLOW_START_MILLISECONDS", "FLOW_END_MILLISECONDS", "IPV4_SRC_ADDR", "IPV4_DST_ADDR", "L4_SRC_PORT", "L4_DST_PORT", "PROTOCOL", "Label", "Attack"])
    df = table.to_pandas()
    df["source_part"] = p
    df["part_row_idx"] = np.arange(len(df))
    dfs.append(df)

full = pd.concat(dfs, ignore_index=True)
full["year"] = pd.to_datetime(full["FLOW_START_MILLISECONDS"], unit="ms").dt.year

# Strict Ground Truth:
# Inclusion of row 242351: year == 2018 and IPV4_SRC_ADDR not in BoT-IoT private subnet 192.168.100.*
is_bot = (full["year"] == 2018) & ((full["IPV4_SRC_ADDR"].str.startswith("192.168.100.")) | (full["IPV4_DST_ADDR"].str.startswith("192.168.100.")))
is_cse = (full["year"] == 2018) & ~is_bot

cse = full[is_cse].copy().reset_index(drop=True)
cse["start_dt"] = pd.to_datetime(cse["FLOW_START_MILLISECONDS"], unit="ms")
cse["end_dt"] = pd.to_datetime(cse["FLOW_END_MILLISECONDS"], unit="ms")
cse = cse.sort_values(by="FLOW_START_MILLISECONDS").reset_index(drop=True)
cse["gap_sec"] = (cse["FLOW_START_MILLISECONDS"].diff() / 1000.0).fillna(0)

# Build sessions at 60-minute threshold
s_id = 1
s_labels = []
for i, gap in enumerate(cse["gap_sec"]):
    if gap > 3600.0 and i > 0:
        s_id += 1
    s_labels.append(s_id)
cse["session_id"] = s_labels

# Construct 15-minute windows
w_recs = []
for sess_id, s_df in cse.groupby("session_id"):
    s_start = s_df["start_dt"].min()
    s_df["min_offset"] = (s_df["start_dt"] - s_start).dt.total_seconds() / 60.0
    s_df["w_idx"] = (s_df["min_offset"] // 15).astype(int) + 1
    for widx, w_grp in s_df.groupby("w_idx"):
        w_start = s_start + pd.Timedelta(minutes=(widx-1)*15)
        w_end = w_start + pd.Timedelta(minutes=15)
        tot = len(w_grp)
        b_cnt = int((w_grp["Label"] == 0).sum())
        a_cnt = int((w_grp["Label"] == 1).sum())
        atk_map = w_grp[w_grp["Label"] == 1]["Attack"].value_counts().to_dict()
        w_recs.append({
            "session_id": int(sess_id),
            "window_idx": int(widx),
            "start_time": str(w_start),
            "end_time": str(w_end),
            "total_flows": tot,
            "benign_flows": b_cnt,
            "attack_flows": a_cnt,
            "is_clean_benign": bool(a_cnt == 0),
            "attacks": atk_map
        })

df_w = pd.DataFrame(w_recs)
n_w = len(df_w)
n_train = int(np.floor(0.50 * n_w))
n_val = int(np.floor(0.10 * n_w))
n_cal = int(np.floor(0.15 * n_w))

roles = []
for idx in range(n_w):
    if idx < n_train: roles.append("TRAIN")
    elif idx == n_train: roles.append("PURGE_1")
    elif idx < n_train + 1 + n_val: roles.append("VALIDATION")
    elif idx == n_train + 1 + n_val: roles.append("PURGE_2")
    elif idx < n_train + 1 + n_val + 1 + n_cal: roles.append("CALIBRATION")
    elif idx == n_train + 1 + n_val + 1 + n_cal: roles.append("PURGE_3")
    else: roles.append("TEST")

df_w["b2_role"] = roles
df_w["window_id"] = [f"session_{r['session_id']:02d}_W{r['window_idx']:03d}" for _, r in df_w.iterrows()]

# Class crosstab by role
role_names = ["TRAIN", "PURGE_1", "VALIDATION", "PURGE_2", "CALIBRATION", "PURGE_3", "TEST"]
class_names = sorted(cse["Attack"].unique())

crosstab = {c: {r: 0 for r in role_names + ["TOTAL"]} for c in class_names}
for _, w in df_w.iterrows():
    r = w["b2_role"]
    crosstab["Benign"][r] += w["benign_flows"]
    crosstab["Benign"]["TOTAL"] += w["benign_flows"]
    for atk, cnt in w["attacks"].items():
        crosstab[atk][r] += cnt
        crosstab[atk]["TOTAL"] += cnt

cal_w = df_w[df_w["b2_role"] == "CALIBRATION"]
clean_cal = cal_w[cal_w["is_clean_benign"]].copy()
dropped_cal = cal_w[~cal_w["is_clean_benign"]].copy()
B_clean = len(clean_cal)

ledger_v2_2 = {
    "manifest_version": "v2.2",
    "cohort_name": "NF-CSE-CIC-IDS2018-v3 Pure Sub-Cohort (Ground Truth Strict)",
    "dataset": "BigFlow-NIDS Version 2",
    "selected_partitions": {
        "partition_48": {"selected_rows": 672263, "internal_172_31": 668688, "external_infra": 3575, "row_range": "173,612 to 999,999"},
        "partition_49": {"selected_rows": 997262, "internal_172_31": 991849, "external_infra": 5413, "row_range": "0 to 999,999 (2,738 NB15 foreign rows excluded)"},
        "partition_50": {"selected_rows": 6804, "internal_172_31": 6781, "external_infra": 23, "row_range": "0 to 7,209 (406 NB15 foreign rows excluded)"}
    },
    "total_cohort_flows": len(cse),
    "total_cohort_benign": int((cse["Label"] == 0).sum()),
    "total_cohort_attacks": int((cse["Label"] == 1).sum()),
    "role_disposition": {
        "TRAIN": {
            "windows": int((df_w["b2_role"] == "TRAIN").sum()),
            "clean_windows": int(((df_w["b2_role"] == "TRAIN") & df_w["is_clean_benign"]).sum()),
            "attack_windows": int(((df_w["b2_role"] == "TRAIN") & ~df_w["is_clean_benign"]).sum()),
            "total_flows": int(df_w[df_w["b2_role"] == "TRAIN"]["total_flows"].sum()),
            "benign_flows": int(df_w[df_w["b2_role"] == "TRAIN"]["benign_flows"].sum()),
            "attack_flows": int(df_w[df_w["b2_role"] == "TRAIN"]["attack_flows"].sum())
        },
        "PURGE_1": {
            "windows": int((df_w["b2_role"] == "PURGE_1").sum()),
            "clean_windows": int(((df_w["b2_role"] == "PURGE_1") & df_w["is_clean_benign"]).sum()),
            "attack_windows": int(((df_w["b2_role"] == "PURGE_1") & ~df_w["is_clean_benign"]).sum()),
            "total_flows": int(df_w[df_w["b2_role"] == "PURGE_1"]["total_flows"].sum()),
            "benign_flows": int(df_w[df_w["b2_role"] == "PURGE_1"]["benign_flows"].sum()),
            "attack_flows": int(df_w[df_w["b2_role"] == "PURGE_1"]["attack_flows"].sum())
        },
        "VALIDATION": {
            "windows": int((df_w["b2_role"] == "VALIDATION").sum()),
            "clean_windows": int(((df_w["b2_role"] == "VALIDATION") & df_w["is_clean_benign"]).sum()),
            "attack_windows": int(((df_w["b2_role"] == "VALIDATION") & ~df_w["is_clean_benign"]).sum()),
            "total_flows": int(df_w[df_w["b2_role"] == "VALIDATION"]["total_flows"].sum()),
            "benign_flows": int(df_w[df_w["b2_role"] == "VALIDATION"]["benign_flows"].sum()),
            "attack_flows": int(df_w[df_w["b2_role"] == "VALIDATION"]["attack_flows"].sum())
        },
        "PURGE_2": {
            "windows": int((df_w["b2_role"] == "PURGE_2").sum()),
            "clean_windows": int(((df_w["b2_role"] == "PURGE_2") & df_w["is_clean_benign"]).sum()),
            "attack_windows": int(((df_w["b2_role"] == "PURGE_2") & ~df_w["is_clean_benign"]).sum()),
            "total_flows": int(df_w[df_w["b2_role"] == "PURGE_2"]["total_flows"].sum()),
            "benign_flows": int(df_w[df_w["b2_role"] == "PURGE_2"]["benign_flows"].sum()),
            "attack_flows": int(df_w[df_w["b2_role"] == "PURGE_2"]["attack_flows"].sum())
        },
        "CALIBRATION_GROSS": {
            "windows": int((df_w["b2_role"] == "CALIBRATION").sum()),
            "total_flows": int(df_w[df_w["b2_role"] == "CALIBRATION"]["total_flows"].sum()),
            "benign_flows": int(df_w[df_w["b2_role"] == "CALIBRATION"]["benign_flows"].sum()),
            "attack_flows": int(df_w[df_w["b2_role"] == "CALIBRATION"]["attack_flows"].sum()),
            "clean_retained_windows": len(clean_cal),
            "clean_retained_flows": int(clean_cal["total_flows"].sum()),
            "contaminated_dropped_windows": len(dropped_cal),
            "contaminated_dropped_flows": int(dropped_cal["total_flows"].sum()),
            "contaminated_dropped_benign": int(dropped_cal["benign_flows"].sum()),
            "contaminated_dropped_attack": int(dropped_cal["attack_flows"].sum())
        },
        "PURGE_3": {
            "windows": int((df_w["b2_role"] == "PURGE_3").sum()),
            "clean_windows": int(((df_w["b2_role"] == "PURGE_3") & df_w["is_clean_benign"]).sum()),
            "attack_windows": int(((df_w["b2_role"] == "PURGE_3") & ~df_w["is_clean_benign"]).sum()),
            "total_flows": int(df_w[df_w["b2_role"] == "PURGE_3"]["total_flows"].sum()),
            "benign_flows": int(df_w[df_w["b2_role"] == "PURGE_3"]["benign_flows"].sum()),
            "attack_flows": int(df_w[df_w["b2_role"] == "PURGE_3"]["attack_flows"].sum())
        },
        "TEST": {
            "windows": int((df_w["b2_role"] == "TEST").sum()),
            "clean_windows": int(((df_w["b2_role"] == "TEST") & df_w["is_clean_benign"]).sum()),
            "attack_windows": int(((df_w["b2_role"] == "TEST") & ~df_w["is_clean_benign"]).sum()),
            "total_flows": int(df_w[df_w["b2_role"] == "TEST"]["total_flows"].sum()),
            "benign_flows": int(df_w[df_w["b2_role"] == "TEST"]["benign_flows"].sum()),
            "attack_flows": int(df_w[df_w["b2_role"] == "TEST"]["attack_flows"].sum())
        },
        "EXCLUDED_FLOWS": 0
    },
    "reconciliation_check": {
        "sum_role_flows": int(df_w["total_flows"].sum()),
        "sum_role_benign": int(df_w["benign_flows"].sum()),
        "sum_role_attack": int(df_w["attack_flows"].sum()),
        "matches_cohort_exactly": bool(int(df_w["total_flows"].sum()) == len(cse))
    },
    "class_distribution_by_role": crosstab,
    "statistical_qualification": {
        "traffic_volume_drift": "Observed significant covariate distribution shift between calibration and test epochs.",
        "score_exchangeability": "Score exchangeability has not been tested or disproved since no models have been trained. However, exchangeability is not established and finite-sample conformal validity cannot currently be certified."
    }
}

with open(os.path.join(manifest_dir, "pure_cse_role_ledger_v2_2.json"), "w") as f:
    json.dump(ledger_v2_2, f, indent=2)

with open(os.path.join(manifest_dir, "pure_cse_windows_manifest_v2_2.json"), "w") as f:
    json.dump(df_w.to_dict(orient="records"), f, indent=2)

# Clean cal inventory
clean_cal_inventory = []
for _, r in clean_cal.iterrows():
    clean_cal_inventory.append({
        "window_id": r["window_id"],
        "session_id": int(r["session_id"]),
        "window_idx": int(r["window_idx"]),
        "start_time": r["start_time"],
        "end_time": r["end_time"],
        "total_flows": int(r["total_flows"]),
        "benign_flows": int(r["benign_flows"]),
        "attack_flows": 0
    })

with open(os.path.join(manifest_dir, "pure_cse_clean_calibration_windows_v2_2.json"), "w") as f:
    json.dump(clean_cal_inventory, f, indent=2)

summary_v2_2 = {
    "manifest_version": "v2.2",
    "cohort_name": "NF-CSE-CIC-IDS2018-v3 Pure Sub-Cohort",
    "dataset": "BigFlow-NIDS Version 2",
    "source_dataset": "NF-CSE-CIC-IDS2018-v3",
    "source_purity": "100.0% pure NF-CSE-CIC-IDS2018-v3 (Zero foreign records)",
    "exact_selected_rows": {
        "part_48": 672263,
        "part_49": 997262,
        "part_50": 6804,
        "total_cohort_flows": 1676329
    },
    "row_242351_status": "Included. Verified authentic AWS CSE flow (Feb 22 2018, 172.31.67.50:23, benign). Assigned to window session_06_W012 in TRAIN.",
    "b2_windows": {
        "train": 243,
        "purge_1": 1,
        "validation": 48,
        "purge_2": 1,
        "calibration": 72,
        "purge_3": 1,
        "test": 120,
        "total": 486
    },
    "b2_flows": {
        "train": 955686,
        "purge_1": 4718,
        "validation": 185717,
        "purge_2": 4271,
        "calibration_gross": 115505,
        "purge_3": 4044,
        "test": 406388,
        "excluded": 0,
        "total": 1676329
    },
    "calibration_split": {
        "clean_retained_pool_B": 53,
        "clean_retained_flows": 25054,
        "contaminated_dropped_windows": 19,
        "contaminated_dropped_flows": 90451
    },
    "methodology_scope": {
        "primary_dissertation_experiment": "CIC-IDS2017 under methodology v3.2.3 (FROZEN AND UNMODIFIED)",
        "supplementary_study": "BigFlow-NIDS / CSE-CIC-IDS2018 empirical supplementary drift study",
        "conformal_status": "Exchangeability is not established; finite-sample conformal validity cannot currently be certified."
    }
}

with open(os.path.join(manifest_dir, "pure_cse_summary_v2_2.json"), "w") as f:
    json.dump(summary_v2_2, f, indent=2)

print("Generated all V2.2 manifests successfully!")

