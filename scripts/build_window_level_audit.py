import os, json
from datetime import datetime, timedelta
import pandas as pd
from collections import defaultdict

manifest = json.load(open('deliverables/phase_A/split_manifest_B2.json'))
role_bounds = manifest['role_boundaries_by_day']

def parse_cic_ts(ts):
    parts = str(ts).strip().split()
    d_parts = [int(x) for x in parts[0].split('/')]
    t_parts = [int(x) for x in parts[1].split(':')]
    h = t_parts[0]
    m = t_parts[1]
    s = t_parts[2] if len(t_parts) > 2 else 0
    if 1 <= h <= 7: h += 12
    return datetime(2017, 7, d_parts[0], h, m, s)

day_files = {
    'Monday': ['Monday-WorkingHours.pcap_ISCX.csv'],
    'Tuesday': ['Tuesday-WorkingHours.pcap_ISCX.csv'],
    'Wednesday': ['Wednesday-workingHours.pcap_ISCX.csv'],
    'Thursday': ['Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv', 'Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv'],
    'Friday': ['Friday-WorkingHours-Morning.pcap_ISCX.csv', 'Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv', 'Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv']
}

def clean_label(lbl):
    s = str(lbl).strip()
    s_upper = s.upper()
    if 'BENIGN' in s_upper: return 'BENIGN'
    if 'HULK' in s_upper: return 'DoS Hulk'
    if 'GOLDENEYE' in s_upper: return 'DoS GoldenEye'
    if 'SLOWLORIS' in s_upper: return 'DoS slowloris'
    if 'SLOWHTTPTEST' in s_upper: return 'DoS Slowhttptest'
    if 'DDOS' in s_upper: return 'DDoS'
    if 'PORTSCAN' in s_upper: return 'PortScan'
    if 'FTP' in s_upper: return 'FTP-Patator'
    if 'SSH' in s_upper: return 'SSH-Patator'
    if 'BOT' in s_upper: return 'Bot'
    if 'INFILTRATION' in s_upper or 'INFILTERATION' in s_upper: return 'Infiltration'
    if 'HEARTBLEED' in s_upper: return 'Heartbleed'
    if 'WEB ATTACK' in s_upper:
        if 'BRUTE' in s_upper: return 'Web Attack - Brute Force'
        if 'XSS' in s_upper: return 'Web Attack - XSS'
        if 'SQL' in s_upper: return 'Web Attack - Sql Injection'
        return 'Web Attack'
    return s

all_window_records = []

for day, fnames in day_files.items():
    bounds = role_bounds[day]
    t_start = datetime.strptime(bounds['day_start'], "%Y-%m-%d %H:%M:%S")
    t_train_end = datetime.strptime(bounds['train_range'][1], "%Y-%m-%d %H:%M:%S")
    t_p1_end = datetime.strptime(bounds['purge1_range'][1], "%Y-%m-%d %H:%M:%S")
    t_val_end = datetime.strptime(bounds['val_range'][1], "%Y-%m-%d %H:%M:%S")
    t_p2_end = datetime.strptime(bounds['purge2_range'][1], "%Y-%m-%d %H:%M:%S")
    t_cal_end = datetime.strptime(bounds['cal_range'][1], "%Y-%m-%d %H:%M:%S")
    t_p3_end = datetime.strptime(bounds['purge3_range'][1], "%Y-%m-%d %H:%M:%S")
    t_test_end = datetime.strptime(bounds['test_range'][1], "%Y-%m-%d %H:%M:%S")
    t_day_end = datetime.strptime(bounds['incomplete_range'][1], "%Y-%m-%d %H:%M:%S")
    
    # Track flows per window index
    window_benign = defaultdict(int)
    window_attacks = defaultdict(lambda: defaultdict(int))
    
    print(f"Loading {day} CSVs...")
    for fn in fnames:
        p = os.path.join('data/raw', fn)
        df = pd.read_csv(p, usecols=lambda c: c.strip() in ['Timestamp', 'Label'], encoding='cp1252', low_memory=False)
        df.columns = [c.strip() for c in df.columns]
        df = df[df['Label'].notna() & (df['Label'].astype(str).str.strip() != '')]
        
        for ts_str, lbl_raw in zip(df['Timestamp'], df['Label']):
            lbl = clean_label(lbl_raw)
            dt = parse_cic_ts(ts_str)
            w_idx = int((dt - t_start).total_seconds() // (15 * 60))
            if lbl == 'BENIGN':
                window_benign[w_idx] += 1
            else:
                window_attacks[w_idx][lbl] += 1

    # Number of complete windows
    total_complete_w = int((t_test_end - t_start).total_seconds() // (15 * 60))
    
    for w_i in range(total_complete_w + 1):
        w_start = t_start + timedelta(minutes=w_i * 15)
        w_end = min(w_start + timedelta(minutes=15), t_day_end)
        
        if w_i < total_complete_w:
            # Complete window
            if w_start < t_train_end: role = "TRAIN"
            elif w_start < t_p1_end: role = "PURGE_1"
            elif w_start < t_val_end: role = "VALIDATION"
            elif w_start < t_p2_end: role = "PURGE_2"
            elif w_start < t_cal_end: role = "CALIBRATION"
            elif w_start < t_p3_end: role = "PURGE_3"
            else: role = "TEST"
            is_complete = True
        else:
            # Trailing incomplete window
            role = "INCOMPLETE"
            is_complete = False
            w_start = t_test_end
            w_end = t_day_end
            if w_start >= w_end: continue # No incomplete window if cleanly divisible
            
        b_cnt = window_benign[w_i]
        atks = window_attacks[w_i]
        atk_cnt = sum(atks.values())
        tot_cnt = b_cnt + atk_cnt
        atk_summary = "; ".join([f"{k}:{v}" for k, v in sorted(atks.items())]) if atks else "None"
        
        # Feasibility check for TEST role: alpha_c * m_b >= 5 (using smallest primary alpha_c = 0.00185)
        pass_feas = (b_cnt * 0.00185 >= 5.0) if role == "TEST" else "N/A"
        
        all_window_records.append({
            'window_id': f"{day}_W{w_i:02d}",
            'capture_day': day,
            'window_index': w_i,
            'start_time': w_start.strftime("%Y-%m-%d %H:%M:%S"),
            'end_time': w_end.strftime("%Y-%m-%d %H:%M:%S"),
            'b2_role': role,
            'is_complete': is_complete,
            'benign_flows': b_cnt,
            'attack_flows': atk_cnt,
            'total_flows': tot_cnt,
            'attacks_present': atk_summary,
            'test_feasibility_pass': pass_feas
        })

df_win = pd.DataFrame(all_window_records)
out_csv = 'deliverables/phase_A/window_level_audit.csv'
df_win.to_csv(out_csv, index=False)
print(f"Generated {out_csv} with {len(df_win)} window records.")
print(f"Total flows in audit: {df_win['total_flows'].sum():,} (Benign: {df_win['benign_flows'].sum():,}, Attack: {df_win['attack_flows'].sum():,})")

