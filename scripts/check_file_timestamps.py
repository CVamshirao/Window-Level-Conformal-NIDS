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
    df = pd.read_csv(
        path,
        usecols=lambda c: c.strip() in ['Timestamp', 'Label'],
        encoding='latin-1',
        low_memory=False
    )
    df.columns = [c.strip() for c in df.columns]
    df = df[df['Label'].notna()]
    ts = pd.to_datetime(df['Timestamp'], format='mixed', dayfirst=True)
    print(f"=== {fname} ===")
    print(f"  Rows: {len(df):,}")
    print(f"  Min Timestamp: {ts.min()}")
    print(f"  Max Timestamp: {ts.max()}")
    print(f"  Duration: {ts.max() - ts.min()}")
    print()
