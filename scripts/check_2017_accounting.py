import glob
import os
import pandas as pd
import numpy as np

files = [
    'Monday-WorkingHours.pcap_ISCX.csv',
    'Tuesday-WorkingHours.pcap_ISCX.csv',
    'Wednesday-workingHours.pcap_ISCX.csv',
    'Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv',
    'Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv',
    'Friday-WorkingHours-Morning.pcap_ISCX.csv',
    'Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv',
    'Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv'
]

results = []
for fname in files:
    path = os.path.join('data/raw', fname)
    with open(path, 'rb') as fp:
        raw_rows = sum(1 for _ in fp) - 1
    
    df = pd.read_csv(path, encoding='cp1252', low_memory=False)
    df.columns = [c.strip() for c in df.columns]
    
    # check NaN/Inf
    byte_s = pd.to_numeric(df['Flow Bytes/s'], errors='coerce')
    pkt_s = pd.to_numeric(df['Flow Packets/s'], errors='coerce')
    
    nan_mask = df.isna().any(axis=1)
    inf_mask = np.isinf(byte_s) | np.isinf(pkt_s)
    invalid_mask = nan_mask | inf_mask
    
    invalid_count = invalid_mask.sum()
    valid_count = len(df) - invalid_count
    
    # check duplicates
    dup_count = df.duplicated().sum()
    
    results.append({
        'file_name': fname,
        'raw_rows': raw_rows,
        'invalid_rows (NaN/Inf)': invalid_count,
        'valid_cleaned_rows': valid_count,
        'duplicate_rows': dup_count
    })
    print(f"{fname:<55} Raw: {raw_rows:>8} | Invalid: {invalid_count:>5} | Valid: {valid_count:>8} | Dups: {dup_count:>6}")

res_df = pd.DataFrame(results)
print("\n=== TOTALS (ALL 8 FILES) ===")
print(f"Total Raw Rows: {res_df['raw_rows'].sum()}")
print(f"Total Invalid Rows (NaN/Inf): {res_df['invalid_rows (NaN/Inf)'].sum()}")
print(f"Total Valid Cleaned Rows: {res_df['valid_cleaned_rows'].sum()}")

# Totals excluding Thursday-Infiltration:
res_no_inf = res_df[~res_df['file_name'].str.contains('Infilteration')]
print("\n=== TOTALS EXCLUDING THURSDAY-INFILTRATION (7 FILES) ===")
print(f"Raw Rows (7 files): {res_no_inf['raw_rows'].sum()}")
print(f"Invalid Rows (7 files): {res_no_inf['invalid_rows (NaN/Inf)'].sum()}")
print(f"Valid Rows (7 files): {res_no_inf['valid_cleaned_rows'].sum()}")
