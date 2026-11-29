import json
from collections import defaultdict

with open('deliverables/phase_A/reconciled_cal_test_windows.json', 'r') as f:
    wins = json.load(f)

print('=== CALIBRATION WINDOWS WITH ATTACKS ===')
for w in wins:
    if w['role'] == 'CALIBRATION' and not w['eligible']:
        print(f"{w['window_id']}: {w['start']} -> {w['end']} | Benign={w['benign_flows']} | Attack={w['attack_flows']} | {w['exclusion_reason']}")

print('\n=== SUMMARY OF CALIBRATION WINDOWS BY DAY ===')
day_cal = defaultdict(lambda: {'total': 0, 'clean': 0, 'with_attacks': 0})
for w in wins:
    if w['role'] == 'CALIBRATION':
        d = w['day']
        day_cal[d]['total'] += 1
        if w['eligible']:
            day_cal[d]['clean'] += 1
        else:
            day_cal[d]['with_attacks'] += 1

for d, counts in day_cal.items():
    print(f"{d:<12}: total={counts['total']}, clean={counts['clean']}, with_attacks={counts['with_attacks']}")

