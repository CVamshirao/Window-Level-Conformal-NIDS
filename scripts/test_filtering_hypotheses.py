import os, glob, pandas as pd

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

print("Analyzing filtering hypotheses per file...")

total_neg_dur = 0
total_zero_dur = 0
total_inf_nan_rows = 0
total_port_zero = 0

for fn in files:
    path = os.path.join('data/raw', fn)
    with open(path, 'r', encoding='latin1') as f:
        header_line = f.readline()
    cols = [c.strip() for c in header_line.split(',')]
    
    col_indices = []
    target_names = ['Flow Duration', 'Destination Port', 'Flow Bytes/s', 'Flow Packets/s', 'Label', 'Source IP', 'Destination IP', 'Timestamp']
    for i, c in enumerate(cols):
        if c in target_names:
            col_indices.append(i)
            
    df = pd.read_csv(path, usecols=col_indices, encoding='cp1252', low_memory=False)
    df.columns = [c.strip() for c in df.columns]
    
    # Drop trailing empty/null
    df = df[df['Label'].notna() & (df['Label'].astype(str).str.strip() != '')]
    
    neg_dur = (pd.to_numeric(df['Flow Duration'], errors='coerce') < 0).sum()
    zero_dur = (pd.to_numeric(df['Flow Duration'], errors='coerce') == 0).sum()
    port_zero = (pd.to_numeric(df['Destination Port'], errors='coerce') == 0).sum()
    
    s_bytes = pd.to_numeric(df['Flow Bytes/s'], errors='coerce')
    s_pkts = pd.to_numeric(df['Flow Packets/s'], errors='coerce')
    inf_nan = (s_bytes.isna() | s_bytes.isin([float('inf'), float('-inf')]) | 
               s_pkts.isna() | s_pkts.isin([float('inf'), float('-inf')])).sum()
               
    print(f"{fn:<45}: rows={len(df):<8} | neg_dur={neg_dur:<6} | zero_dur={zero_dur:<6} | port0={port_zero:<6} | inf_nan={inf_nan:<6}")
    total_neg_dur += neg_dur
    total_zero_dur += zero_dur
    total_port_zero += port_zero
    total_inf_nan_rows += inf_nan

print('-'*90)
print(f"TOTALS: neg_dur={total_neg_dur}, zero_dur={total_zero_dur}, port0={total_port_zero}, inf_nan={total_inf_nan_rows}")
