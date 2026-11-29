import json

nb = {
    'cells': [],
    'metadata': {
        'colab': {
            'provenance': [],
            'toc_visible': True
        },
        'kernelspec': {
            'display_name': 'Python 3',
            'name': 'python3'
        },
        'language_info': {
            'name': 'python'
        }
    },
    'nbformat': 4,
    'nbformat_minor': 0
}

def add_md(src):
    nb['cells'].append({
        'cell_type': 'markdown',
        'metadata': {},
        'source': [line + '\n' for line in src.split('\n')]
    })

def add_code(src):
    nb['cells'].append({
        'cell_type': 'code',
        'execution_count': None,
        'metadata': {},
        'outputs': [],
        'source': [line + '\n' for line in src.split('\n')]
    })

# Cell 1: Markdown Title & Scope
add_md("""# AI-NIDS Phase 2: Google Drive Dataset Setup & Ingestion Engine
**Project:** M.Tech Dissertation — Window-Level Conformal Calibration for Flow-Based NIDS  
**Governing Standard:** NIDS Methodology Final v3.2.3 and Clarification Erratum  
**Purpose:** Create and verify the complete Phase 2 processed dataset corpus in Google Drive:
`/content/drive/MyDrive/Dissertation_Phase2/data/processed/`

### Target Partitions:
1. `train_2018_primary.parquet` (2,403,525 rows) — Built directly via high-speed stream from AWS S3 Open Data
2. `train_primary.parquet` (1,062,665 rows) — CIC-IDS2017 canonical training partition
3. `val.parquet` (77,436 raw rows) — CIC-IDS2017 validation partition
4. `cal.parquet` (289,371 rows) — CIC-IDS2017 calibration partition
5. `holdout.parquet` (52,918 rows) — CIC-IDS2017 holdout partition
6. `test.parquet` (992,327 rows) — CIC-IDS2017 test partition
7. `train_a7h.parquet` (1,247,524 rows) — Supplementary DoS-Hulk augmented training partition""")

# Cell 2: Code Step 1 - Mount Drive & Prepare Directory
add_code("""# STEP 1: Mount Google Drive and Initialize Target Directory
import os
import sys

print('=== STEP 1: Google Drive Mount & Directory Initialization ===')
try:
    from google.colab import drive
    drive.mount('/content/drive')
except ImportError:
    print('Running outside Colab; ensuring local directories exist.')

TARGET_DIR = '/content/drive/MyDrive/Dissertation_Phase2/data/processed'
os.makedirs(TARGET_DIR, exist_ok=True)
print(f'Target dataset directory ready: {TARGET_DIR}')
assert os.path.exists(TARGET_DIR), f'Failed to create {TARGET_DIR}'
""")

# Cell 3: Markdown Step 2
add_md("""### STEP 2: Ingest CSE-CIC-IDS2018 from AWS S3 Open Data
This step streams the 5 official CSE-CIC-IDS2018 CSV files from AWS S3 (`s3://cse-cic-ids2018/`), extracts the exact chronological slices for the 6 monitored attack classes and the 2,000,000 clean benign flows (seed=2026), harmonizes the 73 common features (float32), and saves `train_2018_primary.parquet` directly into Google Drive.""")

# Cell 4: Code Step 2
add_code("""# STEP 2: Stream AWS S3 CSE-CIC-IDS2018 and Build train_2018_primary.parquet
!pip install -q boto3 pyarrow

import os
import sys
import time
import io
import hashlib
import numpy as np
import pandas as pd
import boto3
from botocore import UNSIGNED
from botocore.client import Config

TARGET_DIR = '/content/drive/MyDrive/Dissertation_Phase2/data/processed'
output_path = os.path.join(TARGET_DIR, 'train_2018_primary.parquet')

if os.path.exists(output_path):
    print(f'train_2018_primary.parquet already exists at {output_path} ({os.path.getsize(output_path):,} bytes).')
    print('Skipping regeneration. Delete the file if you wish to rebuild it.')
else:
    print('Building train_2018_primary.parquet directly into Google Drive...')
    # Inline streaming builder for Colab
    s3 = boto3.client('s3', region_name='ca-central-1', config=Config(signature_version=UNSIGNED))
    bucket = 'cse-cic-ids2018'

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
        'Protocol': 'Protocol', 'Flow Duration': 'Flow Duration', 'Tot Fwd Pkts': 'Total Fwd Packets',
        'Tot Bwd Pkts': 'Total Backward Packets', 'TotLen Fwd Pkts': 'Total Length of Fwd Packets',
        'TotLen Bwd Pkts': 'Total Length of Bwd Packets', 'Fwd Pkt Len Max': 'Fwd Packet Length Max',
        'Fwd Pkt Len Min': 'Fwd Packet Length Min', 'Fwd Pkt Len Mean': 'Fwd Packet Length Mean',
        'Fwd Pkt Len Std': 'Fwd Packet Length Std', 'Bwd Pkt Len Max': 'Bwd Packet Length Max',
        'Bwd Pkt Len Min': 'Bwd Packet Length Min', 'Bwd Pkt Len Mean': 'Bwd Packet Length Mean',
        'Bwd Pkt Len Std': 'Bwd Packet Length Std', 'Flow Byts/s': 'Flow Bytes/s',
        'Flow Pkts/s': 'Flow Packets/s', 'Flow IAT Mean': 'Flow IAT Mean',
        'Flow IAT Std': 'Flow IAT Std', 'Flow IAT Max': 'Flow IAT Max',
        'Flow IAT Min': 'Flow IAT Min', 'Fwd IAT Tot': 'Fwd IAT Total',
        'Fwd IAT Mean': 'Fwd IAT Mean', 'Fwd IAT Std': 'Fwd IAT Std',
        'Fwd IAT Max': 'Fwd IAT Max', 'Fwd IAT Min': 'Fwd IAT Min',
        'Bwd IAT Tot': 'Bwd IAT Total', 'Bwd IAT Mean': 'Bwd IAT Mean',
        'Bwd IAT Std': 'Bwd IAT Std', 'Bwd IAT Max': 'Bwd IAT Max',
        'Bwd IAT Min': 'Bwd IAT Min', 'Fwd PSH Flags': 'Fwd PSH Flags',
        'Fwd Header Len': 'Fwd Header Length', 'Bwd Header Len': 'Bwd Header Length',
        'Fwd Pkts/s': 'Fwd Packets/s', 'Bwd Pkts/s': 'Bwd Packets/s',
        'Pkt Len Min': 'Min Packet Length', 'Pkt Len Max': 'Max Packet Length',
        'Pkt Len Mean': 'Packet Length Mean', 'Pkt Len Std': 'Packet Length Std',
        'Pkt Len Var': 'Packet Length Variance', 'FIN Flag Cnt': 'FIN Flag Count',
        'SYN Flag Cnt': 'SYN Flag Count', 'RST Flag Cnt': 'RST Flag Count',
        'PSH Flag Cnt': 'PSH Flag Count', 'ACK Flag Cnt': 'ACK Flag Count',
        'URG Flag Cnt': 'URG Flag Count', 'ECE Flag Cnt': 'ECE Flag Count',
        'Down/Up Ratio': 'Down/Up Ratio', 'Pkt Size Avg': 'Average Packet Size',
        'Fwd Seg Size Avg': 'Avg Fwd Segment Size', 'Bwd Seg Size Avg': 'Avg Bwd Segment Size',
        'Fwd Byts/b Avg': 'Fwd Avg Bytes/Bulk', 'Fwd Pkts/b Avg': 'Fwd Avg Packets/Bulk',
        'Fwd Blk Rate Avg': 'Fwd Avg Bulk Rate', 'Bwd Byts/b Avg': 'Bwd Avg Bytes/Bulk',
        'Bwd Pkts/b Avg': 'Bwd Avg Packets/Bulk', 'Bwd Blk Rate Avg': 'Bwd Avg Bulk Rate',
        'Subflow Fwd Pkts': 'Subflow Fwd Packets', 'Subflow Fwd Byts': 'Subflow Fwd Bytes',
        'Subflow Bwd Pkts': 'Subflow Bwd Packets', 'Subflow Bwd Byts': 'Subflow Bwd Bytes',
        'Init Fwd Win Byts': 'Init_Win_bytes_forward', 'Init Bwd Win Byts': 'Init_Win_bytes_backward',
        'Fwd Act Data Pkts': 'act_data_pkt_fwd', 'Fwd Seg Size Min': 'min_seg_size_forward',
        'Active Mean': 'Active Mean', 'Active Std': 'Active Std',
        'Active Max': 'Active Max', 'Active Min': 'Active Min',
        'Idle Mean': 'Idle Mean', 'Idle Std': 'Idle Std',
        'Idle Max': 'Idle Max', 'Idle Min': 'Idle Min'
    }

    def clean_chunk(df_chunk):
        df_chunk.columns = [c.strip() for c in df_chunk.columns]
        if 'Label' in df_chunk.columns:
            df_chunk = df_chunk[df_chunk['Label'] != 'Label']
        cols_to_keep = [c for c in df_chunk.columns if c in SCHEMA_2018_TO_73]
        df_feat = df_chunk[cols_to_keep].rename(columns=SCHEMA_2018_TO_73)
        for col in df_feat.columns:
            df_feat[col] = pd.to_numeric(df_feat[col], errors='coerce')
        df_feat['Label'] = df_chunk['Label'].values
        return df_feat

    def stream_file(filename, attack_specs, benign_target=400000, seed=2026):
        key = f'Processed Traffic Data for ML Algorithms/{filename}'
        print(f'\\nFetching {filename}...', flush=True)
        resp = s3.get_object(Bucket=bucket, Key=key)
        body = resp['Body']
        chunk_bytes = 64 * 1024 * 1024
        leftover = ''
        header = None
        collected_attacks = {canon: [] for canon, _ in attack_specs.values()}
        collected_benign = []

        while True:
            data = body.read(chunk_bytes)
            if not data:
                break
            text = leftover + data.decode('utf-8', errors='ignore')
            lines = text.split('\\n')
            leftover = lines[-1]
            chunk_lines = lines[:-1]
            if not chunk_lines:
                continue
            if header is None:
                header = chunk_lines[0].strip()
                csv_text = '\\n'.join(chunk_lines)
            else:
                csv_text = header + '\\n' + '\\n'.join(chunk_lines)
            df_c = pd.read_csv(io.StringIO(csv_text), low_memory=False)
            df_cl = clean_chunk(df_c)
            if df_cl.empty:
                continue
            for raw_sub, (canon, target_n) in attack_specs.items():
                curr_n = sum(len(c) for c in collected_attacks[canon])
                if curr_n < target_n:
                    needed = target_n - curr_n
                    sub = df_cl[df_cl['Label'].astype(str).str.contains(raw_sub, case=False, na=False)]
                    if not sub.empty:
                        take = sub.iloc[:needed].copy()
                        take['norm_label'] = canon
                        collected_attacks[canon].append(take)
            ben_sub = df_cl[df_cl['Label'].astype(str).str.upper() == 'BENIGN']
            if not ben_sub.empty:
                collected_benign.append(ben_sub)

        final_attacks = []
        for canon, (target_canon, target_n) in [(v[0], v) for v in attack_specs.values()]:
            if collected_attacks[canon]:
                cat = pd.concat(collected_attacks[canon], ignore_index=True)
                print(f'  [Attack] {canon}: {len(cat):,} flows (Target: {target_n:,})')
                assert len(cat) == target_n
                final_attacks.append(cat)
        if collected_benign:
            all_b = pd.concat(collected_benign, ignore_index=True)
            sampled_b = all_b.sample(n=min(len(all_b), benign_target), random_state=seed).copy()
            sampled_b['norm_label'] = 'BENIGN'
            print(f'  [Benign] Sampled {len(sampled_b):,} clean benign flows.')
        else:
            sampled_b = pd.DataFrame()
        return final_attacks, sampled_b

    # 1. 14-Feb: FTP-Brute (116,016)
    ftp_att, b14 = stream_file('Wednesday-14-02-2018_TrafficForML_CICFlowMeter.csv', {'FTP-BruteForce': ('FTP-BRUTE', 116016)})
    # 2. 15-Feb: GoldenEye (24,905) + Slowloris (6,594)
    dos15_att, b15 = stream_file('Thursday-15-02-2018_TrafficForML_CICFlowMeter.csv', {'GoldenEye': ('DOS-GOLDENEYE', 24905), 'Slowloris': ('DOS-SLOWLORIS', 6594)})
    # 3. 16-Feb: SlowHTTPTest (83,934)
    dos16_att, b16 = stream_file('Friday-16-02-2018_TrafficForML_CICFlowMeter.csv', {'SlowHTTPTest': ('DOS-SLOWHTTPTEST', 83934)})
    # 4. 22-Feb: Web (362)
    web_att, b22 = stream_file('Thursday-22-02-2018_TrafficForML_CICFlowMeter.csv', {'Brute Force -Web|Brute Force -XSS|SQL Injection': ('WEB', 362)})
    # 5. 02-Mar: Bot (171,714)
    bot_att, b02 = stream_file('Friday-02-03-2018_TrafficForML_CICFlowMeter.csv', {'Bot': ('BOT', 171714)})

    all_dfs = ftp_att + dos15_att + dos16_att + web_att + bot_att + [b14, b15, b16, b22, b02]
    df_comb = pd.concat(all_dfs, ignore_index=True)
    assert len(df_comb) == 2403525, f'Total rows {len(df_comb)} != 2403525'

    # Impute NaNs and infinities
    df_comb[FEATURE_COLS_73] = df_comb[FEATURE_COLS_73].replace([np.inf, -np.inf], np.nan)
    medians = df_comb[FEATURE_COLS_73].median()
    df_comb[FEATURE_COLS_73] = df_comb[FEATURE_COLS_73].fillna(medians).astype(np.float32)

    df_final = df_comb[FEATURE_COLS_73 + ['norm_label']]
    print(f'Saving {output_path}...')
    df_final.to_parquet(output_path, index=False, engine='pyarrow', compression='snappy')
    print(f'SUCCESS! Built train_2018_primary.parquet ({os.path.getsize(output_path):,} bytes, {len(df_final):,} rows).')
""")

# Cell 5: Markdown Step 3
add_md("""### STEP 3: Complete Dataset Inventory, Hash & Census Verification Gate
Verify all 7 Parquet files in `/content/drive/MyDrive/Dissertation_Phase2/data/processed/`.""")

# Cell 6: Code Step 3
add_code("""# STEP 3: Verification Gate for All 7 Processed Partitions
import os
import hashlib
import numpy as np
import pandas as pd

TARGET_DIR = '/content/drive/MyDrive/Dissertation_Phase2/data/processed'

EXPECTED_FILES = {
    'train_primary.parquet': {
        'expected_rows': 1062665,
        'trusted_sha256': 'a4981b62a7fcb1bf078ab375446f5cf9080ca60794e8874cd546988a925731cc',
        'census': {'BENIGN': 1035835, 'DOS-GOLDENEYE': 8235, 'FTP-BRUTE': 6351, 'DOS-SLOWLORIS': 4633, 'DOS-SLOWHTTPTEST': 4400, 'WEB': 1744, 'BOT': 1467}
    },
    'train_2018_primary.parquet': {
        'expected_rows': 2403525,
        'trusted_sha256': None,
        'census': {'BENIGN': 2000000, 'BOT': 171714, 'FTP-BRUTE': 116016, 'DOS-SLOWHTTPTEST': 83934, 'DOS-GOLDENEYE': 24905, 'DOS-SLOWLORIS': 6594, 'WEB': 362}
    },
    'val.parquet': {
        'expected_rows': 77436,
        'trusted_sha256': '5f501ed63c45393d2290f8c6830c061cb250c013c22e1431b2f74b65fa52da70',
        'census': {'BENIGN': 77359, 'BOT': 70, 'PORTSCAN': 7}
    },
    'cal.parquet': {
        'expected_rows': 289371,
        'trusted_sha256': '5f920409b5e61d0341fe673c3c20497de23f3ee3d849e4517a4d73d9f35f4d0b',
        'census': None
    },
    'holdout.parquet': {
        'expected_rows': 52918,
        'trusted_sha256': 'ec28b12ccfd7534bbae7e8d1c1609b06520a3ec60265855fe1b4e592a2356083',
        'census': None
    },
    'test.parquet': {
        'expected_rows': 992327,
        'trusted_sha256': '5aee6ec59ef29a86c80a11bec254c36024a27824a969e5c520a25a65252c1fb4',
        'census': None
    },
    'train_a7h.parquet': {
        'expected_rows': 1247524,
        'trusted_sha256': 'c91dfb602b063f9aa3fd9482f515abc85223df333ce84eaf98a7aa705869fc2e',
        'census': None
    }
}

print('=' * 85)
print(f'=== AUDITING GOOGLE DRIVE DATASET DIRECTORY: {TARGET_DIR} ===')
print('=' * 85)

all_passed = True
for filename, meta in EXPECTED_FILES.items():
    fp = os.path.join(TARGET_DIR, filename)
    print(f'\\nChecking {filename}...')
    if not os.path.exists(fp):
        print(f'  [MISSING] File not found at: {fp}')
        all_passed = False
        continue
    size_bytes = os.path.getsize(fp)
    h = hashlib.sha256()
    with open(fp, 'rb') as f:
        while chunk := f.read(65536):
            h.update(chunk)
    file_sha = h.hexdigest()
    df = pd.read_parquet(fp)
    n_rows, n_cols = len(df), len(df.columns)
    print(f'  Size: {size_bytes:,} bytes ({size_bytes/(1024*1024):.2f} MB)')
    print(f'  Shape: {n_rows:,} rows, {n_cols} columns')
    print(f'  SHA-256: {file_sha}')
    if n_rows != meta['expected_rows']:
        print(f'  [FAIL] Row count mismatch: observed {n_rows:,} != expected {meta[\"expected_rows\"]:,}')
        all_passed = False
    else:
        print(f'  [PASS] Row count verified: {n_rows:,}')
    if meta['trusted_sha256']:
        if file_sha != meta['trusted_sha256']:
            print(f'  [FAIL] SHA-256 mismatch: {file_sha} != {meta[\"trusted_sha256\"]}')
            all_passed = False
        else:
            print(f'  [PASS] SHA-256 verified matching frozen benchmark.')
    if meta['census']:
        lbl_col = 'norm_label' if 'norm_label' in df.columns else ('Label' if 'Label' in df.columns else None)
        if lbl_col:
            actual_counts = dict(df[lbl_col].value_counts())
            for c_name, exp_n in meta['census'].items():
                act_n = actual_counts.get(c_name, 0)
                if act_n != exp_n:
                    print(f'  [FAIL] Census mismatch for {c_name}: {act_n:,} != {exp_n:,}')
                    all_passed = False
                else:
                    print(f'    Class {c_name:18s}: {act_n:10,d} (PASS)')

print('\\n' + '=' * 85)
if all_passed:
    print('=== ALL 7 DATASETS VERIFIED IN GOOGLE DRIVE: READY FOR STAGE 3 TRAINING ===')
else:
    print('=== VERIFICATION INCOMPLETE: Resolve missing or failing files above ===')
print('=' * 85)
""")

with open('notebooks/Phase2_Dataset_Preparation_Colab.ipynb', 'w', encoding='utf-8') as f:
    json.dump(nb, f, indent=2)

print('Successfully generated notebooks/Phase2_Dataset_Preparation_Colab.ipynb')

