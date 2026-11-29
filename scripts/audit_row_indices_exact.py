import pyarrow.parquet as pq
import pandas as pd
import numpy as np

# Load Part 48, 49, 50 with row indices
part_data = {}
for p in [48, 49, 50]:
    fp = f"deliverables/bigflow_cohort_design/colab_empirical_audit/data/merged_part_{p}.parquet"
    table = pq.read_table(fp, columns=["FLOW_START_MILLISECONDS", "FLOW_END_MILLISECONDS", "IPV4_SRC_ADDR", "IPV4_DST_ADDR", "Label", "Attack"])
    df = table.to_pandas()
    df["part"] = p
    df["local_row_idx"] = np.arange(len(df))
    df["year"] = pd.to_datetime(df["FLOW_START_MILLISECONDS"], unit="ms").dt.year
    
    is_bot = (df["IPV4_SRC_ADDR"].str.startswith("192.168.100.")) | (df["IPV4_DST_ADDR"].str.startswith("192.168.100."))
    is_ton = (df["year"] == 2019) | (df["IPV4_SRC_ADDR"].str.startswith("192.168.1."))
    is_nb15 = (df["year"] == 2015) | (df["IPV4_SRC_ADDR"].str.startswith("175.45.176.")) | (df["IPV4_SRC_ADDR"].str.startswith("59.166.")) | (df["IPV4_SRC_ADDR"].str.startswith("149.171.126."))
    is_cse = (df["year"] == 2018) & ~is_bot & ~is_ton & ~is_nb15
    is_internal_cse = is_cse & (df["IPV4_SRC_ADDR"].str.startswith("172.31.") | df["IPV4_DST_ADDR"].str.startswith("172.31."))
    is_external_cse = is_cse & ~is_internal_cse
    
    df["is_cse"] = is_cse
    df["is_internal_cse"] = is_internal_cse
    df["is_external_cse"] = is_external_cse
    df["is_bot"] = is_bot
    df["is_nb15"] = is_nb15
    df["is_ton"] = is_ton
    
    part_data[p] = df
    print(f"\n--- PARTITION {p} ROW AUDIT ---")
    print(f"Total rows: {len(df):,}")
    print(f"CSE rows: {is_cse.sum():,} (Internal: {is_internal_cse.sum():,}, External: {is_external_cse.sum():,})")
    print(f"BoT-IoT rows: {is_bot.sum():,}")
    print(f"UNSW-NB15 rows: {is_nb15.sum():,}")
    print(f"ToN-IoT rows: {is_ton.sum():,}")
    
    # Check row index boundaries for each dataset
    for name, mask in [("CSE-CIC-IDS2018", is_cse), ("BoT-IoT", is_bot), ("UNSW-NB15", is_nb15), ("ToN-IoT", is_ton)]:
        if mask.sum() > 0:
            sub = df[mask]
            print(f"  {name:16}: count={len(sub):7,}, min_row={sub['local_row_idx'].min():7,}, max_row={sub['local_row_idx'].max():7,}")

# Audit the external flows
print("\n=== EXTERNAL CSE FLOWS AUDIT ===")
all_ext = pd.concat([part_data[48][part_data[48]["is_external_cse"]],
                     part_data[49][part_data[49]["is_external_cse"]],
                     part_data[50][part_data[50]["is_external_cse"]]], ignore_index=True)

print(f"Total external CSE flows across 48, 49, 50: {len(all_ext):,}")
print("Breakdown by partition:")
print(all_ext["part"].value_counts().sort_index())
print("\nUnique Source IPs in external flows:")
print(all_ext["IPV4_SRC_ADDR"].value_counts())
print("\nUnique Dest IPs in external flows:")
print(all_ext["IPV4_DST_ADDR"].value_counts())
print("\nAre all external flows labeled Benign (Label == 0)?", (all_ext["Label"] == 0).all())
print("\nTimestamp range of external flows:")
all_ext["dt"] = pd.to_datetime(all_ext["FLOW_START_MILLISECONDS"], unit="ms")
print(f"Min: {all_ext['dt'].min()}, Max: {all_ext['dt'].max()}")

