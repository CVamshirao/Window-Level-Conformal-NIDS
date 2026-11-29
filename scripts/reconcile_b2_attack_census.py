import os, json, math
from datetime import datetime, timedelta
import pandas as pd
from collections import defaultdict

manifest = json.load(open('deliverables/phase_A/split_manifest_B2.json'))
role_bounds = manifest['role_boundaries_by_day']

def parse_cic_timestamp(ts_str):
    parts = str(ts_str).strip().split()
    date_tokens = [int(x) for x in parts[0].split('/')]
    day, month, year = date_tokens[0], date_tokens[1], date_tokens[2]
    if year < 100: year += 2000
    time_tokens = [int(x) for x in parts[1].split(':')]
    hour = time_tokens[0]
    minute = time_tokens[1]
    second = time_tokens[2] if len(time_tokens) > 2 else 0
    if 1 <= hour <= 7: hour += 12
    return datetime(year, month, day, hour, minute, second)

day_files = {
    'Monday': ['Monday-WorkingHours.pcap_ISCX.csv'],
    'Tuesday': ['Tuesday-WorkingHours.pcap_ISCX.csv'],
    'Wednesday': ['Wednesday-workingHours.pcap_ISCX.csv'],
    'Thursday': ['Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv', 'Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv'],
    'Friday': ['Friday-WorkingHours-Morning.pcap_ISCX.csv', 'Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv', 'Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv']
}

# Label normalization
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

# Storage for results
attack_role_counts = defaultdict(lambda: defaultdict(int))
attack_windows = defaultdict(lambda: defaultdict(int))
benign_role_counts = defaultdict(int)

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
    
    print(f"Processing {day}...")
    for fn in fnames:
        p = os.path.join('data/raw', fn)
        df = pd.read_csv(p, usecols=lambda c: c.strip() in ['Timestamp', 'Label'], encoding='cp1252', low_memory=False)
        df.columns = [c.strip() for c in df.columns]
        df = df[df['Label'].notna() & (df['Label'].astype(str).str.strip() != '')]
        
        for ts_str, lbl_raw in zip(df['Timestamp'], df['Label']):
            lbl = clean_label(lbl_raw)
            dt = parse_cic_timestamp(ts_str)
            w_idx = int((dt - t_start).total_seconds() // (15 * 60))
            
            # Determine role
            if dt < t_train_end:
                role = "TRAIN"
                w_role_name = f"{day}_W{w_idx:02d}_TRAIN"
            elif dt < t_p1_end:
                role = "PURGE_1"
                w_role_name = f"{day}_W{w_idx:02d}_PURGE1"
            elif dt < t_val_end:
                role = "VALIDATION"
                w_role_name = f"{day}_W{w_idx:02d}_VAL"
            elif dt < t_p2_end:
                role = "PURGE_2"
                w_role_name = f"{day}_W{w_idx:02d}_PURGE2"
            elif dt < t_cal_end:
                role = "CALIBRATION"
                w_role_name = f"{day}_W{w_idx:02d}_CAL"
            elif dt < t_p3_end:
                role = "PURGE_3"
                w_role_name = f"{day}_W{w_idx:02d}_PURGE3"
            elif dt < t_test_end:
                role = "TEST"
                w_role_name = f"{day}_W{w_idx:02d}_TEST"
            else:
                role = "INCOMPLETE"
                w_role_name = f"{day}_W{w_idx:02d}_INCOMPLETE"
                
            if lbl == 'BENIGN':
                benign_role_counts[role] += 1
            else:
                attack_role_counts[lbl][role] += 1
                attack_windows[lbl][w_role_name] += 1

print("\n" + "="*110)
print("EXACT B2 ATTACK CENSUS PER ORIGINAL ATTACK LABEL:")
print("="*110)
out_rows = []
all_attacks = sorted(attack_role_counts.keys())
grand_train = 0
grand_val = 0
grand_cal = 0
grand_test = 0
grand_purge = 0
grand_incomp = 0
grand_total = 0

for atk in all_attacks:
    r_map = attack_role_counts[atk]
    c_train = r_map['TRAIN']
    c_val = r_map['VALIDATION']
    c_cal = r_map['CALIBRATION']
    c_test = r_map['TEST']
    c_purge = r_map['PURGE_1'] + r_map['PURGE_2'] + r_map['PURGE_3']
    c_incomp = r_map['INCOMPLETE']
    c_tot = c_train + c_val + c_cal + c_test + c_purge + c_incomp
    
    grand_train += c_train
    grand_val += c_val
    grand_cal += c_cal
    grand_test += c_test
    grand_purge += c_purge
    grand_incomp += c_incomp
    grand_total += c_tot
    
    # Holdout is nested within Train: 20% of c_train
    holdout = int(math.floor(0.20 * c_train)) if c_train > 0 else 0
    eff_train = c_train - holdout
    
    out_rows.append({
        'label': atk,
        'raw_total': c_tot,
        'train': c_train,
        'val': c_val,
        'cal': c_cal,
        'test': c_test,
        'purge': c_purge,
        'incomplete': c_incomp,
        'holdout_nested': holdout,
        'effective_train': eff_train
    })
    print(f"{atk:<30}: Total={c_tot:<8} | Train={c_train:<7} (eff={eff_train}, ho={holdout}) | Val={c_val:<6} | Cal={c_cal:<6} | Test={c_test:<6} | Purge={c_purge:<5} | Incomp={c_incomp:<5}")

print("-"*110)
print(f"{'TOTAL ATTACKS':<30}: Total={grand_total:<8} | Train={grand_train:<7} | Val={grand_val:<6} | Cal={grand_cal:<6} | Test={grand_test:<6} | Purge={grand_purge:<5} | Incomp={grand_incomp:<5}")

print("\nBENIGN TOTALS PER ROLE:")
for r, cnt in sorted(benign_role_counts.items()):
    print(f"  {r:<15}: {cnt:,}")
print(f"  TOTAL BENIGN   : {sum(benign_role_counts.values()):,}")
print(f"  CORPUS TOTAL   : {grand_total + sum(benign_role_counts.values()):,}")

print("\n" + "="*110)
print("EXACT WINDOW IDS FOR EACH ATTACK LABEL:")
print("="*110)
for atk in all_attacks:
    w_dict = attack_windows[atk]
    print(f"\n>>> {atk} (Total {sum(w_dict.values())}):")
    for w_name, cnt in sorted(w_dict.items()):
        print(f"    {w_name}: {cnt:,} flows")

# Save to json for reference
with open('deliverables/phase_A/reconciled_b2_attack_census.json', 'w') as f:
    json.dump({
        'attack_rows': out_rows,
        'attack_windows': {k: dict(v) for k, v in attack_windows.items()},
        'benign_roles': dict(benign_role_counts),
        'grand_totals': {
            'attack_total': grand_total,
            'benign_total': sum(benign_role_counts.values()),
            'corpus_total': grand_total + sum(benign_role_counts.values())
        }
    }, f, indent=2)
print("\nSaved reconciled_b2_attack_census.json successfully.")
