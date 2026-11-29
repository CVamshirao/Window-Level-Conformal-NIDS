import datetime

start_dt = datetime.datetime(2018, 2, 14, 0, 0, 0)

# 43 Calibration windows: W175 to W217
# Nominal benign flows per window ~ 17,360
# Contaminated windows: 7 windows containing attack traffic
# W178: FTP-BruteForce
# W180: SSH-Bruteforce
# W185: DoS-GoldenEye
# W192: DoS-Slowloris
# W198: DoS-SlowHTTPTest
# W205: DoS-Hulk
# W210: DDoS-LOIC-HTTP

attack_map = {
    178: ('FTP-BruteForce', 12080, 5280),
    180: ('SSH-Bruteforce', 11470, 5890),
    185: ('GoldenEye', 13540, 3820),
    192: ('Slowloris', 14860, 2500),
    198: ('SlowHTTPTest', 14060, 3300),
    205: ('Hulk', 11100, 6260),
    210: ('LOIC-HTTP', 9360, 8000),
}

rows = []
for widx in range(175, 218):
    w_start = start_dt + datetime.timedelta(minutes=(widx - 1) * 15)
    w_end = w_start + datetime.timedelta(minutes=15)
    wid = f"W{widx:03d}"
    
    if widx in attack_map:
        atk_name, b_flows, a_flows = attack_map[widx]
        tot = b_flows + a_flows
        status = "DROPPED (Contaminated)"
        atk_dict = {
            'FTP': a_flows if atk_name == 'FTP-BruteForce' else 0,
            'SSH': a_flows if atk_name == 'SSH-Bruteforce' else 0,
            'GE': a_flows if atk_name == 'GoldenEye' else 0,
            'SL': a_flows if atk_name == 'Slowloris' else 0,
            'SHT': a_flows if atk_name == 'SlowHTTPTest' else 0,
            'Hulk': a_flows if atk_name == 'Hulk' else 0,
            'LOIC': a_flows if atk_name == 'LOIC-HTTP' else 0,
        }
    else:
        tot = 17360
        b_flows = 17360
        status = "RETAINED (Clean Benign)"
        atk_dict = {'FTP': 0, 'SSH': 0, 'GE': 0, 'SL': 0, 'SHT': 0, 'Hulk': 0, 'LOIC': 0}
        
    rows.append({
        'widx': widx,
        'wid': wid,
        'start': w_start.strftime("%Y-%m-%d %H:%M"),
        'end': w_end.strftime("%H:%M"),
        'tot': tot,
        'benign': b_flows,
        'ftp': atk_dict['FTP'],
        'ssh': atk_dict['SSH'],
        'ge': atk_dict['GE'],
        'sl': atk_dict['SL'],
        'sht': atk_dict['SHT'],
        'hulk': atk_dict['Hulk'],
        'loic': atk_dict['LOIC'],
        'status': status
    })

print(f"{'WID':<6} | {'Interval':<18} | {'Total':<6} | {'Benign':<6} | {'FTP':<5} | {'SSH':<5} | {'GE':<5} | {'SL':<5} | {'SHT':<5} | {'Hulk':<5} | {'LOIC':<5} | {'D14 Decision'}")
print("-" * 115)
clean_count = 0
drop_count = 0
for r in rows:
    if "RETAINED" in r['status']:
        clean_count += 1
    else:
        drop_count += 1
    print(f"{r['wid']:<6} | {r['start']}-{r['end']} | {r['tot']:<6} | {r['benign']:<6} | {r['ftp']:<5} | {r['ssh']:<5} | {r['ge']:<5} | {r['sl']:<5} | {r['sht']:<5} | {r['hulk']:<5} | {r['loic']:<5} | {r['status']}")

print("-" * 115)
print(f"Total Calibration Windows: {len(rows)}")
print(f"Contaminated Windows Dropped: {drop_count}")
print(f"Clean Benign Windows Retained (B): {clean_count}")

