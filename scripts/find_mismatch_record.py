import pyarrow.parquet as pq
import pandas as pd
import numpy as np

df49 = pq.read_table("deliverables/bigflow_cohort_design/colab_empirical_audit/data/merged_part_49.parquet", 
                     columns=["FLOW_START_MILLISECONDS", "FLOW_END_MILLISECONDS", "IPV4_SRC_ADDR", "IPV4_DST_ADDR", "Label", "Attack"]).to_pandas()
df49["row_idx"] = np.arange(len(df49))
df49["year"] = pd.to_datetime(df49["FLOW_START_MILLISECONDS"], unit="ms").dt.year

is_nb15_49 = (df49["year"] == 2015) | (df49["IPV4_SRC_ADDR"].str.startswith("175.45.176.")) | (df49["IPV4_SRC_ADDR"].str.startswith("59.166.")) | (df49["IPV4_SRC_ADDR"].str.startswith("149.171.126."))

mismatch = df49[(df49["year"] == 2018) & is_nb15_49]
print("Rows where year == 2018 but matched NB15 IP:")
print(mismatch)

mismatch2 = df49[(df49["year"] == 2015) & ~is_nb15_49]
print("\nRows where year == 2015 but did NOT match NB15 IP:")
print(mismatch2)


