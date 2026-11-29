import pandas as pd

df_test = pd.read_parquet("data/processed/test.parquet")
print(f"Shape: {df_test.shape}")
print(f"Columns: {len(df_test.columns)}")
print(f"Classes:")
print(df_test['norm_label'].value_counts())

