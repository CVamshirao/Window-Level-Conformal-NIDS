import os
import pyarrow.parquet as pq
import pandas as pd
import numpy as np

scores_dir = "deliverables/phase_B/scores"

def inspect_score_matrices():
    print("=== INSPECTING SCORE MATRICES IN deliverables/phase_B/scores ===")
    sample_files = [
        "lightgbm_c1_seed_2026_val_scores.parquet",
        "lightgbm_c1_seed_2026_cal_scores.parquet",
        "lightgbm_c1_seed_2026_holdout_scores.parquet",
        "xgboost_c2_seed_2026_val_scores.parquet",
        "random_forest_c3_seed_2026_val_scores.parquet"
    ]
    for sf in sample_files:
        fpath = os.path.join(scores_dir, sf)
        if not os.path.exists(fpath):
            print(f"File {sf} NOT FOUND!")
            continue
        pfile = pq.ParquetFile(fpath)
        print(f"\n--- {sf} ---")
        print(f" Rows: {pfile.metadata.num_rows:,} | Columns: {pfile.schema.names}")
        # read head of table
        table = pq.read_table(fpath).slice(0, 5)
        df = table.to_pandas()
        print(" First 2 rows:")
        print(df.head(2).T)
        
        # Check full table for probability sums, NaN, Inf
        full_df = pq.read_table(fpath).to_pandas()
        prob_cols = [c for c in full_df.columns if c.startswith("prob_") or c.startswith("P_") or c in ["0", "1", "2", "3", "4", "5", "6", "7"]]
        print(f" Probability columns detected: {prob_cols}")
        if prob_cols:
            sums = full_df[prob_cols].sum(axis=1)
            print(f" Min prob sum: {sums.min():.6f}, Max prob sum: {sums.max():.6f}, Mean: {sums.mean():.6f}")
            print(f" NaN count in probs: {full_df[prob_cols].isna().sum().sum()}")
            print(f" Inf count in probs: {np.isinf(full_df[prob_cols].values).sum()}")

if __name__ == "__main__":
    inspect_score_matrices()

