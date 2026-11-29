import json

p = "deliverables/phase_B/complete_evaluation_metrics.json"
with open(p, "r") as f:
    data = json.load(f)

print("Keys in complete_evaluation_metrics.json:", list(data.keys()))
if "models" in data:
    for m, mdata in data["models"].items():
        print(f"Model: {m}")
        if "test" in mdata:
            print(f"  Test metrics: {mdata['test'].get('macro_f1')}, acc={mdata['test'].get('accuracy')}")
        if "holdout" in mdata:
            print(f"  Holdout metrics: {mdata['holdout'].get('macro_f1')}, acc={mdata['holdout'].get('accuracy')}")
        if "val" in mdata:
            print(f"  Val metrics: {mdata['val'].get('macro_f1')}, acc={mdata['val'].get('accuracy')}")

