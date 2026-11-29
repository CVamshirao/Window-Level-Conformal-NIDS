import pyarrow.parquet as pq
import pandas as pd
import numpy as np

# Load Part 48, 49, 50 with strict ground truth (including row 242351)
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
# 1. Year must be 2018 (excludes UNSW-NB15 year 2015 and ToN-IoT year 2019)
# 2. Exclude BoT-IoT private lab testbed: 192.168.100.*
is_bot = (full["year"] == 2018) & ((full["IPV4_SRC_ADDR"].str.startswith("192.168.100.")) | (full["IPV4_DST_ADDR"].str.startswith("192.168.100.")))
is_cse_strict = (full["year"] == 2018) & ~is_bot

cse_strict = full[is_cse_strict].copy().reset_index(drop=True)
print(f"Strict CSE cohort count: {len(cse_strict):,}")
print("Per partition counts:")
print(cse_strict["source_part"].value_counts().sort_index())

# Check row 242351 in Part 49
p49_c = cse_strict[cse_strict["source_part"] == 49]
row_match = p49_c[p49_c["part_row_idx"] == 242351]
print("Is row 242351 in strict CSE cohort?", len(row_match) == 1)
print(row_match[["source_part", "part_row_idx", "FLOW_START_MILLISECONDS", "IPV4_SRC_ADDR", "IPV4_DST_ADDR", "Label", "Attack"]])


