import os
import hashlib
import json
import pandas as pd
import pyarrow.parquet as pq

DATA_DIR = r"C:\Users\vamshi rao\.gemini\antigravity\scratch\Dissertation_Project\data\processed"

files = [
    "train_primary.parquet",
    "train_2018_primary.parquet",
    "val.parquet",
    "holdout.parquet",
    "cal.parquet",
    "test.parquet",
    "train_a7h.parquet"
]

def get_sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

results = []

for f in files:
    p = os.path.join(DATA_DIR, f)
    if not os.path.exists(p):
        results.append({"file": f, "exists": False})
        continue
    
    size_bytes = os.path.getsize(p)
    sha = get_sha256(p)
    
    table = pq.read_table(p)
    num_rows = table.num_rows
    num_cols = table.num_columns
    col_names = table.column_names
    
    # Read label distribution if label column exists
    label_col = None
    for c in ['label', 'Label', 'class', 'Class', 'attack_cat', 'target']:
        if c in col_names:
            label_col = c
            break
            
    label_dist = {}
    if label_col:
        s = table[label_col].to_pandas().value_counts().to_dict()
        label_dist = {str(k): int(v) for k, v in s.items()}
        
    results.append({
        "file": f,
        "exists": True,
        "size_bytes": size_bytes,
        "sha256": sha,
        "num_rows": num_rows,
        "num_cols": num_cols,
        "label_col": label_col,
        "label_dist": label_dist,
        "col_sample": col_names[:10],
        "col_total_count": len(col_names)
    })

with open("audit_local_datasets.json", "w", encoding="utf-8") as out:
    json.dump(results, out, indent=2)

print("Dataset audit complete. Output saved to audit_local_datasets.json")

