import pyarrow.parquet as pq
import pandas as pd

fpath = "deliverables/phase_B/scores/lightgbm_c1_seed_2026_cal_scores.parquet"
df = pq.read_table(fpath, columns=["window_id", "day", "true_label"]).to_pandas()
print("Total rows:", len(df))
print("\nUnique window_ids and counts:")
vc = df["window_id"].value_counts()
print(f"Total unique windows: {len(vc)}")
for w, c in vc.items():
    print(f"  {w}: {c:,} flows")

print("\nCross-tab of window_id and true_label:")
ct = pd.crosstab(df["window_id"], df["true_label"])
print(ct)

