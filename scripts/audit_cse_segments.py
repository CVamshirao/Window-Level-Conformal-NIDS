import pyarrow.parquet as pq
import pandas as pd
import numpy as np

for p in [48, 49, 50]:
    fp = f"deliverables/bigflow_cohort_design/colab_empirical_audit/data/merged_part_{p}.parquet"
    table = pq.read_table(fp, columns=["FLOW_START_MILLISECONDS", "FLOW_END_MILLISECONDS", "IPV4_SRC_ADDR", "IPV4_DST_ADDR", "Label", "Attack"])
    df = table.to_pandas()
    df["row_idx"] = np.arange(len(df))
    df["year"] = pd.to_datetime(df["FLOW_START_MILLISECONDS"], unit="ms").dt.year
    
    is_bot = (df["IPV4_SRC_ADDR"].str.startswith("192.168.100.")) | (df["IPV4_DST_ADDR"].str.startswith("192.168.100."))
    is_ton = (df["year"] == 2019) | (df["IPV4_SRC_ADDR"].str.startswith("192.168.1."))
    is_nb15 = (df["year"] == 2015) | (df["IPV4_SRC_ADDR"].str.startswith("175.45.176.")) | (df["IPV4_SRC_ADDR"].str.startswith("59.166.")) | (df["IPV4_SRC_ADDR"].str.startswith("149.171.126."))
    is_cse = (df["year"] == 2018) & ~is_bot & ~is_ton & ~is_nb15
    
    # Internal AWS VPC subnet in CSE-CIC-IDS2018 is 172.31.*.*
    is_internal_cse = is_cse & (df["IPV4_SRC_ADDR"].str.startswith("172.31.") | df["IPV4_DST_ADDR"].str.startswith("172.31."))
    is_external_cse = is_cse & ~(df["IPV4_SRC_ADDR"].str.startswith("172.31.") | df["IPV4_DST_ADDR"].str.startswith("172.31."))
    
    print(f"\n=================== PARTITION {p} ===================")
    print(f"Total rows: {len(df):,}")
    print(f"is_bot: {is_bot.sum():,}")
    print(f"is_cse (all): {is_cse.sum():,}")
    print(f"  - is_internal_cse (172.31.*): {is_internal_cse.sum():,}")
    print(f"  - is_external_cse (other IPs): {is_external_cse.sum():,}")
    print(f"is_nb15: {is_nb15.sum():,}")
    print(f"is_ton: {is_ton.sum():,}")
    
    # Check row index range for is_bot
    if is_bot.sum() > 0:
        bot_rows = df[is_bot]["row_idx"]
        print(f"BoT-IoT row range: min={bot_rows.min()}, max={bot_rows.max()}, count={len(bot_rows)}")
        # Check if rows 0 to 327736 are ALL is_bot
        all_bot_prefix = is_bot.iloc[:327737].all()
        any_bot_suffix = is_bot.iloc[327737:].any()
        print(f"Are rows 0..327736 all BoT-IoT? {all_bot_prefix}")
        print(f"Are any rows after 327737 BoT-IoT? {any_bot_suffix}")

    # Check row index range for is_cse
    if is_cse.sum() > 0:
        cse_rows = df[is_cse]["row_idx"]
        print(f"CSE row range: min={cse_rows.min()}, max={cse_rows.max()}, count={len(cse_rows)}")
        
    if is_external_cse.sum() > 0:
        print(f"External CSE sample rows (first 5):")
        print(df[is_external_cse][["row_idx", "FLOW_START_MILLISECONDS", "IPV4_SRC_ADDR", "IPV4_DST_ADDR", "Label", "Attack"]].head(5))
        print("External CSE IP value counts (top 10 src):")
        print(df[is_external_cse]["IPV4_SRC_ADDR"].value_counts().head(10))
        print("External CSE IP value counts (top 10 dst):")
        print(df[is_external_cse]["IPV4_DST_ADDR"].value_counts().head(10))

