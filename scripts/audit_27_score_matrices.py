import os
import pyarrow.parquet as pq
import pandas as pd
import numpy as np

scores_dir = "deliverables/phase_B/scores"

models = ["lightgbm_c1", "xgboost_c2", "random_forest_c3"]
seeds = [2026, 2027, 2028]
partitions = ["val", "cal", "holdout"]

expected_rows = {
    "val": 77436,
    "cal": 289371,
    "holdout": 52918
}

score_cols = [
    'score_benign', 'score_ftp_brute', 'score_dos_slowloris', 
    'score_dos_slowhttptest', 'score_dos_goldeneye', 'score_web', 'score_bot'
]

def audit_matrices():
    print("=== EXHAUSTIVE AUDIT OF 27 SCORE MATRICES ===")
    results = []
    
    total_matrices = len(models) * len(seeds) * len(partitions)
    print(f"Auditing exactly {total_matrices} score matrices...\n")
    
    for part in partitions:
        print(f"\n==========================================")
        print(f"PARTITION: {part.upper()} (Expected Rows: {expected_rows[part]:,})")
        print(f"==========================================")
        for m in models:
            for s in seeds:
                fname = f"{m}_seed_{s}_{part}_scores.parquet"
                fpath = os.path.join(scores_dir, fname)
                status = "PASS"
                notes = []
                
                if not os.path.exists(fpath):
                    status = "FAIL"
                    print(f"[-] {fname}: MISSING FILE!")
                    results.append({"file": fname, "status": "MISSING"})
                    continue
                
                pfile = pq.ParquetFile(fpath)
                nrows = pfile.metadata.num_rows
                cols = pfile.schema.names
                
                if nrows != expected_rows[part]:
                    status = "FAIL"
                    notes.append(f"Row count mismatch: got {nrows:,}, expected {expected_rows[part]:,}")
                    
                missing_cols = [c for c in score_cols + ['true_label', 'class_id'] if c not in cols]
                if missing_cols:
                    status = "FAIL"
                    notes.append(f"Missing columns: {missing_cols}")
                    
                # Read data to check probability validity
                df = pq.read_table(fpath).to_pandas()
                prob_vals = df[score_cols].values
                
                nan_cnt = np.isnan(prob_vals).sum()
                inf_cnt = np.isinf(prob_vals).sum()
                if nan_cnt > 0:
                    status = "FAIL"
                    notes.append(f"NaN count: {nan_cnt}")
                if inf_cnt > 0:
                    status = "FAIL"
                    notes.append(f"Inf count: {inf_cnt}")
                    
                # Check prob sums
                sums = prob_vals.sum(axis=1)
                min_sum = sums.min()
                max_sum = sums.max()
                mean_sum = sums.mean()
                if abs(min_sum - 1.0) > 1e-4 or abs(max_sum - 1.0) > 1e-4:
                    # Note if sums deviate from 1.0
                    notes.append(f"Prob sums deviate: min={min_sum:.6f}, max={max_sum:.6f}")
                    
                print(f"[{status}] {fname}")
                print(f"      Rows: {nrows:,} | Size: {os.path.getsize(fpath):,} bytes | MinSum: {min_sum:.5f}, MaxSum: {max_sum:.5f}")
                if notes:
                    print(f"      Notes: {'; '.join(notes)}")
                    
                results.append({
                    "partition": part,
                    "model": m,
                    "seed": s,
                    "filename": fname,
                    "rows": nrows,
                    "size_bytes": os.path.getsize(fpath),
                    "min_sum": min_sum,
                    "max_sum": max_sum,
                    "nan_count": int(nan_cnt),
                    "inf_count": int(inf_cnt),
                    "status": status,
                    "notes": "; ".join(notes)
                })
                
    df_res = pd.DataFrame(results)
    out_csv = "reports/comprehensive_dissertation_audit/FINAL_SCORE_MATRIX_ALIGNMENT_AUDIT.csv"
    df_res.to_csv(out_csv, index=False)
    print(f"\nSaved score matrix audit CSV to: {out_csv}")
    print(f"Total PASS: {(df_res['status'] == 'PASS').sum()} / {len(df_res)}")

if __name__ == "__main__":
    audit_matrices()

