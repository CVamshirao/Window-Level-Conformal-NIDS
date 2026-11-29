import json
import pandas as pd

with open("deliverables/bigflow_cohort_design/colab_empirical_audit/audit_manifests/b2_role_allocation_manifest.json") as f:
    d = json.load(f)

df = pd.DataFrame(d)
print(df.groupby("b2_role")[["total_flows", "benign_flows", "attack_flows"]].sum())

