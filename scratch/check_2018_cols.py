import pyarrow.parquet as pq

schema = pq.read_schema("data/processed/train_2018_primary.parquet")
print("Total columns in train_2018_primary.parquet:", len(schema.names))
print("Columns:")
for i, name in enumerate(schema.names):
    if "port" in name.lower() or "label" in name.lower() or "class" in name.lower() or "day" in name.lower() or "dt" in name.lower():
        print(f"  [{i}] {name}")

