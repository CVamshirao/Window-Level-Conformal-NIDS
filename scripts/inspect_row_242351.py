import pyarrow.parquet as pq
import pandas as pd

df49 = pq.read_table("deliverables/bigflow_cohort_design/colab_empirical_audit/data/merged_part_49.parquet").to_pandas()
row = df49.iloc[242351]
print(row)

