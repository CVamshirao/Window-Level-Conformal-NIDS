import os, glob, pandas as pd
from datetime import datetime
from collections import defaultdict

with open('deliverables/phase_A/split_manifest_B2.json', 'r') as f:
    import json
    split_manifest = json.load(f)

bounds = split_manifest['role_boundaries_by_day']

def parse_ts(val):
    val = str(val).strip()
    parts = val.split(' ')
    date_parts = parts[0].split('/')
    time_parts = parts[1].split(':')
    h = int(time_parts[0])
    m = int(time_parts[1])
    s = int(time_parts[2]) if len(time_parts) > 2 else 0
    if 1 <= h <= 7:
        h += 12
    return datetime(int(date_parts[2]), int(date_parts[1]), int(date_parts[0]), h, m, s)

day_files = {
    'Monday': ['Monday-WorkingHours.pcap_ISCX.csv'],
    'Tuesday': ['Tuesday-WorkingHours.pcap_ISCX.csv'],
    'Wednesday': ['Wednesday-workingHours.pcap_ISCX.csv'],
    'Thursday': [
        'Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv',
        'Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv'
    ],
    'Friday': [
        'Friday-WorkingHours-Morning.pcap_ISCX.csv',
        'Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv',
        'Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv'
    ]
}

channel_counts = defaultdict(lambda: {'day': set(), 'original': 0, 'train': 0})

for day, fnames in day_files.items():
    day_b = bounds[day]
    train_t0 = datetime.fromisoformat(day_b['train_range'][0])
    train_t1 = datetime.fromisoformat(day_b['train_range'][1])
    
    for fn in fnames:
        p = os.path.join('data/raw', fn)
        with open(p, 'r', encoding='latin1') as f:
            header_line = f.readline()
        cols = [c.strip() for c in header_line.split(',')]
        ts_idx = cols.index('Timestamp')
        lbl_idx = cols.index('Label')
        
        df = pd.read_csv(p, usecols=[ts_idx, lbl_idx], encoding='cp1252', low_memory=False)
        df.columns = ['Timestamp', 'Label']
        df = df[df['Label'].notna() & (df['Label'].astype(str).str.strip() != '')]
        
        # normalize label
        for t, l in zip(df['Timestamp'], df['Label']):
            lbl_clean = str(l).strip()
            # Normalize canonical channel name
            norm_name = lbl_clean
            lbl_upper = lbl_clean.upper()
            if 'BENIGN' in lbl_upper:
                norm_name = 'BENIGN'
            elif 'FTP-PATATOR' in lbl_upper:
                norm_name = 'FTP-BRUTE'
            elif 'SSH-PATATOR' in lbl_upper:
                norm_name = 'SSH-BRUTE'
            elif 'GOLDENEYE' in lbl_upper:
                norm_name = 'DOS-GOLDENEYE'
            elif 'SLOWLORIS' in lbl_upper:
                norm_name = 'DOS-SLOWLORIS'
            elif 'SLOWHTTPTEST' in lbl_upper:
                norm_name = 'DOS-SLOWHTTPTEST'
            elif 'HULK' in lbl_upper:
                norm_name = 'DOS-HULK'
            elif 'WEB ATTACK' in lbl_upper:
                norm_name = 'WEB'
            elif 'BOT' in lbl_upper:
                norm_name = 'BOT'
            elif 'PORTSCAN' in lbl_upper:
                norm_name = 'PORTSCAN'
            elif 'DDOS' in lbl_upper:
                norm_name = 'DDOS'
            elif 'HEARTBLEED' in lbl_upper:
                norm_name = 'HEARTBLEED'
            elif 'INFILTRATION' in lbl_upper or 'INFILTERATION' in lbl_upper:
                norm_name = 'INFILTRATION'
                
            dt = parse_ts(t)
            channel_counts[norm_name]['original'] += 1
            channel_counts[norm_name]['day'].add(day)
            if train_t0 <= dt < train_t1:
                channel_counts[norm_name]['train'] += 1

print(f"{'Channel':<20} | {'Days':<15} | {'Original':<10} | {'Train':<10} | {'Holdout 20%':<12} | {'Remaining Train':<15} | {'Tier':<8} | {'Status'}")
print('-'*110)
for ch, data in sorted(channel_counts.items(), key=lambda x: -x[1]['original']):
    if ch == 'BENIGN':
        continue
    orig = data['original']
    trn = data['train']
    days_str = ', '.join(sorted(data['day']))
    hold = int(trn * 0.20)
    rem = trn - hold
    
    tier = 'Tier C'
    status = 'Unsupported'
    if ch in ['HEARTBLEED', 'INFILTRATION']:
        tier = 'Excluded'
        status = 'Excluded everywhere (<100 flows)'
    elif ch == 'DOS-HULK':
        tier = 'Policy Excl'
        status = 'A7-H Sensitivity arm only'
    elif rem >= 5000:
        tier = 'Tier A'
        status = 'Supported'
    elif rem >= 1000:
        tier = 'Tier B'
        status = 'Supported' if ch != 'BOT' else 'Conditional'
    else:
        if trn == 0:
            if ch == 'SSH-BRUTE':
                status = 'Alert-volume only (occurs Tue afternoon)'
            else:
                status = 'Test-only unmonitored (occurs Fri afternoon)'
        else:
            status = 'Tier C (<1000 train flows)'
            
    print(f"{ch:<20} | {days_str:<15} | {orig:<10} | {trn:<10} | {hold:<12} | {rem:<15} | {tier:<8} | {status}")

