import pyarrow.parquet as pq
import pandas as pd
import numpy as np
from collections import Counter

# Load Part 48, 49, 50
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

print(f"Total sessions: {cse['session_id'].nunique()}")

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
        has_242351 = bool(((w_grp["source_part"] == 49) & (w_grp["part_row_idx"] == 242351)).any())
        w_recs.append({
            "session_id": int(sess_id),
            "window_idx": int(widx),
            "start_time": str(w_start),
            "end_time": str(w_end),
            "total_flows": tot,
            "benign_flows": b_cnt,
            "attack_flows": a_cnt,
            "is_clean_benign": bool(a_cnt == 0),
            "attacks": atk_map,
            "has_row_242351": has_242351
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

print(f"Total 15m windows: {n_w}")
print("Role distribution:")
print(df_w["b2_role"].value_counts())

# Locate window containing row 242351
w_242351 = df_w[df_w["has_row_242351"]]
print("\nWindow containing row 242351:")
print(w_242351[["window_id", "session_id", "window_idx", "b2_role", "total_flows", "benign_flows", "attack_flows"]])

# Flow breakdown by role
print("\n=== FLOWS BY ROLE (Strict V2.2) ===")
flows_by_role = df_w.groupby("b2_role")[["total_flows", "benign_flows", "attack_flows"]].sum()
print(flows_by_role)
print("Sum of all roles flows:", df_w["total_flows"].sum())
print("Sum of all roles benign:", df_w["benign_flows"].sum())
print("Sum of all roles attacks:", df_w["attack_flows"].sum())

# Clean calibration pool B
cal_w = df_w[df_w["b2_role"] == "CALIBRATION"]
clean_cal = cal_w[cal_w["is_clean_benign"]]
print(f"\nCalibration total windows: {len(cal_w)}, Clean (B): {len(clean_cal)}, Contaminated dropped: {len(cal_w) - len(clean_cal)}")


