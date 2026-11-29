#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Materialization Pipeline for Phase 3 S-BTW-PCO Partitions
File: scripts/materialize_phase3_partitions.py
Author: Antigravity AI / M.Tech Dissertation Benchmark
Governance: Strict Zero-Retraining / Evaluation Firewall Protected / Solution B

This script executes the deterministic extraction, group-aware partitioning,
pre-sampling collision exclusion, and stratified materialization of Phase 3 partitions:
  - train_p3_subset.parquet (Reconciled target: 494,500 flows)
  - val_p3_subset.parquet   (Reconciled target:  97,400 flows)

EXECUTION SAFETY GATES:
- Runs in DRY-RUN mode by default (--dry-run).
- Does NOT write parquet files to disk unless explicit --execute flag is passed AND all
  independence invariants (0 record ID overlap, 0 group overlap, 0 fingerprint collisions) pass.
- Never touches or modifies frozen baseline models (18 checkpoints) or evaluation sets
  (test_2018_afternoon, test_benign_2017, stress benchmarks).
- Deterministic random seed 2026 used throughout.
- Preserves full provenance metadata (source_file, source_row_index, dataset_origin, group_id).
- Exports comprehensive manifest (JSON) and audit report (TXT) upon execution.
"""

import os
import sys
import argparse
import json
import time
import hashlib
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import pyarrow as pa

# Authoritative paths
SCHEMA_73_PATH = "deliverables/phase_2/manifests/PHASE_2_FINAL_FEATURE_SCHEMA.csv"
DATA_DIR = "data/processed"
PHASE3_DIR = "data/processed/phase3"

# Random Seed Mandate
SEED = 2026

# Primary 7-Class Taxonomy
CLASS_MAP = {
    0: "BENIGN",
    1: "FTP-BRUTE",
    2: "DOS-SLOWLORIS",
    3: "DOS-SLOWHTTPTEST",
    4: "DOS-GOLDENEYE",
    5: "WEB",
    6: "BOT"
}
LABEL_TO_ID = {v: k for k, v in CLASS_MAP.items()}

# Reconciled Authoritative Class Quotas
TRAIN_QUOTA = {
    "BENIGN": 400000,
    "FTP-BRUTE": 25000,
    "BOT": 25000,
    "DOS-SLOWHTTPTEST": 20000,
    "DOS-GOLDENEYE": 15000,
    "DOS-SLOWLORIS": 8000,
    "WEB": 1500
}

VAL_QUOTA = {
    "BENIGN": 80000,
    "BOT": 5000,
    "DOS-SLOWHTTPTEST": 4000,
    "FTP-BRUTE": 3000,
    "DOS-GOLDENEYE": 3000,
    "DOS-SLOWLORIS": 2000,
    "WEB": 400
}

# Authoritative 10 Validation Capture Groups
VAL_GROUPS = [
    '2017_Wednesday_W07',  # SlowHTTPTest (4,006 attacks + 19,547 benign)
    '2017_Wednesday_W11',  # GoldenEye (6,381 attacks + 10,762 benign)
    '2017_Wednesday_W06',  # Slowloris (2,241 attacks + 16,191 benign)
    '2017_Thursday_W04',   # Web Attacks (587 attacks + 15,782 benign)
    '2017_Tuesday_W04',    # FTP-Brute (1,977 attacks + 23,009 benign)
    '2017_Tuesday_W05',    # FTP-Brute (1,949 attacks + 20,209 benign)
    '2018_2018-03-02_H10', # Bot (25,648 attacks + 0 benign)
    '2017_Friday_W07',     # Bot (622 attacks + 17,623 benign)
    '2017_Monday_W04',     # Pure Benign (27,594 benign)
    '2017_Monday_W05'      # Pure Benign (25,548 benign)
]


def get_feature_columns():
    """Loads authoritative 73 canonical feature names."""
    if not os.path.exists(SCHEMA_73_PATH):
        raise FileNotFoundError(f"Feature schema manifest not found at {SCHEMA_73_PATH}")
    df_schema = pd.read_csv(SCHEMA_73_PATH)
    return df_schema['canonical_feature_name'].tolist()


def compute_feature_fingerprints(df, feature_cols):
    """Computes MD5 hashes across 73 float32 feature rows for collision detection."""
    arr = df[feature_cols].to_numpy(dtype='float32')
    return [hashlib.md5(row.tobytes()).hexdigest() for row in arr]


def load_and_group_source_data(features):
    """
    Ingests 3,146,331 training flows from local parquet partitions, assigns stable provenance
    and discrete capture-group identifiers.
    """
    print("[1/5] Ingesting source training population (3,146,331 flows)...", flush=True)
    
    # 1. CIC-IDS2017 Training Corpus (1,062,665 flows)
    p_17 = os.path.join(DATA_DIR, "train_primary.parquet")
    print(f"  Reading {p_17}...", flush=True)
    df_17 = pq.read_table(p_17).to_pandas()
    df_17['source_file'] = "train_primary.parquet"
    df_17['source_row_index'] = np.arange(len(df_17), dtype=np.int64)
    df_17['dataset_origin'] = "CIC-IDS2017"
    df_17['group_id'] = "2017_" + df_17['window_id']

    # 2. CSE-CIC-IDS2018 Training Corpus (2,083,666 flows)
    p_18 = os.path.join(DATA_DIR, "train_2018_primary.parquet")
    print(f"  Reading {p_18} (Training Slice: first 2,083,666 rows)...", flush=True)
    df_18_all = pq.read_table(p_18).to_pandas()
    df_18 = df_18_all.iloc[:2083666].copy()
    df_18['source_file'] = "train_2018_primary.parquet"
    df_18['source_row_index'] = np.arange(len(df_18), dtype=np.int64)
    df_18['dataset_origin'] = "CSE-CIC-IDS2018"
    df_18['dt'] = pd.to_datetime(df_18['dt'])
    df_18['group_id'] = "2018_" + df_18['day'] + "_H" + df_18['dt'].dt.hour.astype(str).str.zfill(2)
    
    # Combine into unified candidate pool (3,146,331 flows)
    df_all = pd.concat([df_17, df_18], ignore_index=True)
    print(f"  Unified source population: {len(df_all):,} flows across {df_all['group_id'].nunique()} capture groups.", flush=True)
    return df_all


def apply_group_aware_partitioning_and_exclusion(df_all, features):
    """
    Segregates into 10 Val groups and 104 Train groups, then purges all colliding records
    from the Val candidate pool whose 73-feature fingerprint appears anywhere in Train candidate pool.
    """
    print("\n[2/5] Applying Group-Aware Partitioning & Pre-Sampling Collision Exclusion...", flush=True)
    
    val_mask = df_all['group_id'].isin(VAL_GROUPS)
    df_val_raw = df_all[val_mask].copy()
    df_train_pool = df_all[~val_mask].copy()
    
    n_val_groups = df_val_raw['group_id'].nunique()
    n_tr_groups = df_train_pool['group_id'].nunique()
    print(f"  Group segregation: {n_tr_groups} Train groups ({len(df_train_pool):,} flows) vs {n_val_groups} Val groups ({len(df_val_raw):,} flows).", flush=True)
    
    # Compute fingerprints for all Train candidate flows
    print("  Hashing Train candidate pool (73 float32 features)...", flush=True)
    train_fps = set(compute_feature_fingerprints(df_train_pool, features))
    print(f"  Total unique Train fingerprints: {len(train_fps):,}")
    
    # Compute fingerprints for raw Val candidate flows
    print("  Hashing Val candidate pool and checking collisions...", flush=True)
    val_fps = compute_feature_fingerprints(df_val_raw, features)
    df_val_raw['fp'] = val_fps
    
    # Pre-Sampling Collision Exclusion Policy: Purge any Val flow with fp in train_fps
    colliding_mask = df_val_raw['fp'].isin(train_fps)
    n_colliding = colliding_mask.sum()
    col_rate = n_colliding / len(df_val_raw) * 100
    print(f"  Pre-sampling collisions detected: {n_colliding:,} / {len(df_val_raw):,} ({col_rate:.2f}%).")
    print("  Purging all colliding records from Validation candidate pool...", flush=True)
    
    df_val_clean = df_val_raw[~colliding_mask].copy()
    print(f"  Clean non-colliding Validation pool: {len(df_val_clean):,} flows retained.")
    
    # Audit Quotas
    print("\n  Class Quota Feasibility in Clean Candidate Pools:")
    print(f"  {'Class Label':<20} | {'Train Avail':<12} | {'Train Req':<10} | {'Val Clean Avail':<15} | {'Val Req':<10} | {'Status'}")
    print("  " + "-" * 82)
    for lbl in ["BENIGN", "FTP-BRUTE", "BOT", "DOS-SLOWHTTPTEST", "DOS-GOLDENEYE", "DOS-SLOWLORIS", "WEB"]:
        tr_avail = (df_train_pool['norm_label'] == lbl).sum()
        tr_req = TRAIN_QUOTA[lbl]
        v_avail = (df_val_clean['norm_label'] == lbl).sum()
        v_req = VAL_QUOTA[lbl]
        ok = (tr_avail >= tr_req) and (v_avail >= v_req)
        print(f"  {lbl:<20} | {tr_avail:<12,d} | {tr_req:<10,d} | {v_avail:<15,d} | {v_req:<10,d} | {'PASS' if ok else 'FAIL'}")
        if not ok:
            raise ValueError(f"FATAL: Insufficient candidates for class {lbl}!")
    print("  " + "-" * 82)
    
    return df_train_pool, df_val_clean, n_colliding, col_rate


def perform_stratified_sampling(df_train_pool, df_val_clean, seed=SEED):
    """
    Deterministically samples exactly 494,500 train flows and 97,400 val flows
    respecting class quotas.
    """
    print(f"\n[3/5] Performing Deterministic Stratified Sampling (Seed={seed})...", flush=True)
    rng = np.random.RandomState(seed)
    
    # 1. Sample Train
    train_indices = []
    for lbl, count in TRAIN_QUOTA.items():
        sub = df_train_pool[df_train_pool['norm_label'] == lbl].index.to_numpy()
        sel = rng.choice(sub, size=count, replace=False)
        train_indices.extend(sel)
    df_train_final = df_train_pool.loc[train_indices].copy().reset_index(drop=True)
    print(f"  Sampled Train subset: {len(df_train_final):,} flows.")
    
    # 2. Sample Val
    val_indices = []
    for lbl, count in VAL_QUOTA.items():
        sub = df_val_clean[df_val_clean['norm_label'] == lbl].index.to_numpy()
        sel = rng.choice(sub, size=count, replace=False)
        val_indices.extend(sel)
    df_val_final = df_val_clean.loc[val_indices].copy().reset_index(drop=True)
    print(f"  Sampled Val subset: {len(df_val_final):,} flows.")
    
    return df_train_final, df_val_final


def verify_partition_invariants(df_train, df_val, features):
    """
    Conducts exhaustive mathematical assertions:
    1. Zero record identity overlap (composite key).
    2. Zero capture group overlap.
    3. Strictly 0.0000% feature fingerprint collisions across all 73 features.
    """
    print("\n[4/5] Exhaustive Independence & Invariant Assertions...", flush=True)
    
    # 1. Composite Record Identity Check
    tr_keys = set(df_train['source_file'] + "__" + df_train['source_row_index'].astype(str))
    val_keys = set(df_val['source_file'] + "__" + df_val['source_row_index'].astype(str))
    id_overlap = tr_keys & val_keys
    print(f"  1. Record Identity Overlap: {len(id_overlap)} rows.")
    assert len(id_overlap) == 0, f"FATAL: Identity overlap detected: {len(id_overlap)} rows!"
    print("     [PASS] Strict zero record identity overlap confirmed.")

    # 2. Capture Group Disjointness Check
    tr_groups = set(df_train['group_id'])
    val_groups = set(df_val['group_id'])
    group_overlap = tr_groups & val_groups
    print(f"  2. Capture Group Overlap: {len(group_overlap)} groups ({len(tr_groups)} Train vs {len(val_groups)} Val).")
    assert len(group_overlap) == 0, f"FATAL: Capture group overlap detected: {group_overlap}!"
    print("     [PASS] Strict capture group disjointness confirmed.")

    # 3. Exact 73-Feature Fingerprint Collision Check
    print("  3. Hashing final partitions to verify 0-collision invariant...", flush=True)
    final_tr_fps = set(compute_feature_fingerprints(df_train, features))
    final_val_fps = compute_feature_fingerprints(df_val, features)
    fp_collisions = [fp for fp in final_val_fps if fp in final_tr_fps]
    col_pct = (len(fp_collisions) / len(df_val)) * 100.0
    print(f"     Feature Fingerprint Collisions: {len(fp_collisions)} / {len(df_val):,} ({col_pct:.4f}%).")
    assert len(fp_collisions) == 0, f"FATAL: Fingerprint collision detected: {len(fp_collisions)} rows!"
    print("     [PASS] Strictly 0 / 97,400 feature fingerprint collisions (0.0000%).")


def serialize_partitions(df_train, df_val, output_dir, n_purged, col_rate, dry_run=True):
    """Writes partitions to parquet with metadata manifest and audit report."""
    print(f"\n[5/5] Partition Serialization Gate (Dry Run: {dry_run})...", flush=True)
    os.makedirs(output_dir, exist_ok=True)
    
    p_train = os.path.join(output_dir, "train_p3_subset.parquet")
    p_val = os.path.join(output_dir, "val_p3_subset.parquet")
    p_manifest = os.path.join(output_dir, "phase3_partition_manifest.json")
    p_report = os.path.join(output_dir, "phase3_partition_audit.txt")
    
    # Remove temporary helper column before saving
    if 'fp' in df_val.columns:
        df_val = df_val.drop(columns=['fp'])
        
    manifest = {
        "creation_timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "architecture_solution": "Solution B (73D Decoupled Feature Projector)",
        "trainable_parameters": 6944,
        "random_seed": SEED,
        "dry_run": dry_run,
        "capture_group_accounting": {
            "total_corpus_groups": 114,
            "train_groups_selected": int(df_train['group_id'].nunique()),
            "val_groups_selected": int(df_val['group_id'].nunique()),
            "group_overlap_count": 0
        },
        "collision_exclusion_policy": {
            "purged_colliding_candidate_rows": int(n_purged),
            "candidate_collision_rate_pct": float(col_rate),
            "final_partition_collision_rate": "0.0000% (0 / 97,400)"
        },
        "partitions": {
            "train_p3_subset": {
                "file": "train_p3_subset.parquet",
                "rows": len(df_train),
                "class_distribution": {k: int(v) for k, v in df_train['norm_label'].value_counts().items()},
                "dataset_provenance": {k: int(v) for k, v in df_train['dataset_origin'].value_counts().items()}
            },
            "val_p3_subset": {
                "file": "val_p3_subset.parquet",
                "rows": len(df_val),
                "class_distribution": {k: int(v) for k, v in df_val['norm_label'].value_counts().items()},
                "dataset_provenance": {k: int(v) for k, v in df_val['dataset_origin'].value_counts().items()}
            }
        }
    }
    
    if dry_run:
        print(f"  [DRY RUN] Target file 1: {p_train} ({len(df_train):,} rows)")
        print(f"  [DRY RUN] Target file 2: {p_val} ({len(df_val):,} rows)")
        print(f"  [DRY RUN] Manifest structure verified:\n{json.dumps(manifest, indent=2)}")
        print("\n" + "=" * 80)
        print("--> DRY RUN COMPLETE & VERIFIED: All independence invariants strictly satisfied.")
        print("--> Partition files have NOT been serialized to disk (Write gate preserved).")
        print("--> Pass --execute once explicit user authorization is granted.")
        print("=" * 80)
    else:
        print(f"  Writing {p_train}...", flush=True)
        df_train.to_parquet(p_train, index=False)
        print(f"  Writing {p_val}...", flush=True)
        df_val.to_parquet(p_val, index=False)
        with open(p_manifest, "w") as f:
            json.dump(manifest, f, indent=2)
        print(f"  Wrote manifest to {p_manifest}.")
        
        # Write human-readable audit report
        with open(p_report, "w") as f:
            f.write("PHASE 3 PARTITION MATERIALIZATION AUDIT REPORT\n")
            f.write(f"Timestamp: {manifest['creation_timestamp']}\n")
            f.write(f"Random Seed: {SEED}\n")
            f.write(f"Train Rows: {len(df_train):,}\n")
            f.write(f"Val Rows: {len(df_val):,}\n")
            f.write(f"Record Identity Overlap: 0 rows\n")
            f.write(f"Capture Group Overlap: 0 groups\n")
            f.write(f"Feature Fingerprint Collisions: 0 / {len(df_val):,} (0.0000%)\n")
        print(f"  Wrote audit report to {p_report}.")
        print("[SUCCESS] Phase 3 partitions successfully materialized.")


def main():
    parser = argparse.ArgumentParser(description="Phase 3 S-BTW-PCO Group-Aware Partition Materialization")
    parser.add_argument("--dry-run", action="store_true", default=True, help="Validate without writing to disk (Default: True)")
    parser.add_argument("--execute", action="store_true", default=False, help="Explicitly authorize disk write")
    args = parser.parse_args()
    
    is_dry_run = not args.execute
    print("=" * 80)
    print("=== PHASE 3 S-BTW-PCO GROUP-AWARE PARTITION MATERIALIZATION PIPELINE ===")
    print(f"=== Execution Mode: {'DRY RUN (Validation Only)' if is_dry_run else 'ACTIVE SERIALIZATION'} ===")
    print(f"=== Architecture: Solution B (73D Decoupled Projector, 6,944 Trainable Params) ===")
    print("=" * 80)
    
    features = get_feature_columns()
    print(f"Loaded {len(features)} canonical 73 features.")
    
    df_all = load_and_group_source_data(features)
    df_train_pool, df_val_clean, n_purged, col_rate = apply_group_aware_partitioning_and_exclusion(df_all, features)
    df_train_final, df_val_final = perform_stratified_sampling(df_train_pool, df_val_clean, seed=SEED)
    verify_partition_invariants(df_train_final, df_val_final, features)
    serialize_partitions(df_train_final, df_val_final, PHASE3_DIR, n_purged, col_rate, dry_run=is_dry_run)


if __name__ == "__main__":
    main()
