import json
import pandas as pd
import pyarrow.parquet as pq
import numpy as np

# Load the generated manifest
with open("deliverables/bigflow_cohort_design/revised_pure_cse_audit/audit_manifests/pure_cse_windows_manifest.json") as f:
    windows = json.load(f)

df_w = pd.DataFrame(windows)
print("=== WINDOW LEVEL BREAKDOWN ===")
print("Windows by role:")
print(df_w["b2_role"].value_counts())
print("\nFlows by role (from window sums):")
print(df_w.groupby("b2_role")[["total_flows", "benign_flows", "attack_flows"]].sum())

# Recompute class breakdown by role from the windows manifest
role_attacks = {}
for w in windows:
    role = w["b2_role"]
    if role not in role_attacks:
        role_attacks[role] = {}
    for atk, cnt in w["attacks"].items():
        role_attacks[role][atk] = role_attacks[role].get(atk, 0) + cnt

print("\n=== ATTACKS BY ROLE (from window manifest attacks dict) ===")
for role, atks in role_attacks.items():
    print(f"\nRole: {role} (Total attacks = {sum(atks.values()):,}):")
    for atk, cnt in sorted(atks.items(), key=lambda x: -x[1]):
        print(f"  {atk}: {cnt:,}")

print("\nSum of all attacks in all windows:", sum(sum(a.values()) for a in role_attacks.values()))

