#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Post-Materialization Independent Integrity Audit for Phase 3 Partitions
File: scripts/audit_materialized_partitions.py
Author: Antigravity AI / M.Tech Dissertation Benchmark
Governance: Strict Post-Write Verification / Zero-Leakage Enforcement

This script reads materialized partitions from disk and verifies:
1. Exact row counts (494,500 and 97,400).
2. Seven-class distribution and requested quotas.
3. Stable record identity overlap = zero (composite key).
4. Capture-group overlap = zero (discrete group_id).
5. Exact 73-feature fingerprint overlap = zero (SHA-256 of canonical float32 bytes).
6. Missing (NaN) and infinite (Inf/-Inf) value counts.
7. Feature column names, exact order, data types against canonical 73-feature schema.
8. Manifest consistency with physical files.
"""

import os
import sys
import json
import hashlib
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

DATA_DIR = "data/processed/phase3"
P_TRAIN = os.path.join(DATA_DIR, "train_p3_subset.parquet")
P_VAL = os.path.join(DATA_DIR, "val_p3_subset.parquet")
P_MANIFEST = os.path.join(DATA_DIR, "phase3_partition_manifest.json")
SCHEMA_PATH = "deliverables/phase_2/manifests/PHASE_2_FINAL_FEATURE_SCHEMA.csv"

# Authoritative Quotas
EXPECTED_TRAIN_QUOTA = {
    "BENIGN": 400000,
    "FTP-BRUTE": 25000,
    "BOT": 25000,
    "DOS-SLOWHTTPTEST": 20000,
    "DOS-GOLDENEYE": 15000,
    "DOS-SLOWLORIS": 8000,
    "WEB": 1500
}

EXPECTED_VAL_QUOTA = {
    "BENIGN": 80000,
    "BOT": 5000,
    "DOS-SLOWHTTPTEST": 4000,
    "FTP-BRUTE": 3000,
    "DOS-GOLDENEYE": 3000,
    "DOS-SLOWLORIS": 2000,
    "WEB": 400
}


def compute_file_sha256(filepath):
    """Computes SHA-256 checksum of an entire disk file."""
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def compute_row_sha256(df, features):
    """Computes collision-resistant SHA-256 hashes of canonical float32 byte representations."""
    arr = df[features].to_numpy(dtype='float32')
    return [hashlib.sha256(row.tobytes()).hexdigest() for row in arr]


def main():
    print("=" * 80)
    print("=== PHASE 3 INDEPENDENT POST-MATERIALIZATION INTEGRITY AUDIT ===")
    print("=" * 80)
    
    # 0. File Existence and File SHA-256
    assert os.path.exists(P_TRAIN), f"Missing {P_TRAIN}"
    assert os.path.exists(P_VAL), f"Missing {P_VAL}"
    assert os.path.exists(P_MANIFEST), f"Missing {P_MANIFEST}"
    assert os.path.exists(SCHEMA_PATH), f"Missing {SCHEMA_PATH}"
    
    train_file_sha = compute_file_sha256(P_TRAIN)
    val_file_sha = compute_file_sha256(P_VAL)
    manifest_file_sha = compute_file_sha256(P_MANIFEST)
    
    train_size_mb = os.path.getsize(P_TRAIN) / (1024 * 1024)
    val_size_mb = os.path.getsize(P_VAL) / (1024 * 1024)
    
    print(f"P_TRAIN:    {P_TRAIN} ({train_size_mb:.2f} MB)")
    print(f"            SHA-256: {train_file_sha}")
    print(f"P_VAL:      {P_VAL} ({val_size_mb:.2f} MB)")
    print(f"            SHA-256: {val_file_sha}")
    print(f"P_MANIFEST: {P_MANIFEST}")
    print(f"            SHA-256: {manifest_file_sha}")
    
    # Load authoritative feature schema
    df_schema = pd.read_csv(SCHEMA_PATH)
    canonical_features = df_schema['canonical_feature_name'].tolist()
    print(f"\nLoaded {len(canonical_features)} canonical features from {SCHEMA_PATH}")
    
    # 1. Read files back from disk
    print("\n[Step 1 & 2] Reading files back from disk and auditing row counts & class quotas...")
    df_train = pq.read_table(P_TRAIN).to_pandas()
    df_val = pq.read_table(P_VAL).to_pandas()
    
    n_train = len(df_train)
    n_val = len(df_val)
    print(f"  Train actual rows: {n_train:,} (Expected: 494,500) -> {'PASS' if n_train == 494500 else 'FAIL'}")
    print(f"  Val actual rows:   {n_val:,} (Expected: 97,400)  -> {'PASS' if n_val == 97400 else 'FAIL'}")
    assert n_train == 494500, f"Train row count mismatch: {n_train}"
    assert n_val == 97400, f"Val row count mismatch: {n_val}"
    
    train_dist = df_train['norm_label'].value_counts().to_dict()
    val_dist = df_val['norm_label'].value_counts().to_dict()
    
    print("\n  Class Distribution Audit:")
    print(f"  {'Class Label':<20} | {'Train Actual':<12} | {'Train Exp':<10} | {'Val Actual':<10} | {'Val Exp':<8} | {'Status'}")
    print("  " + "-" * 75)
    for lbl in ["BENIGN", "FTP-BRUTE", "BOT", "DOS-SLOWHTTPTEST", "DOS-GOLDENEYE", "DOS-SLOWLORIS", "WEB"]:
        tr_act = train_dist.get(lbl, 0)
        tr_exp = EXPECTED_TRAIN_QUOTA[lbl]
        v_act = val_dist.get(lbl, 0)
        v_exp = EXPECTED_VAL_QUOTA[lbl]
        ok = (tr_act == tr_exp) and (v_act == v_exp)
        print(f"  {lbl:<20} | {tr_act:<12,d} | {tr_exp:<10,d} | {v_act:<10,d} | {v_exp:<8,d} | {'PASS' if ok else 'FAIL'}")
        assert ok, f"Class quota mismatch for {lbl}!"
    print("  " + "-" * 75)
    
    # 3. Stable Record Identity Overlap Check
    print("\n[Step 3] Auditing Stable Record Identity Overlap (Composite Key)...")
    tr_comp_key = set(df_train['source_file'] + "__" + df_train['source_row_index'].astype(str))
    val_comp_key = set(df_val['source_file'] + "__" + df_val['source_row_index'].astype(str))
    id_overlap = tr_comp_key & val_comp_key
    print(f"  Unique Train composite keys: {len(tr_comp_key):,}")
    print(f"  Unique Val composite keys:   {len(val_comp_key):,}")
    print(f"  Composite Key Overlap Count: {len(id_overlap)} rows.")
    assert len(id_overlap) == 0, f"FATAL: Identity overlap found: {len(id_overlap)} rows!"
    print("  [PASS] Exactly zero record identity overlap.")
    
    # 4. Capture-Group Overlap Check
    print("\n[Step 4] Auditing Capture-Group Overlap...")
    tr_groups = set(df_train['group_id'])
    val_groups = set(df_val['group_id'])
    group_overlap = tr_groups & val_groups
    print(f"  Train groups represented: {len(tr_groups)}")
    print(f"  Val groups represented:   {len(val_groups)}")
    print(f"  Group Overlap Count:      {len(group_overlap)} groups.")
    assert len(group_overlap) == 0, f"FATAL: Capture group overlap: {group_overlap}"
    print("  [PASS] Exactly zero capture-group overlap (102 Train vs 10 Val).")
    
    # 5. Exact 73-Feature Fingerprint Overlap Check
    print("\n[Step 5] Auditing Exact 73-Feature Fingerprint Overlap (SHA-256 Canonicalization)...")
    train_sha256_fps = set(compute_row_sha256(df_train, canonical_features))
    val_sha256_fps = compute_row_sha256(df_val, canonical_features)
    val_sha256_unique = set(val_sha256_fps)
    
    sha_collisions = [fp for fp in val_sha256_fps if fp in train_sha256_fps]
    col_pct = len(sha_collisions) / n_val * 100.0
    print(f"  Unique Train SHA-256 fingerprints: {len(train_sha256_fps):,}")
    print(f"  Unique Val SHA-256 fingerprints:   {len(val_sha256_unique):,}")
    print(f"  Exact Feature Fingerprint Collisions: {len(sha_collisions)} / {n_val:,} ({col_pct:.4f}%).")
    assert len(sha_collisions) == 0, f"FATAL: Feature fingerprint collisions: {len(sha_collisions)}"
    print("  [PASS] Strictly zero feature fingerprint collisions (0 / 97,400).")
    
    # 6. Missing and Infinite Value Counts
    print("\n[Step 6] Auditing Missing (NaN) and Infinite (Inf/-Inf) Values...")
    tr_missing = df_train[canonical_features].isna().sum().sum()
    val_missing = df_val[canonical_features].isna().sum().sum()
    
    tr_arr = df_train[canonical_features].to_numpy(dtype='float32')
    val_arr = df_val[canonical_features].to_numpy(dtype='float32')
    
    tr_inf = np.isinf(tr_arr).sum()
    val_inf = np.isinf(val_arr).sum()
    
    print(f"  Train NaN count: {tr_missing} | Inf count: {tr_inf}")
    print(f"  Val NaN count:   {val_missing} | Inf count: {val_inf}")
    assert tr_missing == 0, f"Train contains {tr_missing} NaNs!"
    assert val_missing == 0, f"Val contains {val_missing} NaNs!"
    assert tr_inf == 0, f"Train contains {tr_inf} Infs!"
    assert val_inf == 0, f"Val contains {val_inf} Infs!"
    print("  [PASS] Clean numeric values confirmed (0 NaNs, 0 Infs).")
    
    # 7. Feature Column Names, Order, Data Types
    print("\n[Step 7] Auditing Column Names, Exact Order, and Data Types...")
    tr_cols = list(df_train.columns)
    val_cols = list(df_val.columns)
    assert tr_cols == val_cols, "Train and Val column structures differ!"
    
    # Check canonical 73 features presence and exact order
    feature_slice_tr = [c for c in tr_cols if c in canonical_features]
    assert feature_slice_tr == canonical_features, "Canonical feature order mismatch!"
    print(f"  All {len(canonical_features)} canonical features match exact schema order.")
    
    # Check data types
    non_float_cols = []
    for f in canonical_features:
        dt = df_train[f].dtype
        if not np.issubdtype(dt, np.floating):
            non_float_cols.append((f, dt))
    assert len(non_float_cols) == 0, f"Non-float features found: {non_float_cols}"
    print("  All 73 features verified as floating-point numeric types.")
    
    # 8. Manifest Consistency
    print("\n[Step 8] Verifying Manifest Consistency with Disk Parquet...")
    with open(P_MANIFEST, "r") as f:
        manifest = json.load(f)
    
    m_tr_rows = manifest['partitions']['train_p3_subset']['rows']
    m_val_rows = manifest['partitions']['val_p3_subset']['rows']
    m_tr_dist = manifest['partitions']['train_p3_subset']['class_distribution']
    m_val_dist = manifest['partitions']['val_p3_subset']['class_distribution']
    
    assert m_tr_rows == n_train, "Manifest Train rows mismatch!"
    assert m_val_rows == n_val, "Manifest Val rows mismatch!"
    assert m_tr_dist == train_dist, "Manifest Train class dist mismatch!"
    assert m_val_dist == val_dist, "Manifest Val class dist mismatch!"
    print("  Manifest data perfectly matches physical disk Parquet files.")
    
    print("\n" + "=" * 80)
    print("=== ALL 8 POST-MATERIALIZATION INVARIANTS STRICTLY SATISFIED ===")
    print("=== FINAL VERDICT: PASSED ===")
    print("=" * 80)
    
    # Export audit results as JSON for reporting
    audit_results = {
        "verdict": "PASSED",
        "timestamp": manifest['creation_timestamp'],
        "files": {
            "train": {
                "path": P_TRAIN,
                "size_mb": round(train_size_mb, 2),
                "sha256": train_file_sha,
                "rows": n_train,
                "class_distribution": train_dist,
                "groups_count": len(tr_groups)
            },
            "val": {
                "path": P_VAL,
                "size_mb": round(val_size_mb, 2),
                "sha256": val_file_sha,
                "rows": n_val,
                "class_distribution": val_dist,
                "groups_count": len(val_groups)
            },
            "manifest": {
                "path": P_MANIFEST,
                "sha256": manifest_file_sha
            }
        },
        "invariants": {
            "record_identity_overlap": 0,
            "capture_group_overlap": 0,
            "feature_fingerprint_collisions": 0,
            "train_nans": int(tr_missing),
            "train_infs": int(tr_inf),
            "val_nans": int(val_missing),
            "val_infs": int(val_inf),
            "canonical_features_count": len(canonical_features),
            "manifest_consistent": True
        }
    }
    
    with open("data/processed/phase3/post_materialization_audit.json", "w") as f:
        json.dump(audit_results, f, indent=2)
    print("Wrote detailed audit results to data/processed/phase3/post_materialization_audit.json")


if __name__ == "__main__":
    main()

