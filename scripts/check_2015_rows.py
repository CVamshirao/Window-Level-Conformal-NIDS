import pyarrow.parquet as pq
import pandas as pd

df49 = pq.read_table("deliverables/bigflow_cohort_design/colab_empirical_audit/data/merged_part_49.parquet", 
                     columns=["FLOW_START_MILLISECONDS", "FLOW_END_MILLISECONDS", "IPV4_SRC_ADDR", "IPV4_DST_ADDR", "Label", "Attack"]).to_pandas()
df49["year"] = pd.to_datetime(df49["FLOW_START_MILLISECONDS"], unit="ms").dt.year

# Check all rows with year == 2015
df_2015 = df49[df49["year"] == 2015]
print("Rows with year == 2015 in Part 49:", len(df_2015))
print("Min row_idx:", df_2015.index.min(), "Max row_idx:", df_2015.index.max())
print("Top source IPs in 2015 rows:")
print(df_2015["IPV4_SRC_ADDR"].value_counts().head(5))
print("Top dest IPs in 2015 rows:")
print(df_2015["IPV4_DST_ADDR"].value_counts().head(5))

# Check row 242351
print("\nIs row 242351 in year 2015?", 242351 in df_2015.index)

