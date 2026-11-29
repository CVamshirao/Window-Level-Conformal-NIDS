import json

p = "deliverables/phase_B/complete_evaluation_metrics.json"
with open(p, "r") as f:
    data = json.load(f)

for m in ['lightgbm_c1_seed_2026', 'xgboost_c2_seed_2026', 'random_forest_c3_seed_2026']:
    print(f"=== {m} ===")
    mdata = data[m]
    print("Partitions:", list(mdata.keys()))
    for part in mdata.keys():
        if isinstance(mdata[part], dict):
            print(f"  {part}: accuracy={mdata[part].get('accuracy')}, macro_f1={mdata[part].get('macro_f1')}, balanced_acc={mdata[part].get('balanced_accuracy')}")

