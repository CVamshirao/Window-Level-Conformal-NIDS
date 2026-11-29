import os, glob, json, math, pandas as pd
from datetime import datetime

with open('deliverables/phase_A/split_manifest_B2.json', 'r') as f:
    split_manifest = json.load(f)

bounds = split_manifest['role_boundaries_by_day']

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

all_windows = []

for day, fnames in day_files.items():
    day_b = bounds[day]
    t_start = datetime.fromisoformat(day_b['train_range'][0])
    
    dfs = []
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
        df['_dt'] = [parse_ts(t) for t in df['Timestamp']]
        dfs.append(df)
        
    df_day = pd.concat(dfs, ignore_index=True).sort_values(by='_dt')
    df_day['win_idx'] = ((df_day['_dt'] - t_start).dt.total_seconds() // (15 * 60)).astype(int)
    
    cal_t0 = datetime.fromisoformat(day_b['cal_range'][0])
    cal_t1 = datetime.fromisoformat(day_b['cal_range'][1])
    test_t0 = datetime.fromisoformat(day_b['test_range'][0])
    test_t1 = datetime.fromisoformat(day_b['test_range'][1])
    
    cal_w_start = int((cal_t0 - t_start).total_seconds() // (15 * 60))
    cal_w_end = int((cal_t1 - t_start).total_seconds() // (15 * 60))
    test_w_start = int((test_t0 - t_start).total_seconds() // (15 * 60))
    test_w_end = int((test_t1 - t_start).total_seconds() // (15 * 60))
    
    for w_i in range(cal_w_start, cal_w_end):
        w_df = df_day[df_day['win_idx'] == w_i]
        w_t0 = t_start + pd.Timedelta(minutes=w_i * 15)
        w_t1 = w_t0 + pd.Timedelta(minutes=15)
        n_benign = int((w_df['Label'].astype(str).str.upper() == 'BENIGN').sum())
        n_attack = int(len(w_df) - n_benign)
        
        # Attack labels present
        attack_types = list(w_df[w_df['Label'].astype(str).str.upper() != 'BENIGN']['Label'].unique())
        
        eligible = bool((n_attack == 0) and (n_benign > 0))
        excl_reason = f"Contains {n_attack} attack flows ({', '.join(attack_types)})" if n_attack > 0 else ("Empty" if n_benign == 0 else "None")
        
        all_windows.append({
            'window_id': f"{day}_W{w_i:02d}_CAL",
            'day': day,
            'start': w_t0.strftime('%Y-%m-%d %H:%M:%S'),
            'end': w_t1.strftime('%Y-%m-%d %H:%M:%S'),
            'role': 'CALIBRATION',
            'complete': True,
            'purged': False,
            'benign_flows': n_benign,
            'attack_flows': n_attack,
            'eligible': eligible,
            'exclusion_reason': excl_reason
        })
        
    for w_i in range(test_w_start, test_w_end):
        w_df = df_day[df_day['win_idx'] == w_i]
        w_t0 = t_start + pd.Timedelta(minutes=w_i * 15)
        w_t1 = w_t0 + pd.Timedelta(minutes=15)
        n_benign = int((w_df['Label'].astype(str).str.upper() == 'BENIGN').sum())
        n_attack = int(len(w_df) - n_benign)
        eligible = bool(n_benign > 0)
        excl_reason = "No benign traffic" if n_benign == 0 else "None"
        
        all_windows.append({
            'window_id': f"{day}_W{w_i:02d}_TEST",
            'day': day,
            'start': w_t0.strftime('%Y-%m-%d %H:%M:%S'),
            'end': w_t1.strftime('%Y-%m-%d %H:%M:%S'),
            'role': 'TEST',
            'complete': True,
            'purged': False,
            'benign_flows': n_benign,
            'attack_flows': n_attack,
            'eligible': eligible,
            'exclusion_reason': excl_reason
        })

print(f"Audited {len(all_windows)} windows.")
cal_clean = len([w for w in all_windows if w['role'] == 'CALIBRATION' and w['eligible']])
cal_total = len([w for w in all_windows if w['role'] == 'CALIBRATION'])
test_eligible = len([w for w in all_windows if w['role'] == 'TEST' and w['eligible']])
test_total = len([w for w in all_windows if w['role'] == 'TEST'])

print(f"CAL: total={cal_total}, clean_benign={cal_clean}")
print(f"TEST: total={test_total}, eligible={test_eligible}")

with open('deliverables/phase_A/reconciled_cal_test_windows.json', 'w') as f:
    json.dump(all_windows, f, indent=2)

# Now check benign feasibility for TEST windows
# alpha_c for uniform budget across 6 active channels: alpha_c = 0.01 / 6 = 0.001666667
alpha_joint = 0.01
# active channels: FTP-BRUTE, DOS-GOLDENEYE, DOS-SLOWLORIS, DOS-SLOWHTTPTEST, WEB, BOT (6 channels)
# Uniform budget: alpha_c = 0.01 / 6 = 0.00166667
# Or global budget alpha = 0.01:
alpha_c_uniform = alpha_joint / 6.0
alpha_c_global = alpha_joint

feas_results = []
for w in [w for w in all_windows if w['role'] == 'TEST']:
    m_b = w['benign_flows']
    # Check alpha_c * m_b >= 5 under uniform (0.01/6) and global (0.01)
    val_uniform = alpha_c_uniform * m_b
    pass_uniform = val_uniform >= 5.0
    val_global = alpha_c_global * m_b
    pass_global = val_global >= 5.0
    feas_results.append({
        'window_id': w['window_id'],
        'day': w['day'],
        'benign_flows': m_b,
        'alpha_c_uniform': alpha_c_uniform,
        'val_uniform': val_uniform,
        'pass_uniform': bool(pass_uniform),
        'alpha_c_global': alpha_c_global,
        'val_global': val_global,
        'pass_global': bool(pass_global)
    })

with open('deliverables/phase_A/reconciled_benign_feasibility.json', 'w') as f:
    json.dump(feas_results, f, indent=2)

pass_count_u = len([r for r in feas_results if r['pass_uniform']])
pass_count_g = len([r for r in feas_results if r['pass_global']])
print(f"Feasibility: uniform passes {pass_count_u}/{len(feas_results)} ({pass_count_u/len(feas_results)*100:.2f}%)")
print(f"Feasibility: global passes {pass_count_g}/{len(feas_results)} ({pass_count_g/len(feas_results)*100:.2f}%)")
