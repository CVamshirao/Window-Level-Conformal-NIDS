import glob, os, pandas as pd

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

print(f"{'File':<55} | {'Raw lines':<10} | {'Null lines':<10} | {'Exact dups':<10} | {'Pandas rows':<11} | {'Inf/NaN':<8}")
print('-'*115)

total_raw = 0
total_null = 0
total_exact_dups = 0
total_pandas = 0
total_inf_nan = 0

results = []

for fn in files:
    path = os.path.join('data/raw', fn)
    with open(path, 'r', encoding='latin1') as f:
        lines = f.readlines()
    raw_lines = len(lines) - 1
    
    null_lines = 0
    for l in lines[1:]:
        s = l.strip()
        if not s or s.replace(',', '').strip() == '':
            null_lines += 1
            
    df = pd.read_csv(path, encoding='cp1252', low_memory=False)
    df.columns = [c.strip() for c in df.columns]
    
    # Check if last rows are all NaN or null
    # In Thursday morning, pandas reads them or drops them?
    # Let's check non-empty label or Flow ID
    non_null_mask = df['Label'].notna() & (df['Label'].astype(str).str.strip() != '')
    valid_non_null = non_null_mask.sum()
    null_in_df = len(df) - valid_non_null
    
    # Exact duplicate rows among non-null
    df_clean = df[non_null_mask]
    exact_dups = df_clean.duplicated().sum()
    
    inf_nan_count = 0
    for col in ['Flow Bytes/s', 'Flow Packets/s']:
        if col in df_clean.columns:
            s_num = pd.to_numeric(df_clean[col], errors='coerce')
            inf_nan_count += (s_num.isna() | s_num.isin([float('inf'), float('-inf')])).sum()

    print(f"{fn:<55} | {raw_lines:<10} | {null_lines:<10} | {exact_dups:<10} | {len(df_clean):<11} | {inf_nan_count:<8}")
    total_raw += raw_lines
    total_null += null_lines
    total_exact_dups += exact_dups
    total_pandas += len(df_clean)
    total_inf_nan += inf_nan_count
    
    results.append({
        'filename': fn,
        'raw_lines': raw_lines,
        'null_lines': null_lines,
        'null_in_df': null_in_df,
        'valid_non_null': len(df_clean),
        'exact_dups': exact_dups,
        'inf_nan': inf_nan_count
    })

print('-'*115)
print(f"{'TOTAL':<55} | {total_raw:<10} | {total_null:<10} | {total_exact_dups:<10} | {total_pandas:<11} | {total_inf_nan:<8}")
