#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Robust Feature Scaler Preparation Pipeline for Phase 3 S-BTW-PCO
File: scripts/prepare_phase3_robust_scaler.py
Author: Antigravity AI / M.Tech Dissertation Benchmark
Governance: Strict Training-Only Fitting / Firewall Protected / Solution B

This script:
1. Loads strictly train_p3_subset.parquet (494,500 rows).
2. Computes median and IQR (Q75 - Q25) for each of the 73 canonical flow features.
3. Formats robust normalization parameters with clip bounds [-5.0, 5.0] and epsilon 1e-6.
4. Serializes parameters to configs/phase_3/phase3_feature_scalers.json.
5. Computes SHA-256 checksum and saves configs/phase_3/phase3_scaler_manifest.json.
6. Loads val_p3_subset.parquet (97,400 rows) and validates transformation WITHOUT refitting.
"""

import os
import sys
import json
import time
import hashlib
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

DATA_DIR = "data/processed/phase3"
CONFIG_DIR = "configs/phase_3"
SCHEMA_PATH = "deliverables/phase_2/manifests/PHASE_2_FINAL_FEATURE_SCHEMA.csv"

P_TRAIN = os.path.join(DATA_DIR, "train_p3_subset.parquet")
P_VAL = os.path.join(DATA_DIR, "val_p3_subset.parquet")
OUT_SCALER = os.path.join(CONFIG_DIR, "phase3_feature_scalers.json")
OUT_MANIFEST = os.path.join(CONFIG_DIR, "phase3_scaler_manifest.json")

EPSILON = 1e-6
CLIP_MIN = -5.0
CLIP_MAX = 5.0


def compute_file_sha256(filepath):
    """Computes SHA-256 checksum of an entire disk file."""
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def main():
    print("=" * 80)
    print("=== PHASE 3 ROBUST FEATURE SCALER PREPARATION PIPELINE ===")
    print("=" * 80)
    
    assert os.path.exists(P_TRAIN), f"Missing {P_TRAIN}"
    assert os.path.exists(P_VAL), f"Missing {P_VAL}"
    assert os.path.exists(SCHEMA_PATH), f"Missing {SCHEMA_PATH}"
    os.makedirs(CONFIG_DIR, exist_ok=True)
    
    # 1. Load canonical 73 features
    df_schema = pd.read_csv(SCHEMA_PATH)
    canonical_features = df_schema['canonical_feature_name'].tolist()
    print(f"Loaded {len(canonical_features)} canonical features from {SCHEMA_PATH}")
    
    # 2. Ingest ONLY training partition
    print(f"\n[Step 1/4] Ingesting strictly Phase 3 Training Partition ({P_TRAIN})...")
    train_sha256 = compute_file_sha256(P_TRAIN)
    df_train = pq.read_table(P_TRAIN).to_pandas()
    n_train = len(df_train)
    print(f"  Training rows: {n_train:,} | SHA-256: {train_sha256}")
    assert n_train == 494500, f"Expected 494,500 training rows, got {n_train}"
    
    # Verify canonical feature alignment
    assert [c for c in df_train.columns if c in canonical_features] == canonical_features, "Feature order mismatch!"
    
    # 3. Fit Robust Scaler on Training Partition ONLY
    print("\n[Step 2/4] Fitting Robust Scaler parameters (Median / IQR) on Training Data ONLY...")
    scaler_dict = {
        "metadata": {
            "creation_timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "source_training_partition": P_TRAIN,
            "source_training_sha256": train_sha256,
            "training_rows_fitted": n_train,
            "feature_count": len(canonical_features),
            "scaling_formula": "clip((x - median) / (iqr + epsilon), -5.0, 5.0)",
            "clip_min": CLIP_MIN,
            "clip_max": CLIP_MAX,
            "epsilon": EPSILON
        },
        "feature_order": canonical_features,
        "features": {}
    }
    
    zero_iqr_features = []
    
    for f in canonical_features:
        col_data = df_train[f].to_numpy(dtype='float64')
        med = float(np.median(col_data))
        q25 = float(np.percentile(col_data, 25))
        q75 = float(np.percentile(col_data, 75))
        iqr = float(q75 - q25)
        
        # Effective scale denominator with stabilizer
        if iqr < EPSILON:
            scale = EPSILON
            zero_iqr_features.append(f)
        else:
            scale = iqr
            
        scaler_dict["features"][f] = {
            "median": med,
            "q25": q25,
            "q75": q75,
            "iqr": iqr,
            "scale": scale,
            "min": float(np.min(col_data)),
            "max": float(np.max(col_data)),
            "mean": float(np.mean(col_data)),
            "std": float(np.std(col_data))
        }
        
    print(f"  Fitted parameters for all {len(canonical_features)} features.")
    print(f"  Zero/Near-Zero IQR features (scale floored at epsilon={EPSILON}): {len(zero_iqr_features)}")
    if zero_iqr_features:
        print(f"    Features with IQR=0: {zero_iqr_features[:5]}... (total {len(zero_iqr_features)})")
        
    # 4. Serialize Scaler Parameters to JSON
    print(f"\n[Step 3/4] Serializing Scaler Parameters to {OUT_SCALER}...")
    with open(OUT_SCALER, "w") as f:
        json.dump(scaler_dict, f, indent=2)
    scaler_sha256 = compute_file_sha256(OUT_SCALER)
    print(f"  Saved {OUT_SCALER} ({os.path.getsize(OUT_SCALER)/1024:.1f} KB)")
    print(f"  Scaler File SHA-256: {scaler_sha256}")
    
    manifest_dict = {
        "creation_timestamp": scaler_dict["metadata"]["creation_timestamp"],
        "scaler_file": OUT_SCALER,
        "scaler_sha256": scaler_sha256,
        "training_partition": {
            "path": P_TRAIN,
            "sha256": train_sha256,
            "rows": n_train
        },
        "parameters": {
            "feature_count": len(canonical_features),
            "clip_range": [CLIP_MIN, CLIP_MAX],
            "epsilon": EPSILON,
            "zero_iqr_count": len(zero_iqr_features)
        }
    }
    with open(OUT_MANIFEST, "w") as f:
        json.dump(manifest_dict, f, indent=2)
    manifest_sha256 = compute_file_sha256(OUT_MANIFEST)
    print(f"  Saved {OUT_MANIFEST}")
    print(f"  Manifest SHA-256: {manifest_sha256}")
    
    # 5. Transform Validation Data WITHOUT Refitting
    print(f"\n[Step 4/4] Validating Transformation on Validation Partition ({P_VAL}) WITHOUT Refitting...")
    val_sha256 = compute_file_sha256(P_VAL)
    df_val = pq.read_table(P_VAL).to_pandas()
    n_val = len(df_val)
    print(f"  Validation rows: {n_val:,} | SHA-256: {val_sha256}")
    assert n_val == 97400, f"Expected 97,400 validation rows, got {n_val}"
    
    # Load parameters back from JSON to ensure 100% decoupling from in-memory objects
    with open(OUT_SCALER, "r") as f:
        loaded_scaler = json.load(f)
        
    medians = np.array([loaded_scaler["features"][f]["median"] for f in canonical_features], dtype='float32')
    scales = np.array([loaded_scaler["features"][f]["scale"] for f in canonical_features], dtype='float32')
    
    # Transform Training
    train_raw = df_train[canonical_features].to_numpy(dtype='float32')
    train_scaled = np.clip((train_raw - medians) / scales, CLIP_MIN, CLIP_MAX)
    assert train_scaled.shape == (n_train, 73)
    assert not np.isnan(train_scaled).any(), "NaN detected in scaled training data!"
    assert not np.isinf(train_scaled).any(), "Inf detected in scaled training data!"
    print(f"  Transformed Training data shape: {train_scaled.shape}")
    print(f"  Training scaled range: [{train_scaled.min():.4f}, {train_scaled.max():.4f}] | Mean: {train_scaled.mean():.4f} | Std: {train_scaled.std():.4f}")
    
    # Transform Validation
    val_raw = df_val[canonical_features].to_numpy(dtype='float32')
    val_scaled = np.clip((val_raw - medians) / scales, CLIP_MIN, CLIP_MAX)
    assert val_scaled.shape == (n_val, 73)
    assert not np.isnan(val_scaled).any(), "NaN detected in scaled validation data!"
    assert not np.isinf(val_scaled).any(), "Inf detected in scaled validation data!"
    print(f"  Transformed Validation data shape: {val_scaled.shape}")
    print(f"  Validation scaled range: [{val_scaled.min():.4f}, {val_scaled.max():.4f}] | Mean: {val_scaled.mean():.4f} | Std: {val_scaled.std():.4f}")
    
    print("\n" + "=" * 80)
    print("=== ROBUST FEATURE SCALER SUCCESSFULLY FITTED AND VERIFIED ===")
    print("=== SCALER IS 100% FROZEN AND READY FOR GPU PROJECTOR TRAINING ===")
    print("=" * 80)


if __name__ == "__main__":
    main()

