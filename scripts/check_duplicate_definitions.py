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

print("Scanning for duplicate definitions and filtering rules that yield 72,994...")

total_dups_all = 0
total_dups_no_id = 0
total_dups_5tuple = 0

for fn in files:
    path = os.path.join('data/raw', fn)
    with open(path, 'r', encoding='latin1') as f:
        header_line = f.readline()
    cols = [c.strip() for c in header_line.split(',')]
    
    # Let's inspect some candidate feature subsets
    target_cols = [c for c in cols if c not in ['Flow ID', 'Timestamp']]
    # Read just a subset of columns to keep memory low
    # 5-tuple
    tuple_cols = [c for c in ['Source IP', 'Destination IP', 'Source Port', 'Destination Port', 'Protocol'] if c in cols]
    
    df = pd.read_csv(path, encoding='cp1252', low_memory=False)
    df.columns = [c.strip() for c in df.columns]
    df = df[df['Label'].notna() & (df['Label'].astype(str).str.strip() != '')]
    
    # 1. Duplicates on all columns except Flow ID and Timestamp
    no_id_cols = [c for c in df.columns if c not in ['Flow ID', 'Timestamp']]
    dups_no_id = df.duplicated(subset=no_id_cols).sum()
    
    # 2. Duplicates on all columns except Flow ID
    no_flowid = [c for c in df.columns if c != 'Flow ID']
    dups_no_flowid = df.duplicated(subset=no_flowid).sum()
    
    # 3. Exact duplicates
    exact_dups = df.duplicated().sum()
    
    print(f"{fn:<45}: rows={len(df):<8} | exact={exact_dups:<5} | no_flowid={dups_no_flowid:<6} | no_id_ts={dups_no_id:<6}")
    total_dups_all += exact_dups
    total_dups_no_id += dups_no_id

print('-'*80)
print(f"Total exact dups: {total_dups_all}, Total dups without ID/TS: {total_dups_no_id}")

