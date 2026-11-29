import json
import os

p1 = r"deliverables\bigflow_cohort_design\revised_pure_cse_audit\audit_manifests\part48_row_selection_manifest_v2_2.json"
if os.path.exists(p1):
    with open(p1, "r") as fp:
        data = json.load(fp)
        print("=== part48_row_selection_manifest_v2_2.json ===")
        print(json.dumps(data, indent=2)[:2000])


