import pandas as pd
df = pd.read_parquet("deliverables/phase_B/scores/lightgbm_c1_seed_2026_val_scores.parquet")
print("Columns in saved val scores:")
print(df.columns.tolist())
print(df.head(2))

