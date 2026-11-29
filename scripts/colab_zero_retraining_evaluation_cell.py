"""
Phase 2 Combined: Zero-Retraining Inference & Final Evaluation Suite
Script: scripts/colab_zero_retraining_evaluation_cell.py
"""

import os
import sys
import time
import io
import json
import hashlib
import numpy as np
import pandas as pd
import lightgbm as lgb
import xgboost as xgb
import joblib
from sklearn.metrics import precision_recall_fscore_support, accuracy_score, balanced_accuracy_score
import boto3
from botocore import UNSIGNED
from botocore.client import Config

sys.stdout.reconfigure(line_buffering=True)

# ---------------------------------------------------------
# CONSTANTS & SCHEMAS
# ---------------------------------------------------------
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
    'Active Std': 'Active Std', 'Active Max': 'Active Max',
    'Active Min': 'Active Min', 'Idle Mean': 'Idle Mean',
    'Idle Std': 'Idle Std', 'Idle Max': 'Idle Max', 'Idle Min': 'Idle Min'
}

CLASS_LABELS = ['BENIGN', 'FTP-BRUTE', 'DOS-SLOWLORIS', 'DOS-SLOWHTTPTEST', 'DOS-GOLDENEYE', 'WEB', 'BOT']
LABEL_TO_ID = {name: i for i, name in enumerate(CLASS_LABELS)}

FROZEN_POOLED_BYTES_MEDIAN = 556.7935
FROZEN_POOLED_PACKETS_MEDIAN = 80.9516

S3_BUCKET = 'cse-cic-ids2018'
S3_PREFIX = 'Processed Traffic Data for ML Algorithms/'

def get_s3_client():
    return boto3.client('s3', region_name='ca-central-1', config=Config(signature_version=UNSIGNED))

def calculate_sha256(filepath):
    h = hashlib.sha256()
    with open(filepath, 'rb') as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def rectify_and_impute_dataframe(df_raw, label_col='Label', norm_label='BENIGN', class_id=0):
    """Align raw CSV columns to 73 canonical features, impute, and float32 convert."""
    rename_dict = {orig: canon for orig, canon in SCHEMA_2018_TO_73.items() if orig in df_raw.columns}
    df_feat = df_raw.rename(columns=rename_dict)
    
    # Ensure all 73 features present
    for f in FEATURE_COLS_73:
        if f not in df_feat.columns:
            df_feat[f] = 0.0
        else:
            df_feat[f] = pd.to_numeric(df_feat[f], errors='coerce')
            
    # Apply frozen pooled medians
    df_feat['Flow Bytes/s'] = df_feat['Flow Bytes/s'].replace([np.inf, -np.inf], np.nan).fillna(FROZEN_POOLED_BYTES_MEDIAN).astype(np.float32)
    df_feat['Flow Packets/s'] = df_feat['Flow Packets/s'].replace([np.inf, -np.inf], np.nan).fillna(FROZEN_POOLED_PACKETS_MEDIAN).astype(np.float32)
    
    for f in FEATURE_COLS_73:
        if f not in ['Flow Bytes/s', 'Flow Packets/s']:
            df_feat[f] = df_feat[f].replace([np.inf, -np.inf], np.nan).fillna(0.0).astype(np.float32)
            
    df_clean = df_feat[FEATURE_COLS_73].copy()
    df_clean['norm_label'] = norm_label
    df_clean['class_id'] = np.int32(class_id)
    return df_clean

print("Pre-processing utilities ready.")
