import pyarrow.parquet as pq
import pandas as pd

df = pq.read_table("deliverables/bigflow_cohort_design/colab_empirical_audit/data/merged_part_49.parquet", columns=["FLOW_START_MILLISECONDS"]).to_pandas()
y = pd.to_datetime(df["FLOW_START_MILLISECONDS"], unit="ms").dt.year
print(y.value_counts().to_dict())

