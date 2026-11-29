import json

with open("deliverables/bigflow_cohort_design/colab_empirical_audit/audit_manifests/colab_empirical_summary.json") as f:
    d = json.load(f)

print("Old Option A summary:")
for k, v in d.items():
    if "train" in k.lower() or "flow" in k.lower() or "attack" in k.lower() or "b2" in k.lower():
        print(f"{k}: {v}")

