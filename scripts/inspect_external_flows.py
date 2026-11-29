import pyarrow.parquet as pq
import pandas as pd
import numpy as np

# Verify the exact breakdown of internal vs external
results = {}
for p in [48, 49, 50]:
    fp = f"deliverables/bigflow_cohort_design/colab_empirical_audit/data/merged_part_{p}.parquet"
    table = pq.read_table(fp, columns=["FLOW_START_MILLISECONDS", "FLOW_END_MILLISECONDS", "IPV4_SRC_ADDR", "IPV4_DST_ADDR", "L4_SRC_PORT", "L4_DST_PORT", "PROTOCOL", "Label", "Attack"])
    df = table.to_pandas()
    df["row_idx"] = np.arange(len(df))
    df["year"] = pd.to_datetime(df["FLOW_START_MILLISECONDS"], unit="ms").dt.year
    
    is_bot = (df["IPV4_SRC_ADDR"].str.startswith("192.168.100.")) | (df["IPV4_DST_ADDR"].str.startswith("192.168.100."))
    is_ton = (df["year"] == 2019) | (df["IPV4_SRC_ADDR"].str.startswith("192.168.1."))
    is_nb15 = (df["year"] == 2015) | (df["IPV4_SRC_ADDR"].str.startswith("175.45.176.")) | (df["IPV4_SRC_ADDR"].str.startswith("59.166.")) | (df["IPV4_SRC_ADDR"].str.startswith("149.171.126."))
    is_cse = (df["year"] == 2018) & ~is_bot & ~is_ton & ~is_nb15
    
    is_internal = is_cse & (df["IPV4_SRC_ADDR"].str.startswith("172.31.") | df["IPV4_DST_ADDR"].str.startswith("172.31."))
    is_external = is_cse & ~is_internal
    
    results[p] = {
        "total_rows": len(df),
        "total_cse": int(is_cse.sum()),
        "internal_cse": int(is_internal.sum()),
        "external_cse": int(is_external.sum()),
        "is_nb15": int(is_nb15.sum()),
        "is_bot": int(is_bot.sum()),
        "is_ton": int(is_ton.sum()),
        "external_df": df[is_external]
    }
    print(f"Part {p}: Total CSE={results[p]['total_cse']:,} (Internal={results[p]['internal_cse']:,}, External={results[p]['external_cse']:,})")

tot_cse = sum(r["total_cse"] for r in results.values())
tot_int = sum(r["internal_cse"] for r in results.values())
tot_ext = sum(r["external_cse"] for r in results.values())
ext_49_50 = results[49]["external_cse"] + results[50]["external_cse"]

print("\n--- Summary Totals ---")
print(f"Total CSE across 48, 49, 50: {tot_cse:,}")
print(f"Total Internal CSE (172.31.*): {tot_int:,}")
print(f"Total External CSE: {tot_ext:,}")
print(f"Part 48 Total + Part 49 Internal + Part 50 Internal: {results[48]['total_cse'] + results[49]['internal_cse'] + results[50]['internal_cse']:,}")
print(f"External in Part 49 + Part 50: {ext_49_50:,}")
print(f"Sum = {results[48]['total_cse'] + results[49]['internal_cse'] + results[50]['internal_cse'] + ext_49_50:,}")

# Let's inspect the 5,436 external flows in Part 49 and 50
df_ext_49_50 = pd.concat([results[49]["external_df"], results[50]["external_df"]], ignore_index=True)
print("\n--- External Flows in Part 49 & 50 ---")
print("Labels in external flows:")
print(df_ext_49_50["Label"].value_counts().to_dict())
print("Attacks in external flows:")
print(df_ext_49_50["Attack"].value_counts().to_dict())
print("Protocols in external flows:")
print(df_ext_49_50["PROTOCOL"].value_counts().to_dict())
print("Top IP pairs in external flows:")
print(df_ext_49_50.groupby(["IPV4_SRC_ADDR", "IPV4_DST_ADDR"]).size().sort_values(ascending=False).head(15))

