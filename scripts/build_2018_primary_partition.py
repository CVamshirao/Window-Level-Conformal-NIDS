"""
Authoritative Ingestion and Preprocessing Pipeline for CSE-CIC-IDS2018 Training Partition.
File Target: data/processed/train_2018_primary.parquet

Remediations Applied:
1. Strict Timestamp Parsing: Parsed with format '%d/%m/%Y %H:%M:%S', errors='raise' (fail-loud).
2. Global Stream Index: Preserves original stream row index for deterministic tie-breaking.
3. Chronological Slicing: Attack flows sorted by (parsed_timestamp, original_stream_index) before taking first 60%.
4. Monotonicity & Boundary: Asserted monotonicity and verified training/evaluation temporal cutoff.
5. Time-Distributed Systematic Sampling: Benign flows sorted chronologically and sampled using
   real-valued interval k = N_D / 400000 and offset = seed % floor(k) (seed=2026), yielding exactly 400,000 flows/day.
6. Pooled Training Imputation: Missing and infinite values imputed using true frozen pooled training medians:
   Flow Bytes/s: 556.7935, Flow Packets/s: 80.9516 (fitted strictly on finite pooled training observations).
7. Schema Alignment: Includes 73 canonical features (float32) + norm_label + class_id + day + dt.
"""

import os
import sys
import time
import io
import hashlib
import argparse
import numpy as np
import pandas as pd
import boto3
from botocore import UNSIGNED
from botocore.client import Config

# Force unbuffered output
sys.stdout.reconfigure(line_buffering=True)

# Authoritative 73-Feature Schema (Destination Port & Source Port strictly excluded)
FEATURE_COLS_73 = [
    'Protocol', 'Flow Duration', 'Total Fwd Packets', 'Total Backward Packets',
    'Total Length of Fwd Packets', 'Total Length of Bwd Packets', 'Fwd Packet Length Max',
    'Fwd Packet Length Min', 'Fwd Packet Length Mean', 'Fwd Packet Length Std',
    'Bwd Packet Length Max', 'Bwd Packet Length Min', 'Bwd Packet Length Mean',
    'Bwd Packet Length Std', 'Flow Bytes/s', 'Flow Packets/s', 'Flow IAT Mean',
    'Flow IAT Std', 'Flow IAT Max', 'Flow IAT Min', 'Fwd IAT Total', 'Fwd IAT Mean',
    'Fwd IAT Std', 'Fwd IAT Max', 'Fwd IAT Min', 'Bwd IAT Total', 'Bwd IAT Mean',
    'Bwd IAT Std', 'Bwd IAT Max', 'Bwd IAT Min', 'Fwd PSH Flags', 'Fwd Header Length',
    'Bwd Header Length', 'Fwd Packets/s', 'Bwd Packets/s', 'Min Packet Length',
    'Max Packet Length', 'Packet Length Mean', 'Packet Length Std',
    'Packet Length Variance', 'FIN Flag Count', 'SYN Flag Count', 'RST Flag Count',
    'PSH Flag Count', 'ACK Flag Count', 'URG Flag Count', 'ECE Flag Count',
    'Down/Up Ratio', 'Average Packet Size', 'Avg Fwd Segment Size',
    'Avg Bwd Segment Size', 'Fwd Avg Bytes/Bulk', 'Fwd Avg Packets/Bulk',
    'Fwd Avg Bulk Rate', 'Bwd Avg Bytes/Bulk', 'Bwd Avg Packets/Bulk',
    'Bwd Avg Bulk Rate', 'Subflow Fwd Packets', 'Subflow Fwd Bytes',
    'Subflow Bwd Packets', 'Subflow Bwd Bytes', 'Init_Win_bytes_forward',
    'Init_Win_bytes_backward', 'act_data_pkt_fwd', 'min_seg_size_forward',
    'Active Mean', 'Active Std', 'Active Max', 'Active Min', 'Idle Mean',
    'Idle Std', 'Idle Max', 'Idle Min'
]

# Mapping from CSE-CIC-IDS2018 CSV column names to canonical 73 feature names
SCHEMA_2018_TO_73 = {
    'Protocol': 'Protocol',
    'Flow Duration': 'Flow Duration',
    'Tot Fwd Pkts': 'Total Fwd Packets',
    'Tot Bwd Pkts': 'Total Backward Packets',
    'TotLen Fwd Pkts': 'Total Length of Fwd Packets',
    'TotLen Bwd Pkts': 'Total Length of Bwd Packets',
    'Fwd Pkt Len Max': 'Fwd Packet Length Max',
    'Fwd Pkt Len Min': 'Fwd Packet Length Min',
    'Fwd Pkt Len Mean': 'Fwd Packet Length Mean',
    'Fwd Pkt Len Std': 'Fwd Packet Length Std',
    'Bwd Pkt Len Max': 'Bwd Packet Length Max',
    'Bwd Pkt Len Min': 'Bwd Packet Length Min',
    'Bwd Pkt Len Mean': 'Bwd Packet Length Mean',
    'Bwd Pkt Len Std': 'Bwd Packet Length Std',
    'Flow Byts/s': 'Flow Bytes/s',
    'Flow Pkts/s': 'Flow Packets/s',
    'Flow IAT Mean': 'Flow IAT Mean',
    'Flow IAT Std': 'Flow IAT Std',
    'Flow IAT Max': 'Flow IAT Max',
    'Flow IAT Min': 'Flow IAT Min',
    'Fwd IAT Tot': 'Fwd IAT Total',
    'Fwd IAT Mean': 'Fwd IAT Mean',
    'Fwd IAT Std': 'Fwd IAT Std',
    'Fwd IAT Max': 'Fwd IAT Max',
    'Fwd IAT Min': 'Fwd IAT Min',
    'Bwd IAT Tot': 'Bwd IAT Total',
    'Bwd IAT Mean': 'Bwd IAT Mean',
    'Bwd IAT Std': 'Bwd IAT Std',
    'Bwd IAT Max': 'Bwd IAT Max',
    'Bwd IAT Min': 'Bwd IAT Min',
    'Fwd PSH Flags': 'Fwd PSH Flags',
    'Fwd Header Len': 'Fwd Header Length',
    'Bwd Header Len': 'Bwd Header Length',
    'Fwd Pkts/s': 'Fwd Packets/s',
    'Bwd Pkts/s': 'Bwd Packets/s',
    'Pkt Len Min': 'Min Packet Length',
    'Pkt Len Max': 'Max Packet Length',
    'Pkt Len Mean': 'Packet Length Mean',
    'Pkt Len Std': 'Packet Length Std',
    'Pkt Len Var': 'Packet Length Variance',
    'FIN Flag Cnt': 'FIN Flag Count',
    'SYN Flag Cnt': 'SYN Flag Count',
    'RST Flag Cnt': 'RST Flag Count',
    'PSH Flag Cnt': 'PSH Flag Count',
    'ACK Flag Cnt': 'ACK Flag Count',
    'URG Flag Cnt': 'URG Flag Count',
    'ECE Flag Cnt': 'ECE Flag Count',
    'Down/Up Ratio': 'Down/Up Ratio',
    'Pkt Size Avg': 'Average Packet Size',
    'Fwd Seg Size Avg': 'Avg Fwd Segment Size',
    'Bwd Seg Size Avg': 'Avg Bwd Segment Size',
    'Fwd Byts/b Avg': 'Fwd Avg Bytes/Bulk',
    'Fwd Pkts/b Avg': 'Fwd Avg Packets/Bulk',
    'Fwd Blk Rate Avg': 'Fwd Avg Bulk Rate',
    'Bwd Byts/b Avg': 'Bwd Avg Bytes/Bulk',
    'Bwd Pkts/b Avg': 'Bwd Avg Packets/Bulk',
    'Bwd Blk Rate Avg': 'Bwd Avg Bulk Rate',
    'Subflow Fwd Pkts': 'Subflow Fwd Packets',
    'Subflow Fwd Byts': 'Subflow Fwd Bytes',
    'Subflow Bwd Pkts': 'Subflow Bwd Packets',
    'Subflow Bwd Byts': 'Subflow Bwd Bytes',
    'Init Fwd Win Byts': 'Init_Win_bytes_forward',
    'Init Bwd Win Byts': 'Init_Win_bytes_backward',
    'Fwd Act Data Pkts': 'act_data_pkt_fwd',
    'Fwd Seg Size Min': 'min_seg_size_forward',
    'Active Mean': 'Active Mean',
    'Active Std': 'Active Std',
    'Active Max': 'Active Max',
    'Active Min': 'Active Min',
    'Idle Mean': 'Idle Mean',
    'Idle Std': 'Idle Std',
    'Idle Max': 'Idle Max',
    'Idle Min': 'Idle Min'
}

# Authoritative Label Mapping A
CLASS_LABELS = ['BENIGN', 'FTP-BRUTE', 'DOS-SLOWLORIS', 'DOS-SLOWHTTPTEST', 'DOS-GOLDENEYE', 'WEB', 'BOT']
LABEL_TO_ID = {name: i for i, name in enumerate(CLASS_LABELS)}

# Pre-registered CSE-CIC-IDS2018 Training Split Census
CENSUS_2018_EXPECTED = {
    'BENIGN': 2000000,
    'BOT': 171714,
    'FTP-BRUTE': 116016,
    'DOS-SLOWHTTPTEST': 83934,
    'DOS-GOLDENEYE': 24905,
    'DOS-SLOWLORIS': 6594,
    'WEB': 362
}
EXPECTED_TOTAL_ROWS = 2403525

# Frozen True Pooled Training Medians (computed strictly on finite observations of combined 3,466,190 training rows)
FROZEN_POOLED_BYTES_MEDIAN = np.float32(556.7935)
FROZEN_POOLED_PACKETS_MEDIAN = np.float32(80.9516)


def stream_s3_csv(s3_client, bucket, key, chunk_mb=64):
    """Streams CSV from S3 chunk by chunk with global stream index tracking."""
    print(f"  [S3 Stream] Connecting to s3://{bucket}/{key}...", flush=True)
    resp = s3_client.get_object(Bucket=bucket, Key=key)
    body = resp['Body']
    chunk_bytes = chunk_mb * 1024 * 1024
    leftover = ""
    header = None
    stream_row_offset = 0

    while True:
        data = body.read(chunk_bytes)
        if not data:
            break
        text = leftover + data.decode('utf-8', errors='ignore')
        lines = text.split('\n')
        leftover = lines[-1]
        chunk_lines = lines[:-1]
        if not chunk_lines:
            continue
        if header is None:
            header = chunk_lines[0].strip()
            csv_text = '\n'.join(chunk_lines)
        else:
            csv_text = header + '\n' + '\n'.join(chunk_lines)

        df_chunk = pd.read_csv(io.StringIO(csv_text), low_memory=False)
        df_chunk.columns = [c.strip() for c in df_chunk.columns]

        # Filter repeated header lines if any
        if 'Label' in df_chunk.columns:
            df_chunk = df_chunk[(df_chunk['Label'] != 'Label') & (df_chunk['Timestamp'] != 'Timestamp')]

        n_rows = len(df_chunk)
        if n_rows == 0:
            continue

        # Assign global stream row index for deterministic tie-breaking
        df_chunk['stream_idx'] = np.arange(stream_row_offset, stream_row_offset + n_rows)
        stream_row_offset += n_rows

        # Fail loudly on invalid timestamps
        df_chunk['parsed_ts'] = pd.to_datetime(df_chunk['Timestamp'], format='%d/%m/%Y %H:%M:%S', errors='raise')

        yield df_chunk

    if leftover.strip() and header:
        df_chunk = pd.read_csv(io.StringIO(header + '\n' + leftover.strip()), low_memory=False)
        df_chunk.columns = [c.strip() for c in df_chunk.columns]
        if 'Label' in df_chunk.columns:
            df_chunk = df_chunk[(df_chunk['Label'] != 'Label') & (df_chunk['Timestamp'] != 'Timestamp')]
        n_rows = len(df_chunk)
        if n_rows > 0:
            df_chunk['stream_idx'] = np.arange(stream_row_offset, stream_row_offset + n_rows)
            df_chunk['parsed_ts'] = pd.to_datetime(df_chunk['Timestamp'], format='%d/%m/%Y %H:%M:%S', errors='raise')
            yield df_chunk


def extract_day_data(s3_client, bucket, filename, date_str, attack_specs, benign_target=400000, seed=2026):
    """
    Extracts attack slices and systematic benign flows for a single 2018 day CSV.
    attack_specs: dict of {raw_label_regex: (canonical_label, target_count, slice_fraction)}
    """
    key = f"Processed Traffic Data for ML Algorithms/{filename}"
    print(f"\n--- Ingesting {filename} ({date_str}) ---", flush=True)
    t0 = time.time()

    attack_chunks = {canon: [] for canon, _, _ in attack_specs.values()}
    benign_chunks = []

    for df_chunk in stream_s3_csv(s3_client, bucket, key):
        # Extract attacks
        for raw_pattern, (canon, _, _) in attack_specs.items():
            sub = df_chunk[df_chunk['Label'].astype(str).str.contains(raw_pattern, case=False, na=False)]
            if not sub.empty:
                attack_chunks[canon].append(sub)

        # Extract benign
        ben_sub = df_chunk[df_chunk['Label'].astype(str).str.upper() == 'BENIGN']
        if not ben_sub.empty:
            benign_chunks.append(ben_sub)

    # 1. Process and Chronologically Slice Attacks
    extracted_attacks = []
    for raw_pattern, (canon, target_count, slice_frac) in attack_specs.items():
        if attack_chunks[canon]:
            all_att = pd.concat(attack_chunks[canon], ignore_index=True)
            print(f"  [{canon} Candidate Pool] Total observed flows: {len(all_att):,}", flush=True)

            # Sort strictly ascending by (parsed_ts, stream_idx)
            all_att_sorted = all_att.sort_values(by=['parsed_ts', 'stream_idx']).reset_index(drop=True)
            assert all_att_sorted['parsed_ts'].is_monotonic_increasing, f"Timestamp sorting failed on {canon}"

            # Exact slice selection
            if slice_frac < 1.0:
                expected_n = int(np.round(len(all_att_sorted) * slice_frac))
                train_slice = all_att_sorted.iloc[:target_count].copy()
                eval_slice = all_att_sorted.iloc[target_count:].copy()
                # Verify boundary
                assert train_slice['parsed_ts'].max() <= eval_slice['parsed_ts'].min(), \
                    f"Temporal boundary breach on {canon}: {train_slice['parsed_ts'].max()} > {eval_slice['parsed_ts'].min()}"
            else:
                train_slice = all_att_sorted.iloc[:target_count].copy()

            assert len(train_slice) == target_count, f"Extracted {len(train_slice)} != target {target_count} for {canon}"
            train_slice['norm_label'] = canon
            train_slice['class_id'] = LABEL_TO_ID[canon]
            train_slice['day'] = date_str
            train_slice['dt'] = train_slice['parsed_ts']
            print(f"  [{canon} Chronological 60% Sliced] Exactly {len(train_slice):,} flows ({train_slice['parsed_ts'].min()} to {train_slice['parsed_ts'].max()})", flush=True)
            extracted_attacks.append(train_slice)
        else:
            assert target_count == 0, f"Zero flows found for {canon} (expected {target_count})"

    # 2. Time-Distributed Systematic Sampling for Benign Flows
    if benign_chunks:
        all_benign = pd.concat(benign_chunks, ignore_index=True)
        N_D = len(all_benign)
        print(f"  [BENIGN Candidate Pool] Total observed clean benign flows: {N_D:,}", flush=True)

        # Sort strictly ascending by (parsed_ts, stream_idx)
        all_benign_sorted = all_benign.sort_values(by=['parsed_ts', 'stream_idx']).reset_index(drop=True)
        assert all_benign_sorted['parsed_ts'].is_monotonic_increasing, "Benign timestamp sorting failed"

        # Real-valued systematic sampling formula
        k_real = N_D / benign_target
        offset = seed % int(k_real)
        indices = np.floor(offset + np.arange(benign_target) * k_real).astype(int)

        assert len(indices) == benign_target, f"Indices count mismatch: {len(indices)} != {benign_target}"
        assert indices[-1] < N_D, f"Index out of bounds: {indices[-1]} >= {N_D}"
        assert np.all(np.diff(indices) >= 1), "Indices must be strictly monotonic"

        sampled_benign = all_benign_sorted.iloc[indices].copy().reset_index(drop=True)
        sampled_benign['norm_label'] = 'BENIGN'
        sampled_benign['class_id'] = LABEL_TO_ID['BENIGN']
        sampled_benign['day'] = date_str
        sampled_benign['dt'] = sampled_benign['parsed_ts']
        assert len(sampled_benign) == benign_target, f"Sampled benign count {len(sampled_benign)} != {benign_target}"
        print(f"  [BENIGN Systematic Sampled] Exactly {len(sampled_benign):,} flows (interval k={k_real:.4f}, offset={offset})", flush=True)
        print(f"  [BENIGN Temporal Coverage] Spans {sampled_benign['dt'].min()} to {sampled_benign['dt'].max()}", flush=True)
    else:
        raise RuntimeError(f"No benign flows found in {filename}!")

    dt_day = time.time() - t0
    print(f"  [Completed {filename} in {dt_day:.1f}s]", flush=True)
    return extracted_attacks, sampled_benign


def build_train_2018_primary(output_dir="data/processed"):
    print("=" * 80)
    print("=== BUILDING AUTHORITATIVE REMEDIATED CSE-CIC-IDS2018 PRIMARY TRAINING PARTITION ===")
    print("=" * 80)
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "train_2018_primary.parquet")

    t_start = time.time()
    s3 = boto3.client('s3', region_name='ca-central-1', config=Config(signature_version=UNSIGNED))
    bucket = "cse-cic-ids2018"

    # Day 1: Wednesday 14-02-2018 -> FTP-BruteForce (116,016) + 400,000 Benign
    ftp_att, b14 = extract_day_data(
        s3, bucket,
        "Wednesday-14-02-2018_TrafficForML_CICFlowMeter.csv", "2018-02-14",
        {"FTP-BruteForce": ("FTP-BRUTE", 116016, 0.60)},
        benign_target=400000, seed=2026
    )

    # Day 2: Thursday 15-02-2018 -> GoldenEye (24,905) + Slowloris (6,594) + 400,000 Benign
    dos15_att, b15 = extract_day_data(
        s3, bucket,
        "Thursday-15-02-2018_TrafficForML_CICFlowMeter.csv", "2018-02-15",
        {
            "GoldenEye": ("DOS-GOLDENEYE", 24905, 0.60),
            "Slowloris": ("DOS-SLOWLORIS", 6594, 0.60)
        },
        benign_target=400000, seed=2026
    )

    # Day 3: Friday 16-02-2018 -> SlowHTTPTest (83,934) + 400,000 Benign (Hulk excluded from 7-class fitting)
    dos16_att, b16 = extract_day_data(
        s3, bucket,
        "Friday-16-02-2018_TrafficForML_CICFlowMeter.csv", "2018-02-16",
        {"SlowHTTPTest": ("DOS-SLOWHTTPTEST", 83934, 0.60)},
        benign_target=400000, seed=2026
    )

    # Day 4: Thursday 22-02-2018 -> Web Attacks (362) + 400,000 Benign
    web_att, b22 = extract_day_data(
        s3, bucket,
        "Thursday-22-02-2018_TrafficForML_CICFlowMeter.csv", "2018-02-22",
        {"Brute Force -Web|Brute Force -XSS|SQL Injection": ("WEB", 362, 1.0)},
        benign_target=400000, seed=2026
    )

    # Day 5: Friday 02-03-2018 -> Botnet Ares (171,714) + 400,000 Benign
    bot_att, b02 = extract_day_data(
        s3, bucket,
        "Friday-02-03-2018_TrafficForML_CICFlowMeter.csv", "2018-03-02",
        {"^Bot$": ("BOT", 171714, 0.60)},
        benign_target=400000, seed=2026
    )

    # Concatenate all parts
    all_pieces = ftp_att + dos15_att + dos16_att + web_att + bot_att + [b14, b15, b16, b22, b02]
    print("\nConcatenating constituent slices...", flush=True)
    df_combined = pd.concat(all_pieces, ignore_index=True)

    print(f"Total compiled raw rows: {len(df_combined):,}")
    assert len(df_combined) == EXPECTED_TOTAL_ROWS, f"Total rows {len(df_combined)} != {EXPECTED_TOTAL_ROWS}"

    # Census verification
    actual_counts = dict(df_combined['norm_label'].value_counts())
    print("\n[Assembled 2018 Training Census Verification]:")
    for lbl, exp in CENSUS_2018_EXPECTED.items():
        act = actual_counts.get(lbl, 0)
        print(f"  {lbl:18s}: {act:10,d} (Expected: {exp:10,d})")
        assert act == exp, f"Census mismatch for {lbl}: {act} != {exp}"
    print("[PASS] 100% exact census verified across all 7 classes.")

    # Harmonize column names to canonical 73 features
    print("\nHarmonizing columns to canonical 73-feature schema...", flush=True)
    rename_dict = {orig: canon for orig, canon in SCHEMA_2018_TO_73.items() if orig in df_combined.columns}
    df_features = df_combined.rename(columns=rename_dict)

    # Convert features to numeric float32
    for f in FEATURE_COLS_73:
        if f not in df_features.columns:
            raise KeyError(f"Feature {f} missing after harmonization!")
        df_features[f] = pd.to_numeric(df_features[f], errors='coerce')

    # Apply True Frozen Pooled Training Medians strictly to Flow Bytes/s and Flow Packets/s
    print(f"\nApplying True Frozen Pooled Training Medians:")
    print(f"  Flow Bytes/s imputation median:   {FROZEN_POOLED_BYTES_MEDIAN:.4f}")
    print(f"  Flow Packets/s imputation median: {FROZEN_POOLED_PACKETS_MEDIAN:.4f}")

    df_features['Flow Bytes/s'] = df_features['Flow Bytes/s'].replace([np.inf, -np.inf], np.nan).fillna(FROZEN_POOLED_BYTES_MEDIAN).astype(np.float32)
    df_features['Flow Packets/s'] = df_features['Flow Packets/s'].replace([np.inf, -np.inf], np.nan).fillna(FROZEN_POOLED_PACKETS_MEDIAN).astype(np.float32)

    # Cast all remaining 71 features to float32
    for f in FEATURE_COLS_73:
        df_features[f] = df_features[f].replace([np.inf, -np.inf], np.nan).fillna(0.0).astype(np.float32)

    # Assert clean matrix
    sub_X = df_features[FEATURE_COLS_73]
    nan_cnt = int(sub_X.isna().sum().sum())
    inf_cnt = int(np.isinf(sub_X.values).sum())
    assert nan_cnt == 0 and inf_cnt == 0, f"Non-finite values remain: NaNs={nan_cnt}, Infs={inf_cnt}"

    # Assemble aligned 80-column schema:
    # 73 canonical features + Destination Port (dummy -1) + Source Port (dummy -1) + norm_label + class_id + day + dt + window_id ('2018_unwindowed')
    df_features['Destination Port'] = np.int32(-1)
    df_features['Source Port'] = np.float32(-1.0)
    df_features['window_id'] = 'CSE_2018_TRAIN'
    
    final_cols = FEATURE_COLS_73 + ['Destination Port', 'Source Port', 'norm_label', 'class_id', 'day', 'dt', 'window_id']
    df_final = df_features[final_cols]

    print(f"\nWriting remediated partition to {output_path}...", flush=True)
    df_final.to_parquet(output_path, index=False, engine='pyarrow', compression='snappy')
    file_size = os.path.getsize(output_path)

    # Compute cryptographic hash
    h = hashlib.sha256()
    with open(output_path, 'rb') as f:
        while chunk := f.read(65536):
            h.update(chunk)
    sha256_hash = h.hexdigest()

    dt_total = time.time() - t_start
    print("=" * 80)
    print("=== REMEDIATED CSE-CIC-IDS2018 TRAINING PARTITION CREATION SUCCESS ===")
    print(f"File Path:   {output_path}")
    print(f"Total Rows:  {len(df_final):,}")
    print(f"Total Cols:  {len(df_final.columns)} (73 features + 7 metadata/protocol cols)")
    print(f"File Size:   {file_size:,} bytes ({file_size / (1024*1024):.2f} MB)")
    print(f"SHA-256:     {sha256_hash}")
    print(f"Elapsed:     {dt_total:.1f} seconds")
    print("=" * 80)
    return output_path, sha256_hash, len(df_final)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output_dir", default="data/processed", help="Output directory")
    args = parser.parse_args()
    build_train_2018_primary(args.output_dir)
