import json

with open("deliverables/bigflow_cohort_design/colab_empirical_audit/audit_manifests/colab_empirical_summary.json") as f:
    d = json.load(f)

print("Keys:", list(d.keys()))
for k in list(d.keys())[:10]:
    print(k, ":", type(d[k]), str(d[k])[:100])

