import os, pandas as pd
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

file_diffs = []

for fn in files:
    path = os.path.join('data/raw', fn)
    # Read without types first
    df = pd.read_csv(path, encoding='cp1252', low_memory=False)
    df.columns = [c.strip() for c in df.columns]
    
    # 1. Total raw rows
    raw_len = len(df)
    
    # 2. Non-null label rows
    df_valid = df[df['Label'].notna() & (df['Label'].astype(str).str.strip() != '')].copy()
    valid_len = len(df_valid)
    
    # 3. Check any NaN in ANY column
    any_nan_mask = df_valid.isna().any(axis=1)
    nan_rows_count = any_nan_mask.sum()
    
    # 4. Check any Inf in numeric columns
    num_cols = df_valid.select_dtypes(include=[np.number]).columns
    inf_mask = np.isinf(df_valid[num_cols]).any(axis=1)
    inf_rows_count = inf_mask.sum()
    
    # 5. Check Flow Duration < 0
    neg_dur_mask = pd.to_numeric(df_valid['Flow Duration'], errors='coerce') < 0
    neg_dur_count = neg_dur_mask.sum()
    
    # 6. Check negative in any numeric column
    neg_any_mask = (df_valid[num_cols] < 0).any(axis=1)
    neg_any_count = neg_any_mask.sum()
    
    # 7. Check duplicates on all columns
    exact_dups = df_valid.duplicated().sum()
    
    # 8. Check duplicates on feature columns (drop ID and Timestamp)
    feat_cols = [c for c in df_valid.columns if c not in ['Flow ID', 'Source IP', 'Destination IP', 'Timestamp']]
    feat_dups = df_valid.duplicated(subset=feat_cols).sum()
    
    file_diffs.append({
        'filename': fn,
        'raw_len': raw_len,
        'valid_len': valid_len,
        'nan_rows': int(nan_rows_count),
        'inf_rows': int(inf_rows_count),
        'neg_dur': int(neg_dur_count),
        'neg_any': int(neg_any_count),
        'exact_dups': int(exact_dups),
        'feat_dups': int(feat_dups)
    })
    
    print(f"=== {fn} ===")
    print(f"  Raw: {raw_len:,} | Valid non-null: {valid_len:,}")
    print(f"  Any NaN rows: {nan_rows_count:,} | Any Inf rows: {inf_rows_count:,}")
    print(f"  Neg Duration: {neg_dur_count:,} | Neg in ANY num: {neg_any_count:,}")
    print(f"  Exact Dups: {exact_dups:,} | Feature Dups (no ID/TS): {feat_dups:,}")

df_diffs = pd.DataFrame(file_diffs)
print("\n" + "="*80)
print("TOTALS ACROSS 8 FILES:")
print(df_diffs.sum(numeric_only=True))

