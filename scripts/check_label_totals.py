import os, pandas as pd

# Let's count labels across the entire dataset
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

file_counts = {}

for fn in files:
    path = os.path.join('data/raw', fn)
    with open(path, 'r', encoding='latin1') as f:
        header_line = f.readline()
    cols = [c.strip() for c in header_line.split(',')]
    lbl_idx = cols.index('Label')
    
    df = pd.read_csv(path, usecols=[lbl_idx], encoding='cp1252', low_memory=False)
    df.columns = ['Label']
    df = df[df['Label'].notna() & (df['Label'].astype(str).str.strip() != '')]
    
    counts = df['Label'].value_counts().to_dict()
    file_counts[fn] = {
        'total': len(df),
        'counts': counts
    }
    print(f"=== {fn}: total={len(df):,} ===")
    for k, v in counts.items():
        print(f"  {repr(k)}: {v:,}")

# Let's check cross-file exact duplicates
print("\nNow checking cross-file or full-dataset properties...")

