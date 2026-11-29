import os
import json
import hashlib
import pyarrow.parquet as pq
import pandas as pd
import numpy as np

fp48 = "deliverables/bigflow_cohort_design/colab_empirical_audit/data/merged_part_48.parquet"

# Compute SHA256 of the parquet file
sha256 = hashlib.sha256()
with open(fp48, "rb") as f:
    while chunk := f.read(1024 * 1024 * 8):
        sha256.update(chunk)
file_sha256 = sha256.hexdigest()
file_size_bytes = os.path.getsize(fp48)

print(f"Partition 48 File: {fp48}")
print(f"File size: {file_size_bytes:,} bytes")
print(f"SHA-256: {file_sha256}")

# Read columns
table48 = pq.read_table(fp48, columns=["FLOW_START_MILLISECONDS", "FLOW_END_MILLISECONDS", "IPV4_SRC_ADDR", "IPV4_DST_ADDR", "Label", "Attack"])
df48 = table48.to_pandas()
df48["row_idx"] = np.arange(len(df48))
df48["year"] = pd.to_datetime(df48["FLOW_START_MILLISECONDS"], unit="ms").dt.year

# Exclusion condition for BoT-IoT
is_bot = (df48["IPV4_SRC_ADDR"].str.startswith("192.168.100.")) | (df48["IPV4_DST_ADDR"].str.startswith("192.168.100."))
is_cse = ~is_bot

total_rows = len(df48)
bot_count = int(is_bot.sum())
cse_count = int(is_cse.sum())

print(f"Total rows: {total_rows:,}")
print(f"Excluded BoT-IoT rows: {bot_count:,}")
print(f"Selected CSE rows: {cse_count:,}")
print(f"Sum = {bot_count + cse_count:,}")

# Find row spans
bot_indices = df48[is_bot]["row_idx"].tolist()
cse_indices = df48[is_cse]["row_idx"].tolist()

print(f"BoT-IoT min row: {min(bot_indices)}, max row: {max(bot_indices)}")
print(f"CSE min row: {min(cse_indices)}, max row: {max(cse_indices)}")

# Contiguous pure prefix of BoT-IoT: rows 0 to min(cse_indices) - 1
first_cse = min(cse_indices)
print(f"Pure BoT-IoT prefix span: rows 0 to {first_cse - 1} (count = {first_cse:,})")

# Interleaved region: from min(cse_indices) to max(bot_indices)
last_bot = max(bot_indices)
interleaved_span = df48.iloc[first_cse:last_bot + 1]
interleaved_bot = is_bot.iloc[first_cse:last_bot + 1].sum()
interleaved_cse = is_cse.iloc[first_cse:last_bot + 1].sum()
print(f"Interleaved region: rows {first_cse:,} to {last_bot:,} (total {last_bot - first_cse + 1:,} rows)")
print(f"  BoT-IoT in interleaved region: {interleaved_bot:,}")
print(f"  CSE in interleaved region: {interleaved_cse:,}")

# Pure CSE suffix: from max(bot_indices) + 1 to 999,999
pure_cse_suffix_start = last_bot + 1
pure_cse_suffix_count = total_rows - pure_cse_suffix_start
print(f"Pure CSE suffix span: rows {pure_cse_suffix_start:,} to 999,999 (count = {pure_cse_suffix_count:,})")
print(f"Check: interleaved CSE ({interleaved_cse:,}) + pure suffix CSE ({pure_cse_suffix_count:,}) = {interleaved_cse + pure_cse_suffix_count:,}")

# Compute RLE blocks for both
df48["is_excluded"] = is_bot
df48["block"] = (df48["is_excluded"] != df48["is_excluded"].shift()).cumsum()
blocks = df48.groupby(["block", "is_excluded"]).agg(
    start_row=("row_idx", "min"),
    end_row=("row_idx", "max"),
    count=("row_idx", "count")
).reset_index()

excluded_blocks = blocks[blocks["is_excluded"] == True][["start_row", "end_row", "count"]].to_dict(orient="records")
selected_blocks = blocks[blocks["is_excluded"] == False][["start_row", "end_row", "count"]].to_dict(orient="records")

print(f"Total excluded blocks (runs): {len(excluded_blocks)}")
print(f"Total selected blocks (runs): {len(selected_blocks)}")

manifest_v2_2 = {
    "manifest_version": "v2.2",
    "partition_number": 48,
    "filename": "merged_part_48.parquet",
    "alt_filename": "merged_part.48.parquet",
    "file_size_bytes": file_size_bytes,
    "sha256": file_sha256,
    "total_rows": total_rows,
    "accounting_summary": {
        "selected_cse_cic_ids2018_rows": cse_count,
        "excluded_bot_iot_rows": bot_count,
        "sum_check": f"{cse_count} + {bot_count} = {cse_count + bot_count} (exact match: {bool(cse_count + bot_count == total_rows)})"
    },
    "macro_segmentation": {
        "pure_bot_iot_prefix": {
            "start_row": 0,
            "end_row": first_cse - 1,
            "count": first_cse,
            "classification": "100.0% pure BoT-IoT (excluded)"
        },
        "interleaved_transition_region": {
            "start_row": first_cse,
            "end_row": last_bot,
            "total_rows": last_bot - first_cse + 1,
            "bot_iot_rows": int(interleaved_bot),
            "cse_rows": int(interleaved_cse)
        },
        "pure_cse_suffix": {
            "start_row": pure_cse_suffix_start,
            "end_row": total_rows - 1,
            "count": pure_cse_suffix_count,
            "classification": "100.0% pure CSE-CIC-IDS2018 (selected)"
        }
    },
    "selection_rule": {
        "description": "Select all flows belonging to CSE-CIC-IDS2018 and exclude BoT-IoT testbed flows",
        "python_code": "~(df['IPV4_SRC_ADDR'].str.startswith('192.168.100.') | df['IPV4_DST_ADDR'].str.startswith('192.168.100.'))",
        "sql_predicate": "NOT (IPV4_SRC_ADDR LIKE '192.168.100.%' OR IPV4_DST_ADDR LIKE '192.168.100.%')"
    },
    "source_classification_evidence": {
        "selected_constituent": "NF-CSE-CIC-IDS2018-v3",
        "selected_internal_subnet_172_31": int(((is_cse) & (df48["IPV4_SRC_ADDR"].str.startswith("172.31.") | df48["IPV4_DST_ADDR"].str.startswith("172.31."))).sum()),
        "selected_external_infrastructure_0_0_0_0": int(((is_cse) & ~(df48["IPV4_SRC_ADDR"].str.startswith("172.31.") | df48["IPV4_DST_ADDR"].str.startswith("172.31."))).sum()),
        "excluded_constituent": "NF-BoT-IoT-v3",
        "excluded_subnet": "192.168.100.0/24 (UNSW Canberra Cyber Lab IoT testbed: victim servers .147-.150, attackers .3-.7)"
    },
    "excluded_row_runs_sample": {
        "total_runs": len(excluded_blocks),
        "first_5_runs": excluded_blocks[:5],
        "last_5_runs": excluded_blocks[-5:]
    },
    "selected_row_runs_sample": {
        "total_runs": len(selected_blocks),
        "first_5_runs": selected_blocks[:5],
        "last_5_runs": selected_blocks[-5:]
    },
    "excluded_bot_row_indices": bot_indices
}

out_path = "deliverables/bigflow_cohort_design/revised_pure_cse_audit/audit_manifests/part48_row_selection_manifest_v2_2.json"
with open(out_path, "w") as f:
    json.dump(manifest_v2_2, f, indent=2)

print(f"\nManifest successfully written to: {out_path}")
print(f"Manifest file size: {os.path.getsize(out_path):,} bytes")

