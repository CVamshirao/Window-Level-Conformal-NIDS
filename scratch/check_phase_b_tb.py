import json

data = json.load(open('deliverables/phase_B/complete_evaluation_metrics.json'))
for m, v in data.items():
    tb = v.get('test_benign_evaluation', {})
    print(m)
    for layer, ldata in tb.items():
        if 'fpr' in ldata or 'total_windows' in ldata:
            print(f"  {layer}: {ldata}")

