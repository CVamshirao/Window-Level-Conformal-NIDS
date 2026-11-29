import os, glob, pandas as pd
from datetime import datetime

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

day_stats = []

for day, fnames in day_files.items():
    all_ts = []
    total_flows = 0
    for fn in fnames:
        p = os.path.join('data/raw', fn)
        # read header first
        with open(p, 'r', encoding='latin1') as f:
            header_line = f.readline()
        cols = [c.strip() for c in header_line.split(',')]
        ts_col_idx = None
        for i, c in enumerate(cols):
            if c == 'Timestamp':
                ts_col_idx = i
                break
        
        df = pd.read_csv(p, usecols=[ts_col_idx], encoding='cp1252', low_memory=False)
        ts_series = df.iloc[:, 0].dropna()
        ts_series = ts_series[ts_series.astype(str).str.strip() != '']
        total_flows += len(ts_series)
        
        parsed = [parse_ts(t) for t in ts_series]
        all_ts.extend(parsed)
    
    all_ts.sort()
    t_min = all_ts[0]
    t_max = all_ts[-1]
    duration_sec = (t_max - t_min).total_seconds()
    duration_min = duration_sec / 60.0
    complete_15 = int(duration_min // 15)
    rem_min = duration_min % 15
    inc_windows = 1 if rem_min > 0 else 0
    total_w = complete_15 + inc_windows
    
    day_stats.append({
        'day': day,
        'first_ts': t_min.strftime('%Y-%m-%d %H:%M:%S'),
        'last_ts': t_max.strftime('%Y-%m-%d %H:%M:%S'),
        'duration_min': duration_min,
        'complete_15_windows': complete_15,
        'incomplete_windows': inc_windows,
        'rem_min': rem_min,
        'total_windows': total_w,
        'purged_windows': 3,
        'flows': total_flows
    })

print(f"{'Day':<12} | {'First Timestamp':<20} | {'Last Timestamp':<20} | {'Duration (min)':<14} | {'Complete 15m':<12} | {'Inc W':<6} | {'Purged':<6}")
print('-'*105)
for s in day_stats:
    print(f"{s['day']:<12} | {s['first_ts']:<20} | {s['last_ts']:<20} | {s['duration_min']:<14.2f} | {s['complete_15_windows']:<12} | {s['incomplete_windows']:<6} | {s['purged_windows']:<6}")
