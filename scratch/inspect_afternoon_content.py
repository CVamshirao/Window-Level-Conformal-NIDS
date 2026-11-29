import pandas as pd
import hashlib

f = r'C:\Users\vamshi rao\.gemini\antigravity\scratch\Dissertation_Project\kaggle_upload\ai-nids-test-2018-afternoon\test_2018_afternoon.parquet'
df = pd.read_parquet(f)

print("=== norm_label distribution ===")
print(df['norm_label'].value_counts().to_string())
print()
print("=== class_id distribution ===")
print(df['class_id'].value_counts().sort_index().to_string())
print()

content_hash = hashlib.sha256(
    pd.util.hash_pandas_object(df, index=False).values.tobytes()
).hexdigest()
print(f"Content hash (row-value fingerprint): {content_hash}")

nulls = df.isnull().sum().sum()
print(f"Total null values: {nulls}")
print(f"window_id unique : {df['window_id'].unique().tolist()}")
print(f"day unique       : {df['day'].unique().tolist()}")
print(f"dt range         : {df['dt'].min()} .. {df['dt'].max()}")

