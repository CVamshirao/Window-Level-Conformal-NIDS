() => {
  const nb = window.colab?.global?.notebook;
  const cellObj = nb.idToCellMap.get('fWbPR_9WFt02');
  
  const code = `
import os, sys, time, io, hashlib, gc
import numpy as np
import pandas as pd
import boto3
from botocore import UNSIGNED
from botocore.client import Config

print("=" * 80)
print("=== STAGE 1: MATERIALIZING test_2018_afternoon.parquet ===")
print("=" * 80)

OUTPUT_DIR = '/content/drive/MyDrive/Dissertation_Phase2/data/processed'
OUTPUT_PATH = os.path.join(OUTPUT_DIR, 'test_2018_afternoon.parquet')
os.makedirs(OUTPUT_DIR, exist_ok=True)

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

SCHEMA_2018_TO_73 = {
    'Protocol': 'Protocol', 'Flow Duration': 'Flow Duration',
    'Tot Fwd Pkts': 'Total Fwd Packets', 'Tot Bwd Pkts': 'Total Backward Packets',
    'TotLen Fwd Pkts': 'Total Length of Fwd Packets', 'TotLen Bwd Pkts': 'Total Length of Bwd Packets',
    'Fwd Pkt Len Max': 'Fwd Packet Length Max', 'Fwd Pkt Len Min': 'Fwd Packet Length Min',
    'Fwd Pkt Len Mean': 'Fwd Packet Length Mean', 'Fwd Pkt Len Std': 'Fwd Packet Length Std',
    'Bwd Pkt Len Max': 'Bwd Packet Length Max', 'Bwd Pkt Len Min': 'Bwd Packet Length Min',
    'Bwd Pkt Len Mean': 'Bwd Packet Length Mean', 'Bwd Pkt Len Std': 'Bwd Packet Length Std',
    'Flow Byts/s': 'Flow Bytes/s', 'Flow Pkts/s': 'Flow Packets/s',
    'Flow IAT Mean': 'Flow IAT Mean', 'Flow IAT Std': 'Flow IAT Std',
    'Flow IAT Max': 'Flow IAT Max', 'Flow IAT Min': 'Flow IAT Min',
    'Fwd IAT Tot': 'Fwd IAT Total', 'Fwd IAT Mean': 'Fwd IAT Mean',
    'Fwd IAT Std': 'Fwd IAT Std', 'Fwd IAT Max': 'Fwd IAT Max',
    'Fwd IAT Min': 'Fwd IAT Min', 'Bwd IAT Tot': 'Bwd IAT Total',
    'Bwd IAT Mean': 'Bwd IAT Mean', 'Bwd IAT Std': 'Bwd IAT Std',
    'Bwd IAT Max': 'Bwd IAT Max', 'Bwd IAT Min': 'Bwd IAT Min',
    'Fwd PSH Flags': 'Fwd PSH Flags', 'Fwd Header Len': 'Fwd Header Length',
    'Bwd Header Len': 'Bwd Header Length', 'Fwd Pkts/s': 'Fwd Packets/s',
    'Bwd Pkts/s': 'Bwd Packets/s', 'Pkt Len Min': 'Min Packet Length',
    'Pkt Len Max': 'Max Packet Length', 'Pkt Len Mean': 'Packet Length Mean',
    'Pkt Len Std': 'Packet Length Std', 'Pkt Len Var': 'Packet Length Variance',
    'FIN Flag Cnt': 'FIN Flag Count', 'SYN Flag Cnt': 'SYN Flag Count',
    'RST Flag Cnt': 'RST Flag Count', 'PSH Flag Cnt': 'PSH Flag Count',
    'ACK Flag Cnt': 'ACK Flag Count', 'URG Flag Cnt': 'URG Flag Count',
    'ECE Flag Cnt': 'ECE Flag Count', 'Down/Up Ratio': 'Down/Up Ratio',
    'Pkt Size Avg': 'Average Packet Size', 'Fwd Seg Size Avg': 'Avg Fwd Segment Size',
    'Bwd Seg Size Avg': 'Avg Bwd Segment Size', 'Fwd Byts/b Avg': 'Fwd Avg Bytes/Bulk',
    'Fwd Pkts/b Avg': 'Fwd Avg Packets/Bulk', 'Fwd Blk Rate Avg': 'Fwd Avg Bulk Rate',
    'Bwd Byts/b Avg': 'Bwd Avg Bytes/Bulk', 'Bwd Pkts/b Avg': 'Bwd Avg Packets/Bulk',
    'Bwd Blk Rate Avg': 'Bwd Avg Bulk Rate', 'Subflow Fwd Pkts': 'Subflow Fwd Packets',
    'Subflow Fwd Byts': 'Subflow Fwd Bytes', 'Subflow Bwd Pkts': 'Subflow Bwd Packets',
    'Subflow Bwd Byts': 'Subflow Bwd Bytes', 'Init Fwd Win Byts': 'Init_Win_bytes_forward',
    'Init Bwd Win Byts': 'Init_Win_bytes_backward', 'Fwd Act Data Pkts': 'act_data_pkt_fwd',
    'Fwd Seg Size Min': 'min_seg_size_forward', 'Active Mean': 'Active Mean',
    'Active Std': 'Active Std', 'Active Max': 'Active Max', 'Active Min': 'Active Min',
    'Idle Mean': 'Idle Mean', 'Idle Std': 'Idle Std', 'Idle Max': 'Idle Max', 'Idle Min': 'Idle Min'
}

CLASS_LABELS = ['BENIGN', 'FTP-BRUTE', 'DOS-SLOWLORIS', 'DOS-SLOWHTTPTEST', 'DOS-GOLDENEYE', 'WEB', 'BOT']
LABEL_TO_ID = {name: i for i, name in enumerate(CLASS_LABELS)}
FROZEN_POOLED_BYTES_MEDIAN = np.float32(556.7935)
FROZEN_POOLED_PACKETS_MEDIAN = np.float32(80.9516)

s3 = boto3.client('s3', region_name='ca-central-1', config=Config(signature_version=UNSIGNED))
bucket = 'cse-cic-ids2018'

# Day configurations for test extraction:
# (filename, date_str, attack_specs, benign_target)
# Attack specs: {regex_pattern: (canonical_label, train_skip, test_target)}
DAY_CONFIGS = [
    (
        "Wednesday-14-02-2018_TrafficForML_CICFlowMeter.csv", "2018-02-14",
        {"FTP-BruteForce": ("FTP-BRUTE", 116016, 52208)},
        27585
    ),
    (
        "Thursday-15-02-2018_TrafficForML_CICFlowMeter.csv", "2018-02-15",
        {
            "GoldenEye": ("DOS-GOLDENEYE", 24905, 11207),
            "Slowloris": ("DOS-SLOWLORIS", 6594, 2967)
        },
        27585
    ),
    (
        "Friday-16-02-2018_TrafficForML_CICFlowMeter.csv", "2018-02-16",
        {"SlowHTTPTest": ("DOS-SLOWHTTPTEST", 83934, 37770)},
        27585
    ),
    (
        "Friday-23-02-2018_TrafficForML_CICFlowMeter.csv", "2018-02-23",
        {"Brute Force -Web|Brute Force -XSS|SQL Injection": ("WEB", 0, 566)},
        27585
    ),
    (
        "Friday-02-03-2018_TrafficForML_CICFlowMeter.csv", "2018-03-02",
        {"^Bot$": ("BOT", 171714, 77272)},
        27586
    )
]

extracted_test_slices = []
total_t0 = time.time()

for fname, date_str, attack_specs, b_target in DAY_CONFIGS:
    key = f"Processed Traffic Data for ML Algorithms/{fname}"
    print(f"\
>>> Processing {fname} ({date_str}) <<<", flush=True)
    t_day = time.time()
    
    resp = s3.get_object(Bucket=bucket, Key=key)
    body = resp['Body']
    chunk_bytes = 64 * 1024 * 1024
    leftover = ""
    header = None
    stream_row_offset = 0
    
    att_chunks = {canon: [] for canon, _, _ in attack_specs.values()}
    ben_chunks = []
    
    while True:
        data = body.read(chunk_bytes)
        if not data:
            break
        text = leftover + data.decode('utf-8', errors='ignore')
        lines = text.split('\
')
        leftover = lines[-1]
        chunk_lines = lines[:-1]
        if not chunk_lines:
            continue
        if header is None:
            header = chunk_lines[0].strip()
            csv_text = '\
'.join(chunk_lines)
        else:
            csv_text = header + '\
' + '\
'.join(chunk_lines)
        
        df_c = pd.read_csv(io.StringIO(csv_text), low_memory=False)
        df_c.columns = [c.strip() for c in df_c.columns]
        if 'Label' in df_c.columns:
            df_c = df_c[(df_c['Label'] != 'Label') & (df_c['Timestamp'] != 'Timestamp')]
        n_rows = len(df_c)
        if n_rows == 0:
            continue
        df_c['stream_idx'] = np.arange(stream_row_offset, stream_row_offset + n_rows)
        stream_row_offset += n_rows
        
        # Check attacks
        for pattern, (canon, _, _) in attack_specs.items():
            sub = df_c[df_c['Label'].astype(str).str.contains(pattern, case=False, na=False)].copy()
            if not sub.empty:
                sub['parsed_ts'] = pd.to_datetime(sub['Timestamp'], format='%d/%m/%Y %H:%M:%S', errors='raise')
                att_chunks[canon].append(sub)
        
        # Check benign
        b_sub = df_c[df_c['Label'].astype(str).str.upper() == 'BENIGN'].copy()
        if not b_sub.empty:
            b_sub['parsed_ts'] = pd.to_datetime(b_sub['Timestamp'], format='%d/%m/%Y %H:%M:%S', errors='raise')
            ben_chunks.append(b_sub)
    
    # 1. Process attacks
    for pattern, (canon, train_skip, test_count) in attack_specs.items():
        all_att = pd.concat(att_chunks[canon], ignore_index=True)
        all_att_sorted = all_att.sort_values(by=['parsed_ts', 'stream_idx']).reset_index(drop=True)
        print(f"  [{canon}] Total flows observed: {len(all_att_sorted):,}")
        
        test_slice = all_att_sorted.iloc[train_skip : train_skip + test_count].copy()
        assert len(test_slice) == test_count, f"Extracted {len(test_slice)} != {test_count} for {canon}"
        
        if train_skip > 0:
            train_slice = all_att_sorted.iloc[:train_skip]
            assert test_slice['parsed_ts'].min() >= train_slice['parsed_ts'].max(), f"Boundary breach on {canon}"
        
        test_slice['norm_label'] = canon
        test_slice['class_id'] = LABEL_TO_ID[canon]
        test_slice['day'] = date_str
        test_slice['dt'] = test_slice['parsed_ts']
        print(f"  [{canon} TEST SLICE] Exactly {len(test_slice):,} flows ({test_slice['dt'].min()} to {test_slice['dt'].max()})")
        extracted_test_slices.append(test_slice)
    
    # 2. Process benign
    all_ben = pd.concat(ben_chunks, ignore_index=True)
    all_ben_sorted = all_ben.sort_values(by=['parsed_ts', 'stream_idx']).reset_index(drop=True)
    N_D = len(all_ben_sorted)
    print(f"  [BENIGN] Total observed flows: {N_D:,}")
    
    k_real = N_D / b_target
    offset = 2026 % int(k_real)
    indices = np.floor(offset + np.arange(b_target) * k_real).astype(int)
    assert len(indices) == b_target and indices[-1] < N_D
    
    test_ben = all_ben_sorted.iloc[indices].copy().reset_index(drop=True)
    test_ben['norm_label'] = 'BENIGN'
    test_ben['class_id'] = LABEL_TO_ID['BENIGN']
    test_ben['day'] = date_str
    test_ben['dt'] = test_ben['parsed_ts']
    print(f"  [BENIGN TEST SLICE] Exactly {len(test_ben):,} flows (interval {k_real:.2f}, offset {offset})")
    extracted_test_slices.append(test_ben)
    
    print(f"  Completed {fname} in {time.time() - t_day:.1f}s", flush=True)

# Combine all slices
print("\
Combining all extracted test slices...", flush=True)
df_afternoon = pd.concat(extracted_test_slices, ignore_index=True)
print(f"Total rows in combined afternoon test: {len(df_afternoon):,}")
assert len(df_afternoon) == 319916, f"Expected 319,916, got {len(df_afternoon)}"

print("\
[Per-Class Flow Counts]:")
counts = df_afternoon['norm_label'].value_counts()
print(counts)
assert counts['BENIGN'] == 137926
assert counts['BOT'] == 77272
assert counts['FTP-BRUTE'] == 52208
assert counts['DOS-SLOWHTTPTEST'] == 37770
assert counts['DOS-GOLDENEYE'] == 11207
assert counts['DOS-SLOWLORIS'] == 2967
assert counts['WEB'] == 566

# Column harmonization and feature transformation
print("\
Harmonizing columns to canonical 73 features...", flush=True)
rename_dict = {orig: canon for orig, canon in SCHEMA_2018_TO_73.items() if orig in df_afternoon.columns}
df_feat = df_afternoon.rename(columns=rename_dict)

for f in FEATURE_COLS_73:
    if f not in df_feat.columns:
        raise KeyError(f"Feature {f} missing!")
    df_feat[f] = pd.to_numeric(df_feat[f], errors='coerce')

# Apply Frozen Pooled Training Medians
print("Applying frozen pooled training medians...")
df_feat['Flow Bytes/s'] = df_feat['Flow Bytes/s'].replace([np.inf, -np.inf], np.nan).fillna(FROZEN_POOLED_BYTES_MEDIAN).astype(np.float32)
df_feat['Flow Packets/s'] = df_feat['Flow Packets/s'].replace([np.inf, -np.inf], np.nan).fillna(FROZEN_POOLED_PACKETS_MEDIAN).astype(np.float32)

for f in FEATURE_COLS_73:
    df_feat[f] = df_feat[f].replace([np.inf, -np.inf], np.nan).fillna(0.0).astype(np.float32)

sub_X = df_feat[FEATURE_COLS_73]
assert sub_X.isna().sum().sum() == 0, "NaNs detected in feature matrix!"
assert np.isinf(sub_X.values).sum() == 0, "Infs detected in feature matrix!"

# Add metadata columns
df_feat['Destination Port'] = np.int32(-1)
df_feat['Source Port'] = np.float32(-1.0)
df_feat['window_id'] = 'CSE_2018_AFTERNOON_TEST'

final_cols = FEATURE_COLS_73 + ['Destination Port', 'Source Port', 'norm_label', 'class_id', 'day', 'dt', 'window_id']
df_out = df_feat[final_cols]

print(f"Saving to {OUTPUT_PATH}...", flush=True)
df_out.to_parquet(OUTPUT_PATH, index=False, engine='pyarrow', compression='snappy')

file_sz = os.path.getsize(OUTPUT_PATH)
h = hashlib.sha256()
with open(OUTPUT_PATH, 'rb') as f:
    while chunk := f.read(65536):
        h.update(chunk)
sha256 = h.hexdigest()

print("=" * 80)
print("=== SUCCESS: test_2018_afternoon.parquet MATERIALIZED ===")
print(f"Path:      {OUTPUT_PATH}")
print(f"Rows:      {len(df_out):,}")
print(f"Columns:   {len(df_out.columns)}")
print(f"Size:      {file_sz:,} bytes ({file_sz / (1024*1024):.2f} MB)")
print(f"SHA-256:   {sha256}")
print(f"Total time: {time.time() - total_t0:.1f}s")
print("=" * 80)
`;
  cellObj.setText(code.trim());
  cellObj.manualExecute();
  return { status: 'executed' };
}