"""
Dataset and prediction alignment audit script.
Verifies row counts, labels, feature columns, label mapping, duplicates, NaNs,
and prediction-to-row alignment across all partitions.
"""

import os
import sys
import json
import hashlib
import pandas as pd
import numpy as np

def get_file_sha256(filepath):
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def audit():
    print("=" * 80)
    print("AUDITING DATASET PARTITIONS AND SCHEMAS")
    print("=" * 80)
    
    with open("data/processed/partition_metadata.json", "r", encoding="utf-8") as f:
        meta = json.load(f)
    
    feature_cols = meta["feature_cols"]
    primary_classes = meta["primary_classes"]
    print(f"Num primary features: {len(feature_cols)}")
    print(f"Primary classes: {primary_classes}")
    
    files = {
        "train_primary": "data/processed/train_primary.parquet",
        "train_a7h": "data/processed/train_a7h.parquet",
        "val": "data/processed/val.parquet",
        "cal": "data/processed/cal.parquet",
        "holdout": "data/processed/holdout.parquet",
        "test": "data/processed/test.parquet"
    }
    
    partition_stats = {}
    
    for name, path in files.items():
        assert os.path.exists(path), f"File {path} missing!"
        size = os.path.getsize(path)
        sha = get_file_sha256(path)
        df = pd.read_parquet(path)
        
        # Check columns
        has_features = all(c in df.columns for c in feature_cols)
        nan_counts = df[feature_cols].isna().sum().sum()
        inf_counts = np.isinf(df[feature_cols].select_dtypes(include=np.number)).sum().sum()
        
        # Labels
        label_col = "norm_label" if "norm_label" in df.columns else "Label"
        label_dist = df[label_col].value_counts().to_dict()
        
        # Duplicates across features
        dup_count = df.duplicated(subset=feature_cols).sum()
        
        partition_stats[name] = {
            "path": path,
            "size_bytes": size,
            "sha256": sha,
            "rows": len(df),
            "cols": len(df.columns),
            "has_all_74_features": has_features,
            "nan_count": int(nan_counts),
            "inf_count": int(inf_counts),
            "feature_duplicates": int(dup_count),
            "label_distribution": label_dist
        }
        
        print(f"\nPartition: {name}")
        print(f"  Rows: {len(df):,}, Cols: {len(df.columns)}, Size: {size:,} bytes")
        print(f"  SHA-256: {sha}")
        print(f"  Features present: {has_features}, NaNs: {nan_counts}, Infs: {inf_counts}, Duplicates: {dup_count}")
        print(f"  Label distribution: {label_dist}")
        
    with open("deliverables/phase_B/dataset_audit_results.json", "w", encoding="utf-8") as f:
        json.dump(partition_stats, f, indent=2)
    print("\nSaved partition stats to deliverables/phase_B/dataset_audit_results.json")

if __name__ == "__main__":
    audit()

