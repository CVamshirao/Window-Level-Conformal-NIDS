import json, os
from collections import defaultdict
import pandas as pd

# Load reconciled_b2_attack_census.json
census_path = 'deliverables/phase_A/reconciled_b2_attack_census.json'
with open(census_path, 'r') as f:
    census = json.load(f)

attack_windows = census['attack_windows']
attack_rows = census['attack_rows']

crosstab = []

# Generate flat cross-tabulation: Attack label, Capture day, Window ID, B2 role, Number of flows
for atk_name, w_dict in sorted(attack_windows.items()):
    for w_full, count in sorted(w_dict.items()):
        # w_full is like "Tuesday_W21_CAL" or "Thursday_W22_PURGE3"
        parts = w_full.split('_')
        day = parts[0]
        w_id = f"{parts[0]}_{parts[1]}"
        role = parts[2]
        crosstab.append({
            'Attack label': atk_name,
            'Capture day': day,
            'Window ID': w_id,
            'B2 role': role,
            'Number of flows': count
        })

df_ct = pd.DataFrame(crosstab)
print(f"Total attack-bearing window entries: {len(df_ct)}")
print(f"Sum of flows in crosstab: {df_ct['Number of flows'].sum():,}")

# Verification checks
print("\n--- Verification Checks ---")
print("1. Total attack flows equals 557,646:", df_ct['Number of flows'].sum() == 557646)

# Check per-label sums
label_sums = df_ct.groupby('Attack label')['Number of flows'].sum().to_dict()
raw_totals = {r['label']: r['raw_total'] for r in attack_rows}
all_match = True
for l, s in label_sums.items():
    if s != raw_totals.get(l, 0):
        print(f"Mismatch for {l}: crosstab={s}, raw_total={raw_totals.get(l)}")
        all_match = False
print("2. Per-window attack counts sum to per-label totals:", all_match)

# Check B2 role totals
role_sums = df_ct.groupby('B2 role')['Number of flows'].sum().to_dict()
print("3. Role totals across all attacks:")
for r, s in sorted(role_sums.items()):
    print(f"   {r:<12}: {s:,} flows")

# Save detailed crosstab to CSV
df_ct.to_csv('deliverables/phase_A/attack_window_crosstab.csv', index=False)
print("Saved attack_window_crosstab.csv successfully.")

