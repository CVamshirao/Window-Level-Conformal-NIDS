import os
import hashlib
import pandas as pd

train_path = "data/processed/train_primary.parquet"
assert os.path.exists(train_path)

df = pd.read_parquet(train_path)
print(f"Shape: {df.shape}")
print(f"Columns count: {len(df.columns)}")
print(f"Has Source Port: {'Source Port' in df.columns}")
print(f"Has Destination Port: {'Destination Port' in df.columns}")
print(f"Classes distribution:")
print(df['norm_label'].value_counts())
print(f"Total flows: {len(df):,}")

# Check SHA256 of train_primary.parquet
h = hashlib.sha256(open(train_path, "rb").read()).hexdigest()
print(f"SHA256: {h}")

