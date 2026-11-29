import os
import glob
import pandas as pd

scores_dir = "deliverables/phase_B/scores"
score_files = sorted(os.listdir(scores_dir))
print(f"Total files physically present in {scores_dir}: {len(score_files)}")

# Check score_manifest.csv
manifest_path = "deliverables/phase_B/score_manifest.csv"
if os.path.exists(manifest_path):
    df_manifest = pd.read_csv(manifest_path)
    print(f"Total rows in score_manifest.csv: {len(df_manifest)}")
    print("Manifest columns:", df_manifest.columns.tolist())
    manifest_files = df_manifest['score_file'].tolist() if 'score_file' in df_manifest.columns else df_manifest['filename'].tolist() if 'filename' in df_manifest.columns else []
    print(f"Manifest filenames count: {len(manifest_files)}")
else:
    print("score_manifest.csv does not exist!")

# Check artifact_sha256_manifest.txt
sha_manifest_path = "deliverables/phase_B/artifact_sha256_manifest.txt"
with open(sha_manifest_path) as f:
    sha_lines = [l.strip() for l in f if "scores" in l]
print(f"Total entries in artifact_sha256_manifest.txt containing 'scores': {len(sha_lines)}")

# File-by-file inventory
print("\n--- File-by-File Physical Inventory ---")
inv_rows = []
for f in score_files:
    full_path = os.path.join(scores_dir, f)
    sz = os.path.getsize(full_path)
    try:
        df_tmp = pd.read_parquet(full_path)
        nrows, ncols = df_tmp.shape
    except Exception as e:
        nrows, ncols = -1, -1
    
    # parse model_id and partition
    parts = f.replace(".parquet", "").split("_")
    # e.g., lightgbm_c1_seed_2026_val_scores
    part = parts[-2] # e.g. val, cal, holdout, test
    model_id = "_".join(parts[:-2])
    inv_rows.append({
        "filename": f,
        "path": f"deliverables/phase_B/scores/{f}",
        "size_bytes": sz,
        "rows": nrows,
        "cols": ncols,
        "model_id": model_id,
        "partition": part
    })

inv_df = pd.DataFrame(inv_rows)
print(inv_df[['filename', 'rows', 'cols', 'size_bytes']].to_string())

print("\nBreakdown by model architecture:")
print(inv_df['model_id'].value_counts())
print("\nBreakdown by partition:")
print(inv_df['partition'].value_counts())

