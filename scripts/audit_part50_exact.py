import pyarrow.parquet as pq
import pandas as pd
import numpy as np

# Load Part 50
fp50 = "deliverables/bigflow_cohort_design/colab_empirical_audit/data/merged_part_50.parquet"
table50 = pq.read_table(fp50, columns=["FLOW_START_MILLISECONDS", "FLOW_END_MILLISECONDS", "IPV4_SRC_ADDR", "IPV4_DST_ADDR", "Label", "Attack"])
df50 = table50.to_pandas()
df50["row_idx"] = np.arange(len(df50))
df50["year"] = pd.to_datetime(df50["FLOW_START_MILLISECONDS"], unit="ms").dt.year

is_bot50 = (df50["IPV4_SRC_ADDR"].str.startswith("192.168.100.")) | (df50["IPV4_DST_ADDR"].str.startswith("192.168.100."))
is_ton50 = (df50["year"] == 2019) | (df50["IPV4_SRC_ADDR"].str.startswith("192.168.1."))
is_nb15_50 = (df50["year"] == 2015) | (df50["IPV4_SRC_ADDR"].str.startswith("175.45.176.")) | (df50["IPV4_SRC_ADDR"].str.startswith("59.166.")) | (df50["IPV4_SRC_ADDR"].str.startswith("149.171.126."))
is_cse50 = (df50["year"] == 2018) & ~is_bot50 & ~is_ton50 & ~is_nb15_50

print("=== PARTITION 50 ANALYSIS ===")
print(f"Total rows in Part 50: {len(df50)}")
print(f"Total CSE rows: {is_cse50.sum()}")
print(f"Total NB15 rows: {is_nb15_50.sum()}")
print(f"Total ToN rows: {is_ton50.sum()}")
print(f"Total BoT rows: {is_bot50.sum()}")

cse_rows_50 = df50[is_cse50]["row_idx"]
print(f"CSE min row: {cse_rows_50.min()}, max row: {cse_rows_50.max()}, count: {len(cse_rows_50)}")

# Check interval 0 to 7209
sub50 = df50.iloc[0:7210] # rows 0 to 7209 inclusive (count = 7210)
print(f"Total rows in interval [0, 7209]: {len(sub50)}")
print(f"CSE rows in [0, 7209]: {is_cse50.iloc[0:7210].sum()}")
print(f"Foreign (non-CSE) rows in [0, 7209]: {(~is_cse50.iloc[0:7210]).sum()}")
print("Constituents in interval [0, 7209]:")
print("  NB15:", is_nb15_50.iloc[0:7210].sum())
print("  ToN:", is_ton50.iloc[0:7210].sum())
print("  BoT:", is_bot50.iloc[0:7210].sum())

# Are there any CSE rows after 7209?
print(f"CSE rows after row 7209: {is_cse50.iloc[7210:].sum()}")

# Let's inspect the exact foreign row indices in [0, 7209]
foreign_50 = sub50[~is_cse50.iloc[0:7210]]["row_idx"].tolist()
print(f"Foreign row indices count in Part 50: {len(foreign_50)}")
print(f"Foreign row indices in Part 50 (first 20): {foreign_50[:20]}")
print(f"Foreign row indices in Part 50 (last 20): {foreign_50[-20:]}")

# Check 7210 - 6804
print(f"7210 - 6804 = {7210 - 6804}")


