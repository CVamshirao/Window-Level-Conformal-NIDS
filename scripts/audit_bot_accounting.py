import pandas as pd
import glob
import os

print("=== Botnet Label Census in data/processed ===")
total_bot_processed = 0
for f in sorted(glob.glob('data/processed/*.parquet')):
    df = pd.read_parquet(f)
    col = 'norm_label' if 'norm_label' in df.columns else 'Label'
    if col in df.columns:
        bot_cnt = (df[col] == 'BOT').sum()
        total_bot_processed += bot_cnt
        print(f"{os.path.basename(f):<30} Total Rows: {len(df):>8} | BOT flows: {bot_cnt:>5}")

print(f"Total BOT flows across all data/processed parquets: {total_bot_processed}")

# Check raw file Friday-WorkingHours-Morning
df_raw = pd.read_csv('data/raw/Friday-WorkingHours-Morning.pcap_ISCX.csv', low_memory=False)
df_raw.columns = [c.strip() for c in df_raw.columns]
raw_bot = (df_raw['Label'].str.strip() == 'Bot').sum()
print(f"\nRaw Friday-WorkingHours-Morning.pcap_ISCX.csv total rows: {len(df_raw)}")
print(f"Raw Friday-WorkingHours-Morning.pcap_ISCX.csv BOT count: {raw_bot}")

# Check window-level audit or split files
if os.path.exists('data/processed/partition_metadata.json'):
    import json
    with open('data/processed/partition_metadata.json') as fp:
        print("\npartition_metadata.json:", json.dumps(json.load(fp), indent=2))

