import os
import numpy as np
import pandas as pd

raw_dir = 'data/raw'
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

inf_nan_summary = {}

for fname in files:
    path = os.path.join(raw_dir, fname)
    if not os.path.exists(path):
        continue
    # Read chunk or full file
    df = pd.read_csv(path, encoding='latin-1', low_memory=False)
    df.columns = [c.strip() for c in df.columns]
    
    # Filter valid rows (where Label is not null)
    df = df[df['Label'].notna()]
    
    cols_with_inf = {}
    cols_with_nan = {}
    
    for c in df.columns:
        if c in ['Flow ID', 'Source IP', 'Destination IP', 'Timestamp', 'Label', 'External IP']:
            continue
        # Convert numeric
        s = pd.to_numeric(df[c], errors='coerce')
        nan_cnt = int(s.isna().sum())
        # Check inf on original column if numeric or converted
        inf_cnt = int(np.isinf(s).sum())
        
        if inf_cnt > 0:
            cols_with_inf[c] = inf_cnt
        if nan_cnt > 0:
            cols_with_nan[c] = nan_cnt
            
    inf_nan_summary[fname] = {
        'valid_rows': len(df),
        'cols_with_inf': cols_with_inf,
        'cols_with_nan': cols_with_nan,
        'dest_port_dtype': str(df['Destination Port'].dtype) if 'Destination Port' in df.columns else 'N/A',
        'dest_port_min': int(df['Destination Port'].min()) if 'Destination Port' in df.columns else 'N/A',
        'dest_port_max': int(df['Destination Port'].max()) if 'Destination Port' in df.columns else 'N/A',
        'dest_port_unique': int(df['Destination Port'].nunique()) if 'Destination Port' in df.columns else 'N/A',
    }
    print(f"=== {fname} ===")
    print(f"Valid rows: {len(df)}")
    print(f"Columns with Inf: {cols_with_inf}")
    print(f"Columns with NaN: {cols_with_nan}")
    print(f"Destination Port: dtype={inf_nan_summary[fname]['dest_port_dtype']}, min={inf_nan_summary[fname]['dest_port_min']}, max={inf_nan_summary[fname]['dest_port_max']}, unique={inf_nan_summary[fname]['dest_port_unique']}")
    print()
