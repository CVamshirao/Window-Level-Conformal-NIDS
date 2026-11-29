import os
import hashlib
import pandas as pd

p18_path = "data/processed/train_2018_primary.parquet"
if os.path.exists(p18_path):
    df18 = pd.read_parquet(p18_path)
    print(f"2018 Primary shape: {df18.shape}")
    print(f"2018 Primary classes distribution:")
    print(df18['norm_label'].value_counts())
    h = hashlib.sha256(open(p18_path, "rb").read()).hexdigest()
    print(f"SHA256: {h}")
else:
    print(f"Missing {p18_path}")

