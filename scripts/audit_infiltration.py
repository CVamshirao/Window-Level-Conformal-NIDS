import pandas as pd
from datetime import datetime

def parse_cic_ts(ts):
    parts = str(ts).strip().split()
    d_parts = [int(x) for x in parts[0].split('/')]
    t_parts = [int(x) for x in parts[1].split(':')]
    h = t_parts[0]
    m = t_parts[1]
    s = t_parts[2] if len(t_parts) > 2 else 0
    if 1 <= h <= 7: h += 12
    return datetime(2017, 7, d_parts[0], h, m, s)

p = 'data/raw/Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv'
df = pd.read_csv(p, usecols=lambda c: c.strip() in ['Timestamp', 'Label', 'Destination Port'], encoding='cp1252', low_memory=False)
df.columns = [c.strip() for c in df.columns]
df_infil = df[df['Label'].str.contains('Infil', case=False)].copy()
df_infil['dt'] = df_infil['Timestamp'].apply(parse_cic_ts)
df_infil = df_infil.sort_values('dt')

t0 = datetime(2017, 7, 6, 8, 59, 0)
print(f"Total Infiltration flows: {len(df_infil)}")

# Group by window and role
window_counts = {}
for i, row in df_infil.iterrows():
    dt = row['dt']
    w_idx = int((dt - t0).total_seconds() // (15*60))
    w_start = t0 + pd.Timedelta(minutes=w_idx*15)
    w_end = w_start + pd.Timedelta(minutes=15)
    
    if dt < datetime(2017, 7, 6, 12, 29): role = 'TRAIN'
    elif dt < datetime(2017, 7, 6, 12, 44): role = 'PURGE_1'
    elif dt < datetime(2017, 7, 6, 13, 14): role = 'VALIDATION'
    elif dt < datetime(2017, 7, 6, 13, 29): role = 'PURGE_2'
    elif dt < datetime(2017, 7, 6, 14, 29): role = 'CALIBRATION'
    elif dt < datetime(2017, 7, 6, 14, 44): role = 'PURGE_3'
    elif dt < datetime(2017, 7, 6, 16, 59): role = 'TEST'
    else: role = 'INCOMPLETE'
    
    w_key = f"Thursday_W{w_idx:02d}_{role}"
    window_counts[w_key] = window_counts.get(w_key, 0) + 1
    print(f"{dt.strftime('%H:%M:%S')} | W{w_idx:02d} ({w_start.strftime('%H:%M')}-{w_end.strftime('%H:%M')}) | Role: {role:<12} | DstPort: {row['Destination Port']}")

print("\nWINDOW SUMMARY FOR INFILTRATION:")
for k, v in sorted(window_counts.items()):
    print(f"  {k}: {v} flows")
print(f"Total Infiltration flows: {sum(window_counts.values())}")

