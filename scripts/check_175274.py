import json
import pandas as pd

with open("deliverables/bigflow_cohort_design/revised_pure_cse_audit/audit_manifests/pure_cse_windows_manifest.json") as f:
    windows = json.load(f)

df_w = pd.DataFrame(windows)

# Check window counts and attack flows
train_windows = df_w[df_w["b2_role"] == "TRAIN"]
print("Total train windows:", len(train_windows))
print("Total train flows:", train_windows["total_flows"].sum())
print("Total train benign:", train_windows["benign_flows"].sum())
print("Total train attacks:", train_windows["attack_flows"].sum())

# What if some windows were excluded?
# Or what if we sum attack flows up to window N?
cumulative_attacks = train_windows["attack_flows"].cumsum()
matches = cumulative_attacks[cumulative_attacks == 175274]
print("Cumulative attack match for 175274:", matches)

# Check all possible subset sums of windows
for i, w in train_windows.iterrows():
    if 183483 - w["attack_flows"] == 175274:
        print(f"Window {w['window_id']} has exactly {w['attack_flows']} attacks!")

# Check if 183483 - 175274 = 8209 is related to any session or window
print("\nWindows with attack_flows around 8209:")
print(train_windows[train_windows["attack_flows"].between(8000, 8500)][["window_id", "total_flows", "attack_flows", "attacks"]])

# Check session breakdown in TRAIN
print("\nSession breakdown in TRAIN:")
sess_grp = train_windows.groupby("session_id")[["total_flows", "benign_flows", "attack_flows"]].sum()
print(sess_grp)

