import os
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

for fname in files:
    path = os.path.join(raw_dir, fname)
    if not os.path.exists(path):
        continue
    df_head = pd.read_csv(path, nrows=5, encoding='latin-1')
    cols = [c.strip() for c in df_head.columns]
    
    df_sample = pd.read_csv(
        path,
        usecols=lambda c: c.strip() in ['Label', 'Timestamp', 'Destination Port'],
        encoding='latin-1',
        low_memory=False
    )
    df_sample.columns = [c.strip() for c in df_sample.columns]
    
    print(f"=== {fname} ===")
    print(f"Total Rows: {len(df_sample)}, Total Columns in CSV: {len(cols)}")
    if 'Timestamp' in df_sample.columns:
        ts_sample = df_sample['Timestamp'].dropna().iloc[:2].tolist()
        print(f"Timestamp samples: {ts_sample}")
    if 'Label' in df_sample.columns:
        print("Label distribution:")
        for l, cnt in df_sample['Label'].value_counts().items():
            print(f"  {repr(l)}: {cnt}")
    print()
