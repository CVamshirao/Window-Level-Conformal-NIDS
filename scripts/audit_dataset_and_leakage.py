import os
import hashlib
import json
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

DATA_DIR = r"C:\Users\vamshi rao\.gemini\antigravity\scratch\Dissertation_Project\data\processed"

files = {
    "train_primary": "train_primary.parquet",
    "train_2018_primary": "train_2018_primary.parquet",
    "val": "val.parquet",
    "holdout": "holdout.parquet",
    "cal": "cal.parquet",
    "test": "test.parquet",
    "train_a7h": "train_a7h.parquet"
}

def get_sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

# 1. Inspect Schema and Column details
schema_path = r"C:\Users\vamshi rao\.gemini\antigravity\scratch\Dissertation_Project\deliverables\phase_2\manifests\PHASE_2_FINAL_FEATURE_SCHEMA.csv"
schema_df = pd.read_csv(schema_path)
canonical_features = schema_df['canonical_feature_name'].tolist()
print(f"Loaded {len(canonical_features)} canonical features from schema.")

metadata_summary = {}
class_distributions = {}
feature_integrity = {}

for name, fname in files.items():
    p = os.path.join(DATA_DIR, fname)
    if not os.path.exists(p):
        continue
    
    size_bytes = os.path.getsize(p)
    sha = get_sha256(p)
    
    table = pq.read_table(p)
    num_rows = table.num_rows
    col_names = table.column_names
    
    # Check if all canonical features exist in col_names
    missing_feats = [f for f in canonical_features if f not in col_names]
    extra_cols = [c for c in col_names if c not in canonical_features]
    
    # Class distribution by norm_label and class_id
    label_vc = {}
    class_id_vc = {}
    if 'norm_label' in col_names:
        label_vc = table['norm_label'].to_pandas().value_counts(dropna=False).to_dict()
    if 'class_id' in col_names:
        class_id_vc = table['class_id'].to_pandas().value_counts(dropna=False).to_dict()
    
    # Check for NaN / Inf in canonical features on a sample or entire split
    print(f"Checking features integrity for {fname}...")
    # Read canonical features only
    available_canonical = [f for f in canonical_features if f in col_names]
    df_feats = table.select(available_canonical).to_pandas()
    
    null_counts = df_feats.isnull().sum().to_dict()
    total_nulls = sum(null_counts.values())
    
    # Inf counts
    numeric_df = df_feats.select_dtypes(include=[np.number])
    is_inf = np.isneginf(numeric_df) | np.isposinf(numeric_df)
    total_infs = int(is_inf.to_numpy().sum())
    
    metadata_summary[name] = {
        "file": fname,
        "size_bytes": size_bytes,
        "sha256": sha,
        "rows": num_rows,
        "cols": len(col_names),
        "missing_canonical_features": missing_feats,
        "extra_columns": extra_cols,
        "total_null_entries": int(total_nulls),
        "total_inf_entries": int(total_infs)
    }
    
    class_distributions[name] = {
        "norm_label": {str(k): int(v) for k, v in label_vc.items()},
        "class_id": {str(k): int(v) for k, v in class_id_vc.items()}
    }

report = {
    "metadata": metadata_summary,
    "class_distributions": class_distributions
}

with open("data_audit_summary.json", "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)

print("Saved data_audit_summary.json successfully.")

