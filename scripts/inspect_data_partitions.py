import os
import json
import pandas as pd
import pyarrow.parquet as pq

def inspect_data():
    meta_path = "data/processed/partition_metadata.json"
    if os.path.exists(meta_path):
        with open(meta_path, "r") as f:
            print("--- partition_metadata.json ---")
            print(json.dumps(json.load(f), indent=2))
            
    print("\n--- Inspecting Parquet Files in data/processed ---")
    parquet_files = [f for f in os.listdir("data/processed") if f.endswith(".parquet")]
    for pf in sorted(parquet_files):
        full_path = os.path.join("data/processed", pf)
        pfile = pq.ParquetFile(full_path)
        num_rows = pfile.metadata.num_rows
        num_cols = pfile.metadata.num_columns
        size_bytes = os.path.getsize(full_path)
        print(f"\nFile: {pf}")
        print(f"  Rows: {num_rows:,} | Cols: {num_cols} | Size: {size_bytes:,} bytes")
        
        # Read schema column names
        cols = pfile.schema.names
        label_col = None
        for cand in ["norm_label", "Label", "label", "attack_cat"]:
            if cand in cols:
                label_col = cand
                break
        print(f"  Detected label column: {label_col}")
        
        # Read labels and value counts
        if label_col:
            df_label = pq.read_table(full_path, columns=[label_col]).to_pandas()
            vc = df_label[label_col].value_counts().to_dict()
            print(f"  Value counts for {label_col}:")
            for k, v in sorted(vc.items()):
                print(f"    {k}: {v:,}")

if __name__ == "__main__":
    inspect_data()

