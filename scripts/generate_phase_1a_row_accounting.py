import pandas as pd
import hashlib
import os

rows = []

# Processed partitions
partitions = [
    ("TRAIN_PRIMARY", "data/processed/train_primary.parquet"),
    ("TRAIN_A7H", "data/processed/train_a7h.parquet"),
    ("VALIDATION", "data/processed/val.parquet"),
    ("CALIBRATION", "data/processed/cal.parquet"),
    ("HOLDOUT", "data/processed/holdout.parquet"),
    ("TEST", "data/processed/test.parquet"),
]

for part_name, path in partitions:
    df = pd.read_parquet(path)
    sz = os.path.getsize(path)
    with open(path, "rb") as f:
        sha = hashlib.sha256(f.read()).hexdigest()
    
    # Label counts
    lbl_counts = df['norm_label'].value_counts().to_dict()
    total_r = len(df)
    n_cols = df.shape[1]
    
    for lbl, cnt in lbl_counts.items():
        # Determine monitored status
        if part_name in ["TRAIN_PRIMARY", "TRAIN_A7H"]:
            role = "BENIGN" if lbl == "BENIGN" else ("SENSITIVITY_ATTACK" if lbl == "DOS-HULK" else "MONITORED_ATTACK")
        elif part_name == "VALIDATION":
            role = "BENIGN" if lbl == "BENIGN" else ("MONITORED_ATTACK" if lbl == "BOT" else "UNMONITORED_TEST_ATTACK")
        elif part_name == "CALIBRATION":
            role = "BENIGN" if lbl == "BENIGN" else ("MONITORED_ATTACK" if lbl == "DOS-SLOWLORIS" else "UNMONITORED_CONTAMINATION")
        elif part_name == "HOLDOUT":
            role = "SENSITIVITY_ATTACK" if lbl == "DOS-HULK" else "MONITORED_ATTACK"
        elif part_name == "TEST":
            role = "BENIGN" if lbl == "BENIGN" else "UNMONITORED_TEST_ATTACK"
        else:
            role = "UNKNOWN"
            
        rows.append({
            "partition": part_name,
            "filepath": path,
            "partition_total_rows": total_r,
            "columns_count": n_cols,
            "label": lbl,
            "label_role": role,
            "flow_count": cnt,
            "fraction_of_partition": round(cnt / total_r, 6),
            "file_size_bytes": sz,
            "file_sha256": sha,
            "accounting_note": ""
        })

df_out = pd.DataFrame(rows)

# Add specific accounting notes
for idx, r in df_out.iterrows():
    if r['partition'] == 'HOLDOUT' and r['label'] == 'DOS-HULK':
        df_out.at[idx, 'accounting_note'] = "Isolated to Arm A7-H; excluded from primary 7-class holdout evaluation"
    elif r['partition'] == 'HOLDOUT' and r['label'] != 'DOS-HULK':
        df_out.at[idx, 'accounting_note'] = "Evaluated in primary holdout (sum of 6 monitored classes = 6,704 flows)"
    elif r['partition'] == 'VALIDATION' and r['label'] == 'PORTSCAN':
        df_out.at[idx, 'accounting_note'] = "Quarantined from 7-class closed-world val loss (77,359 + 70 = 77,429 evaluated)"
    elif r['partition'] == 'CALIBRATION' and r['label'] != 'BENIGN':
        df_out.at[idx, 'accounting_note'] = "Quarantined via Decision D14 DROP_CONTAMINATED_WINDOWS (14 pure windows, 286,010 flows)"

df_out.to_csv("PHASE_1A_ROW_ACCOUNTING.csv", index=False)
df_out.to_csv("deliverables/phase_B/PHASE_1A_ROW_ACCOUNTING.csv", index=False)
print("Saved PHASE_1A_ROW_ACCOUNTING.csv successfully.")
print(df_out[['partition', 'label', 'flow_count', 'label_role', 'accounting_note']].to_string())

