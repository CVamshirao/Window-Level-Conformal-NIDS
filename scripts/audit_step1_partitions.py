import os
import sys
import json
import hashlib
import time
import numpy as np
import pandas as pd
import lightgbm as lgb
import xgboost as xgb
import joblib
from sklearn.metrics import confusion_matrix, classification_report, log_loss, f1_score, precision_score, recall_score, accuracy_score

print("="*80)
print("AUDIT: PARTITIONS, LABELS, AND FEATURES")
print("="*80)

with open("data/processed/partition_metadata.json", "r", encoding="utf-8") as f:
    part_meta = json.load(f)

feature_cols = part_meta["feature_cols"]
primary_classes = part_meta["primary_classes"] # dict of label: id (7 classes)
a7h_classes = part_meta["a7h_classes"] # dict of label: id (8 classes)
class_names_7 = [k for k, v in sorted(primary_classes.items(), key=lambda x: x[1])]
class_names_8 = [k for k, v in sorted(a7h_classes.items(), key=lambda x: x[1])]

print(f"Number of feature columns: {len(feature_cols)}")
print(f"Primary classes (7): {primary_classes}")
print(f"A7H classes (8): {a7h_classes}")

# Load Train primary
df_train_prim = pd.read_parquet("data/processed/train_primary.parquet")
print(f"\nTrain Primary shape: {df_train_prim.shape}")
print("Train Primary norm_label counts:")
print(df_train_prim["norm_label"].value_counts())
print("\nTrain Primary class_id counts:")
print(df_train_prim["class_id"].value_counts().sort_index())

# Load Train A7H
df_train_a7h = pd.read_parquet("data/processed/train_a7h.parquet")
print(f"\nTrain A7-H shape: {df_train_a7h.shape}")
print("Train A7-H norm_label counts:")
print(df_train_a7h["norm_label"].value_counts())
print("\nTrain A7-H class_id counts:")
print(df_train_a7h["class_id"].value_counts().sort_index())

# Load Validation
df_val = pd.read_parquet("data/processed/val.parquet")
print(f"\nValidation shape: {df_val.shape}")
print("Validation norm_label counts:")
print(df_val["norm_label"].value_counts())
print("\nValidation class_id counts (all):")
print(df_val["class_id"].value_counts().sort_index())

val_mask_7 = df_val["class_id"] >= 0
print(f"Validation rows with class_id >= 0: {val_mask_7.sum():,}")
print("Validation norm_label counts (class_id >= 0):")
print(df_val.loc[val_mask_7, "norm_label"].value_counts())

# Load Test
df_test = pd.read_parquet("data/processed/test.parquet")
print(f"\nTest shape: {df_test.shape}")
print("Test norm_label counts:")
print(df_test["norm_label"].value_counts())
test_mask_7 = df_test["class_id"] >= 0
print(f"Test rows with class_id >= 0: {test_mask_7.sum():,}")

# Load Holdout
df_holdout = pd.read_parquet("data/processed/holdout.parquet")
print(f"\nHoldout shape: {df_holdout.shape}")
print("Holdout norm_label counts:")
print(df_holdout["norm_label"].value_counts())

print("\n" + "="*80)
print("AUDIT: LEAKAGE AND FEATURE SEPARATION")
print("="*80)
# Check if any label or identifier column was in feature_cols
forbidden = ["Label", "norm_label", "class_id", "Flow ID", "Source IP", "Destination IP", "Timestamp", "dt", "day", "window_id", "role"]
leaked_cols = [c for c in feature_cols if c in forbidden]
print(f"Forbidden columns present in feature_cols: {leaked_cols}")

# Check destination port presence in primary vs C5
print(f"Is 'Destination Port' in feature_cols (primary 74 features)? {'Destination Port' in feature_cols}")

print("\n" + "="*80)
print("AUDIT: TIMESTAMPS AND SPLIT BOUNDARIES")
print("="*80)
print(f"Train Primary date range: {df_train_prim['dt'].min()} to {df_train_prim['dt'].max()}")
print(f"Validation date range: {df_val['dt'].min()} to {df_val['dt'].max()}")
print(f"Test date range: {df_test['dt'].min()} to {df_test['dt'].max()}")
