import pyarrow.parquet as pq
import pandas as pd
import numpy as np

# Load Part 49
fp49 = "deliverables/bigflow_cohort_design/colab_empirical_audit/data/merged_part_49.parquet"
table49 = pq.read_table(fp49, columns=["FLOW_START_MILLISECONDS", "FLOW_END_MILLISECONDS", "IPV4_SRC_ADDR", "IPV4_DST_ADDR", "Label", "Attack"])
df49 = table49.to_pandas()
df49["row_idx"] = np.arange(len(df49))
df49["year"] = pd.to_datetime(df49["FLOW_START_MILLISECONDS"], unit="ms").dt.year

is_bot49 = (df49["IPV4_SRC_ADDR"].str.startswith("192.168.100.")) | (df49["IPV4_DST_ADDR"].str.startswith("192.168.100."))
is_ton49 = (df49["year"] == 2019) | (df49["IPV4_SRC_ADDR"].str.startswith("192.168.1."))
is_nb15_49 = (df49["year"] == 2015) | (df49["IPV4_SRC_ADDR"].str.startswith("175.45.176.")) | (df49["IPV4_SRC_ADDR"].str.startswith("59.166.")) | (df49["IPV4_SRC_ADDR"].str.startswith("149.171.126."))
is_cse49 = (df49["year"] == 2018) & ~is_bot49 & ~is_ton49 & ~is_nb15_49

print("=== PARTITION 49 ANALYSIS ===")
print(f"Total rows in Part 49: {len(df49)}")
print(f"Total CSE rows: {is_cse49.sum()}")
print(f"Total NB15 rows: {is_nb15_49.sum()}")
print(f"Total ToN rows: {is_ton49.sum()}")
print(f"Total BoT rows: {is_bot49.sum()}")

foreign_49_rows = df49[is_nb15_49]["row_idx"].tolist()
print(f"Foreign (NB15) row count in Part 49: {len(foreign_49_rows)}")
print(f"Foreign min row: {min(foreign_49_rows)}, max row: {max(foreign_49_rows)}")

# Check interval 0 to 954,340
pure_prefix_len = min(foreign_49_rows)
print(f"Length of pure contiguous CSE prefix before first foreign row: {pure_prefix_len}")
print(f"Are rows 0 to {pure_prefix_len - 1} 100% pure CSE? {is_cse49.iloc[0:pure_prefix_len].all()}")

# Analyze foreign row runs/intervals
# How many contiguous blocks of foreign rows exist?
df49["is_foreign"] = is_nb15_49
df49["block"] = (df49["is_foreign"] != df49["is_foreign"].shift()).cumsum()

blocks = df49.groupby(["block", "is_foreign"]).agg(
    start_row=("row_idx", "min"),
    end_row=("row_idx", "max"),
    count=("row_idx", "count")
).reset_index()

foreign_blocks = blocks[blocks["is_foreign"] == True]
cse_blocks = blocks[blocks["is_foreign"] == False]

print(f"\nNumber of foreign blocks (runs) in Part 49: {len(foreign_blocks)}")
print(f"Number of CSE blocks (runs) in Part 49: {len(cse_blocks)}")
print(f"Sum of foreign block counts: {foreign_blocks['count'].sum()}")
print(f"Sum of CSE block counts: {cse_blocks['count'].sum()}")

print("\nFirst 10 foreign blocks:")
print(foreign_blocks.head(10)[["start_row", "end_row", "count"]].to_string(index=False))

print("\nLast 10 foreign blocks:")
print(foreign_blocks.tail(10)[["start_row", "end_row", "count"]].to_string(index=False))

# Distribution of foreign run lengths
print("\nForeign run lengths value counts:")
print(foreign_blocks["count"].value_counts())

