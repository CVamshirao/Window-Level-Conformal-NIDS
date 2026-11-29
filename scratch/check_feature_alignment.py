import json
import pyarrow.parquet as pq

meta = json.load(open("data/processed/partition_metadata.json"))
phase_b_features = meta["feature_cols"]
print(f"Phase B feature count: {len(phase_b_features)}")

schema_2018 = pq.read_schema("data/processed/train_2018_primary.parquet")
names_2018 = set(schema_2018.names)

missing = [f for f in phase_b_features if f not in names_2018]
print(f"Missing in 2018: {missing}")

if not missing:
    print("ALL 74 PHASE B FEATURES ARE PRESENT IN train_2018_primary.parquet!")

