import os
import sys
import json
import hashlib
import zipfile
import time
import numpy as np
import pandas as pd
import lightgbm as lgb
import xgboost as xgb
import joblib
from sklearn.metrics import confusion_matrix, classification_report, log_loss, f1_score, precision_score, recall_score, accuracy_score

def get_file_hash(filepath, algo="sha256"):
    h = hashlib.new(algo)
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

print("="*80)
print("AUDIT SCRIPT: VERIFYING RAW ARCHIVE AND DATASET FILES")
print("="*80)

archive_path = "data/GeneratedLabelledFlows.zip"
if os.path.exists(archive_path):
    size_bytes = os.path.getsize(archive_path)
    md5_hash = get_file_hash(archive_path, "md5")
    sha256_hash = get_file_hash(archive_path, "sha256")
    print(f"Archive: {archive_path}")
    print(f"  Size: {size_bytes:,} bytes ({size_bytes / (1024*1024):.2f} MB)")
    print(f"  MD5: {md5_hash}")
    print(f"  SHA-256: {sha256_hash}")
    with zipfile.ZipFile(archive_path, "r") as z:
        print("  Files inside archive:")
        for zinfo in z.infolist():
            print(f"    - {zinfo.filename}: {zinfo.file_size:,} bytes")
else:
    print(f"ERROR: Archive {archive_path} does not exist!")

print("\n" + "="*80)
print("VERIFYING RAW CSV FILES IN data/raw/")
print("="*80)
raw_files = [
    "Monday-WorkingHours.pcap_ISCX.csv",
    "Tuesday-WorkingHours.pcap_ISCX.csv",
    "Wednesday-workingHours.pcap_ISCX.csv",
    "Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv",
    "Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv",
    "Friday-WorkingHours-Morning.pcap_ISCX.csv",
    "Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv",
    "Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv"
]

total_raw_rows = 0
for rf in raw_files:
    rf_path = os.path.join("data/raw", rf)
    if os.path.exists(rf_path):
        size = os.path.getsize(rf_path)
        sha = get_file_hash(rf_path, "sha256")
        # count lines
        with open(rf_path, "rb") as f:
            lines = sum(1 for _ in f)
        data_rows = lines - 1 # header
        total_raw_rows += data_rows
        print(f"File: {rf}")
        print(f"  Size: {size:,} bytes | Rows: {data_rows:,} | SHA-256: {sha}")
    else:
        print(f"ERROR: {rf_path} missing!")
print(f"Total Raw Data Rows: {total_raw_rows:,}")

