import pyarrow.parquet as pq
import json

p = r"C:\Users\vamshi rao\.gemini\antigravity\scratch\Dissertation_Project\data\processed\val.parquet"
schema = pq.read_schema(p)
names = schema.names
print(f"Total columns in val.parquet: {len(names)}")
print("All columns:")
for i, n in enumerate(names):
    print(f"{i:2d}: {n}")

