import pyarrow.parquet as pq
import pandas as pd
import numpy as np

# Let's inspect Part 48, 49, 50 with exact integer counts under both definitions:
# Def A: with row 242,351 excluded (the old heuristic)
# Def B: with row 242,351 included (the exact year 2018 definition)

for p in [48, 49, 50]:
    fp = f"deliverables/bigflow_cohort_design/colab_empirical_audit/data/merged_part_{p}.parquet"
    df = pq.read_table(fp, columns=["FLOW_START_MILLISECONDS", "IPV4_SRC_ADDR", "IPV4_DST_ADDR", "Label", "Attack"]).to_pandas()
    df["year"] = pd.to_datetime(df["FLOW_START_MILLISECONDS"], unit="ms").dt.year
    
    # Old heuristic
    is_bot_old = (df["IPV4_SRC_ADDR"].str.startswith("192.168.100.")) | (df["IPV4_DST_ADDR"].str.startswith("192.168.100."))
    is_ton_old = (df["year"] == 2019) | (df["IPV4_SRC_ADDR"].str.startswith("192.168.1."))
    is_nb15_old = (df["year"] == 2015) | (df["IPV4_SRC_ADDR"].str.startswith("175.45.176.")) | (df["IPV4_SRC_ADDR"].str.startswith("59.166.")) | (df["IPV4_SRC_ADDR"].str.startswith("149.171.126."))
    is_cse_old = (df["year"] == 2018) & ~is_bot_old & ~is_ton_old & ~is_nb15_old
    
    # Strict ground-truth definition (each dataset by its canonical year and capture environment)
    # UNSW-NB15 was captured Jan/Feb 2015.
    # ToN-IoT was captured in 2019.
    # BoT-IoT was captured in 2018 in Canberra private lab 192.168.100.0/24.
    # CSE-CIC-IDS2018 was captured in 2018 on AWS VPC.
    is_bot_strict = (df["year"] == 2018) & ((df["IPV4_SRC_ADDR"].str.startswith("192.168.100.")) | (df["IPV4_DST_ADDR"].str.startswith("192.168.100.")))
    is_ton_strict = (df["year"] == 2019) | ((df["IPV4_SRC_ADDR"].str.startswith("192.168.1.")) & (df["year"] != 2018))
    is_nb15_strict = (df["year"] == 2015)
    is_cse_strict = (df["year"] == 2018) & ~is_bot_strict
    
    # Subnet counts
    has_172 = (df["IPV4_SRC_ADDR"].str.startswith("172.31.")) | (df["IPV4_DST_ADDR"].str.startswith("172.31."))
    
    print(f"\n--- PARTITION {p} ---")
    print(f"Old Heuristic CSE: Total={is_cse_old.sum()}, Internal={ (is_cse_old & has_172).sum() }, External={ (is_cse_old & ~has_172).sum() }")
    print(f"Strict Ground Truth CSE: Total={is_cse_strict.sum()}, Internal={ (is_cse_strict & has_172).sum() }, External={ (is_cse_strict & ~has_172).sum() }")

