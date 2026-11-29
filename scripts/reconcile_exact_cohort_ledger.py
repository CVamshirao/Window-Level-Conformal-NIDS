import pyarrow.parquet as pq
import pandas as pd
import numpy as np

# Load Part 48, 49, 50 metadata and analyze rows
for p in [48, 49, 50]:
    fp = f"deliverables/bigflow_cohort_design/colab_empirical_audit/data/merged_part_{p}.parquet"
    meta = pq.read_metadata(fp)
    print(f"--- Partition {p} ---")
    print(f"Num rows: {meta.num_rows}")
    print(f"Num columns: {meta.num_columns}")

print("\nDetailed scan of constituents across Part 48, 49, 50...")
for p in [48, 49, 50]:
    fp = f"deliverables/bigflow_cohort_design/colab_empirical_audit/data/merged_part_{p}.parquet"
    table = pq.read_table(fp, columns=["FLOW_START_MILLISECONDS", "FLOW_END_MILLISECONDS", "IPV4_SRC_ADDR", "IPV4_DST_ADDR", "Label", "Attack"])
    df = table.to_pandas()
    df["row_idx"] = np.arange(len(df))
    df["year"] = pd.to_datetime(df["FLOW_START_MILLISECONDS"], unit="ms").dt.year
    
    # Check years present
    print(f"\nPartition {p} Year Distribution:")
    print(df["year"].value_counts().to_dict())
    
    # Let's inspect IP prefixes and year combinations
    is_bot = (df["IPV4_SRC_ADDR"].str.startswith("192.168.100.")) | (df["IPV4_DST_ADDR"].str.startswith("192.168.100."))
    is_ton = (df["year"] == 2019) | (df["IPV4_SRC_ADDR"].str.startswith("192.168.1."))
    is_nb15 = (df["year"] == 2015) | (df["IPV4_SRC_ADDR"].str.startswith("175.45.176.")) | (df["IPV4_SRC_ADDR"].str.startswith("59.166.")) | (df["IPV4_SRC_ADDR"].str.startswith("149.171.126."))
    
    print(f"Partition {p} matches:")
    print(f"  is_bot: {is_bot.sum():,}")
    print(f"  is_ton: {is_ton.sum():,}")
    print(f"  is_nb15: {is_nb15.sum():,}")
    print(f"  year==2018: {(df['year'] == 2018).sum():,}")
    
    # Look at boundary transitions
    # Let's check contiguous blocks of year
    df["year_change"] = (df["year"] != df["year"].shift()).cumsum()
    blocks = df.groupby(["year_change", "year"]).agg(
        start_row=("row_idx", "min"),
        end_row=("row_idx", "max"),
        count=("row_idx", "count")
    ).reset_index()
    print(f"Partition {p} contiguous year blocks:")
    print(blocks)


