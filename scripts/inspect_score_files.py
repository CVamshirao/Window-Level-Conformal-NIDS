import os
import glob
import pandas as pd
import pyarrow.parquet as pq

def inspect_scores():
    print("=== INSPECTING SCORE DIRECTORIES ===")
    dirs_to_check = [
        "deliverables/phase_B/scores",
        "deliverables/phase_2/scores",
        "results/scores",
        "scores"
    ]
    for d in dirs_to_check:
        print(f"\nChecking directory: {d}")
        if os.path.exists(d):
            files = os.listdir(d)
            print(f"Found {len(files)} items in {d}")
            for f in sorted(files):
                full = os.path.join(d, f)
                size = os.path.getsize(full)
                # Check extension
                if f.endswith(".parquet"):
                    pfile = pq.ParquetFile(full)
                    print(f" [PARQUET] {f} | Rows: {pfile.metadata.num_rows:,} | Cols: {pfile.metadata.num_columns} | Size: {size:,} bytes")
                elif f.endswith(".csv"):
                    # read row count
                    with open(full, 'r', encoding='utf-8', errors='ignore') as fp:
                        lines = sum(1 for _ in fp) - 1
                    print(f" [CSV] {f} | Rows: {lines:,} | Size: {size:,} bytes")
                elif f.endswith(".npy"):
                    print(f" [NPY] {f} | Size: {size:,} bytes")
                else:
                    print(f" [OTHER] {f} | Size: {size:,} bytes")
        else:
            print(" Directory does not exist.")

if __name__ == "__main__":
    inspect_scores()

