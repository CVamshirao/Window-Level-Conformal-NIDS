import pyarrow.parquet as pq
import pandas as pd
import json

DATA_DIR = r"C:\Users\vamshi rao\.gemini\antigravity\scratch\Dissertation_Project\data\processed"

files = ["val.parquet", "holdout.parquet", "cal.parquet", "train_primary.parquet", "train_2018_primary.parquet"]

for f in files:
    p = f"{DATA_DIR}\\{f}"
    schema = pq.read_schema(p)
    col_names = schema.names
    print("=" * 70)
    print(f"FILE: {f} (Total columns: {len(col_names)})")
    
    # Check potential label columns
    potential_labels = [c for c in col_names if any(k in c.lower() for k in ['label', 'class', 'target', 'attack', 'category', 'type'])]
    print("Potential label columns:", potential_labels)
    
    # Read first 5 rows of those columns
    df = pq.read_table(p, columns=potential_labels if potential_labels else col_names[:5]).to_pandas()
    print("Sample values:")
    print(df.head())
    
    for c in potential_labels:
        vc = df[c].value_counts(dropna=False)
        print(f"\nValue counts for '{c}' (from full file):")
        full_vc = pq.read_table(p, columns=[c]).to_pandas()[c].value_counts(dropna=False)
        print(full_vc)

