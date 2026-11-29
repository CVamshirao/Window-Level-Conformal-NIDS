import json

for p in ['PHASE_2_FINAL_HYPERPARAMETER_FREEZE.json', 'configs/hyperparameters_phase2_frozen.json']:
    print(f"==================== {p} ====================")
    with open(p, 'r', encoding='utf-8') as f:
        data = json.load(f)
    print(json.dumps(data.get('algorithms', {}), indent=2))
