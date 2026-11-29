#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Benign Tail Weighter Preparation for Phase 3 S-BTW-PCO
File: scripts/prepare_phase3_tail_weights.py
Author: Antigravity AI / M.Tech Dissertation Benchmark
Governance: Strict Training-Only Scope / Firewall Protected / Solution B

This script:
1. Loads train_p3_subset.parquet (494,500 rows).
2. Filters strictly benign training flows (400,000 rows).
3. Applies frozen robust scaler parameters (median, scale, clip [-5, 5]).
4. Fits MiniBatchKMeans(n_clusters=10, random_state=2026, batch_size=4096).
5. Computes core distance d_benign(x) = min_k ||x - c_k||_2.
6. Calculates mu_d, sigma_d, and Q_0.90 (90th percentile).
7. Serializes centroids and statistics to configs/phase_3/phase3_tail_weighter.json.
8. Validates sample tail weights on train and val partitions (detached, range [1.0, 5.0]).
"""

import os
import sys
import json
import time
import hashlib
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from sklearn.cluster import MiniBatchKMeans

P_TRAIN = "data/processed/phase3/train_p3_subset.parquet"
P_VAL = "data/processed/phase3/val_p3_subset.parquet"
SCALER_PATH = "configs/phase_3/phase3_feature_scalers.json"
OUT_WEIGHTER = "configs/phase_3/phase3_tail_weighter.json"

K_CLUSTERS = 10
SEED = 2026
GAMMA = 1.25
CLIP_W_MIN = 1.0
CLIP_W_MAX = 5.0


def compute_file_sha256(filepath):
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def main():
    print("=" * 80)
    print("=== PHASE 3 BENIGN TAIL WEIGHTER PREPARATION PIPELINE ===")
    print("=" * 80)
    
    assert os.path.exists(P_TRAIN), f"Missing {P_TRAIN}"
    assert os.path.exists(SCALER_PATH), f"Missing {SCALER_PATH}"
    
    # 1. Load Scaler
    print(f"Loading frozen scaler from {SCALER_PATH}...")
    with open(SCALER_PATH, "r") as f:
        scaler = json.load(f)
    canonical_features = scaler["feature_order"]
    medians = np.array([scaler["features"][f]["median"] for f in canonical_features], dtype='float32')
    scales = np.array([scaler["features"][f]["scale"] for f in canonical_features], dtype='float32')
    
    # 2. Ingest Training Partition
    print(f"Loading training data from {P_TRAIN}...")
    df_train = pq.read_table(P_TRAIN).to_pandas()
    assert len(df_train) == 494500
    
    # Extract benign training flows ONLY
    benign_mask = df_train['norm_label'] == 'BENIGN'
    df_benign = df_train[benign_mask].copy()
    n_benign = len(df_benign)
    print(f"Extracting strictly benign training flows: {n_benign:,} flows.")
    assert n_benign == 400000, f"Expected 400,000 benign flows, got {n_benign}"
    
    # Robust scale benign training features
    print("Applying frozen robust feature scaling to benign flows...")
    X_raw = df_benign[canonical_features].to_numpy(dtype='float32')
    X_scaled = np.clip((X_raw - medians) / scales, -5.0, 5.0)
    
    # 3. Fit K-Means on Benign Training Flows
    print(f"Fitting MiniBatchKMeans (k={K_CLUSTERS}, seed={SEED}) on {n_benign:,} robust vectors...")
    kmeans = MiniBatchKMeans(n_clusters=K_CLUSTERS, random_state=SEED, batch_size=4096, n_init='auto')
    kmeans.fit(X_scaled)
    centroids = kmeans.cluster_centers_  # shape: (10, 73)
    print(f"K-Means fit complete. Centroids shape: {centroids.shape}")
    
    # 4. Compute Core Distances & Tail Statistics
    print("Computing benign core distances d_benign(x)...")
    # For large arrays, compute distance in chunks to preserve memory
    chunk_size = 50000
    d_list = []
    for i in range(0, n_benign, chunk_size):
        chunk = X_scaled[i:i+chunk_size]  # (N, 73)
        # Compute euclidean distance to all 10 centroids: shape (N, 10)
        dists = np.linalg.norm(chunk[:, np.newaxis, :] - centroids[np.newaxis, :, :], axis=2)
        d_min = dists.min(axis=1)  # (N,)
        d_list.append(d_min)
    d_benign = np.concatenate(d_list)
    
    mu_d = float(np.mean(d_benign))
    sigma_d = float(np.std(d_benign))
    q90 = float(np.percentile(d_benign, 90))
    print(f"  Benign Core Distance Statistics on Training Benign:")
    print(f"    mu_d:    {mu_d:.4f}")
    print(f"    sigma_d: {sigma_d:.4f}")
    print(f"    Q_0.90:  {q90:.4f}")
    print(f"    Min:     {d_benign.min():.4f}")
    print(f"    Max:     {d_benign.max():.4f}")
    
    # 5. Serialize Weighter Parameters to JSON
    weighter_dict = {
        "metadata": {
            "creation_timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "source_training_partition": P_TRAIN,
            "training_benign_flows": n_benign,
            "k_clusters": K_CLUSTERS,
            "random_seed": SEED,
            "gamma_tail_stiffness": GAMMA,
            "clip_w_min": CLIP_W_MIN,
            "clip_w_max": CLIP_W_MAX,
            "weight_formula": "clip(1.0 + gamma * ((d - mu_d) / sigma_d) * (d > Q90), 1.0, 5.0)"
        },
        "statistics": {
            "mu_d": mu_d,
            "sigma_d": sigma_d,
            "q90": q90
        },
        "centroids": centroids.tolist(),  # (10, 73)
        "feature_order": canonical_features
    }
    
    with open(OUT_WEIGHTER, "w") as f:
        json.dump(weighter_dict, f, indent=2)
    weighter_sha256 = compute_file_sha256(OUT_WEIGHTER)
    print(f"Saved {OUT_WEIGHTER} ({os.path.getsize(OUT_WEIGHTER)/1024:.1f} KB)")
    print(f"Weighter SHA-256: {weighter_sha256}")
    
    # 6. Test Online Tail Weight Evaluation on Validation Set
    print("\nValidating online tail weight computation on Validation Set...")
    df_val = pq.read_table(P_VAL).to_pandas()
    X_val_raw = df_val[canonical_features].to_numpy(dtype='float32')
    X_val_scaled = np.clip((X_val_raw - medians) / scales, -5.0, 5.0)
    
    # Distance to centroids
    val_dists = np.linalg.norm(X_val_scaled[:, np.newaxis, :] - centroids[np.newaxis, :, :], axis=2).min(axis=1)
    is_val_benign = (df_val['norm_label'] == 'BENIGN').to_numpy()
    
    # Formula: attack flows get 1.0; benign flows get weight scaled if d > q90
    tail_excess = np.maximum(0.0, (val_dists - mu_d) / sigma_d) * (val_dists > q90)
    val_w = np.where(is_val_benign, np.clip(1.0 + GAMMA * tail_excess, CLIP_W_MIN, CLIP_W_MAX), 1.0)
    
    print(f"  Validation weights summary:")
    print(f"    Min:  {val_w.min():.4f}")
    print(f"    Max:  {val_w.max():.4f}")
    print(f"    Mean: {val_w.mean():.4f}")
    print(f"    Benign tail flows (w > 1.0): {(val_w > 1.0).sum():,} / {is_val_benign.sum():,} ({(val_w > 1.0).sum()/is_val_benign.sum()*100:.2f}%)")
    print(f"    Attack flows with w == 1.0: {(val_w[~is_val_benign] == 1.0).sum():,} / {(~is_val_benign).sum():,} (100.0%)")
    assert (val_w[~is_val_benign] == 1.0).all(), "Attack flows must have w == 1.0!"
    
    print("\n" + "=" * 80)
    print("=== BENIGN TAIL WEIGHTER SUCCESSFULLY PREPARED & VALIDATED ===")
    print("=" * 80)


if __name__ == "__main__":
    main()

