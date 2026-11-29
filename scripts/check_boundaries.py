import pyarrow.parquet as pq
import pandas as pd
import numpy as np

# Check how records are distributed in Part 48, 49, 50
for p in [48, 49, 50]:
    fp = f"deliverables/bigflow_cohort_design/colab_empirical_audit/data/merged_part_{p}.parquet"
    table = pq.read_table(fp, columns=["FLOW_START_MILLISECONDS", "IPV4_SRC_ADDR", "IPV4_DST_ADDR", "Label", "Attack"])
    df = table.to_pandas()
    df["row_idx"] = np.arange(len(df))
    df["dt"] = pd.to_datetime(df["FLOW_START_MILLISECONDS"], unit="ms")
    df["year"] = df["dt"].dt.year
    
    is_bot = (df["IPV4_SRC_ADDR"].str.startswith("192.168.100.")) | (df["IPV4_DST_ADDR"].str.startswith("192.168.100."))
    is_ton = (df["year"] == 2019) | (df["IPV4_SRC_ADDR"].str.startswith("192.168.1."))
    is_nb15 = (df["year"] == 2015) | (df["IPV4_SRC_ADDR"].str.startswith("175.45.176.")) | (df["IPV4_SRC_ADDR"].str.startswith("59.166.")) | (df["IPV4_SRC_ADDR"].str.startswith("149.171.126."))
    is_cse = (df["year"] == 2018) & ~is_bot & ~is_ton & ~is_nb15
    is_external = is_cse & ~(df["IPV4_SRC_ADDR"].str.startswith("172.31.") | df["IPV4_DST_ADDR"].str.startswith("172.31."))
    
    print(f"\n--- PARTITION {p} ROW STRUCTURE ---")
    if is_external.sum() > 0:
        ext_rows = df[is_external]["row_idx"]
        print(f"External flows row indices: min={ext_rows.min()}, max={ext_rows.max()}, count={len(ext_rows)}")
        # Check timestamps of external vs internal CSE
        cse_int = df[is_cse & ~is_external]
        cse_ext = df[is_external]
        print(f"Internal CSE time range: {cse_int['dt'].min()} to {cse_int['dt'].max()}")
        print(f"External CSE time range: {cse_ext['dt'].min()} to {cse_ext['dt'].max()}")

# Now let's check Part 48 boundary between BoT-IoT and CSE
print("\n--- PARTITION 48 BOUNDARY CHECK ---")
fp48 = "deliverables/bigflow_cohort_design/colab_empirical_audit/data/merged_part_48.parquet"
df48 = pq.read_table(fp48, columns=["FLOW_START_MILLISECONDS", "IPV4_SRC_ADDR", "IPV4_DST_ADDR", "Label", "Attack"]).to_pandas()
df48["row_idx"] = np.arange(len(df48))
df48["dt"] = pd.to_datetime(df48["FLOW_START_MILLISECONDS"], unit="ms")
is_bot = (df48["IPV4_SRC_ADDR"].str.startswith("192.168.100.")) | (df48["IPV4_DST_ADDR"].str.startswith("192.168.100."))
is_cse = (df48["dt"].dt.year == 2018) & ~is_bot

# Find where BoT and CSE overlap or switch
last_bot_row = df48[is_bot]["row_idx"].max()
first_cse_row = df48[is_cse]["row_idx"].min()
print(f"First CSE row in Part 48: {first_cse_row}")
print(f"Last BoT row in Part 48: {last_bot_row}")
print(f"Overlap window rows {first_cse_row} to {last_bot_row}: count={last_bot_row - first_cse_row + 1}")
print("Composition in overlap region:")
overlap = df48.iloc[first_cse_row:last_bot_row+1]
is_bot_sub = (overlap["IPV4_SRC_ADDR"].str.startswith("192.168.100.")) | (overlap["IPV4_DST_ADDR"].str.startswith("192.168.100."))
print(f"  BoT flows in overlap: {is_bot_sub.sum():,}")
print(f"  CSE flows in overlap: {(~is_bot_sub).sum():,}")

