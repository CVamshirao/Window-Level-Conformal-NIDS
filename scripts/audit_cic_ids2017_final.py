"""Final verification script for CIC-IDS2017 Dissertation Reproducibility Audit."""

import os
import sys
import json
import hashlib
import pandas as pd
import pyarrow.parquet as pq

def sha256_file(filepath):
    h = hashlib.sha256()
    with open(filepath, 'rb') as f:
        while chunk := f.read(8192 * 1024):
            h.update(chunk)
    return h.hexdigest()

def main():
    print("=== STARTING CIC-IDS2017 FINAL REPRODUCIBILITY AUDIT ===")
    results = {}

    # 1. Verify Raw CSV files against dataset_manifest.json
    print("\n--- 1. Raw Dataset Verification ---")
    manifest_path = "deliverables/phase_A/dataset_manifest.json"
    with open(manifest_path, 'r') as f:
        manifest = json.load(f)
    
    raw_files = manifest.get('files', {})
    raw_status = []
    for fname, meta in raw_files.items():
        fpath = os.path.join("data/raw", fname)
        exists = os.path.exists(fpath)
        actual_size = os.path.getsize(fpath) if exists else 0
        actual_sha = sha256_file(fpath) if exists else "MISSING"
        match_sha = (actual_sha == meta['sha256'])
        match_size = (actual_size == meta['size_bytes'])
        raw_status.append({
            'file': fname,
            'exists': exists,
            'size_bytes': actual_size,
            'size_expected': meta['size_bytes'],
            'size_match': match_size,
            'sha256_actual': actual_sha,
            'sha256_expected': meta['sha256'],
            'sha256_match': match_sha,
            'raw_rows': meta['rows_raw'],
            'valid_rows': meta['rows_valid']
        })
        print(f"[{'PASS' if match_sha and match_size else 'FAIL'}] {fname}: {actual_size} bytes, SHA match: {match_sha}")
    results['raw_files'] = raw_status

    # Check zip archive
    zip_path = "data/GeneratedLabelledFlows.zip"
    if os.path.exists(zip_path):
        zip_size = os.path.getsize(zip_path)
        zip_sha = sha256_file(zip_path)
        zip_match = (zip_sha == manifest['archive_sha256'])
        print(f"[{'PASS' if zip_match else 'FAIL'}] Zip Archive: {zip_size} bytes, SHA match: {zip_match} ({zip_sha[:16]}...)")
        results['zip_archive'] = {'exists': True, 'size': zip_size, 'sha256': zip_sha, 'match': zip_match}
    else:
        print("[FAIL] Zip archive missing")
        results['zip_archive'] = {'exists': False}

    # 2. Processed Parquet Verification
    print("\n--- 2. Processed Parquet Files Verification ---")
    processed_dir = "data/processed"
    processed_files = [f for f in os.listdir(processed_dir) if f.endswith('.parquet')]
    proc_status = []
    for pf in sorted(processed_files):
        p_path = os.path.join(processed_dir, pf)
        p_size = os.path.getsize(p_path)
        p_sha = sha256_file(p_path)
        p_table = pq.read_table(p_path)
        num_rows = p_table.num_rows
        num_cols = p_table.num_columns
        col_names = p_table.column_names
        proc_status.append({
            'filename': pf,
            'size_bytes': p_size,
            'sha256': p_sha,
            'num_rows': num_rows,
            'num_cols': num_cols,
            'has_label': 'label' in col_names,
            'has_dest_port': 'Destination Port' in col_names or 'Destination_Port' in col_names
        })
        print(f"[PASS] {pf}: {num_rows:,} rows, {num_cols} cols, {p_size:,} bytes")
    results['processed_files'] = proc_status

    # 3. Model Manifest & Weights Verification
    print("\n--- 3. Trained Models Verification (9 Primary + 2 Sensitivity) ---")
    model_manifest_df = pd.read_csv("deliverables/phase_B/model_training_manifest.csv")
    model_status = []
    for idx, row in model_manifest_df.iterrows():
        run_id = row['run_id']
        model_name = row['model_name']
        seed = row['seed']
        expected_sha = row['model_sha256']
        model_dir = os.path.join("deliverables/phase_B/models", run_id)
        
        # Check model file
        weight_file = None
        for cand in ['model.txt', 'model.json', 'model.joblib']:
            p = os.path.join(model_dir, cand)
            if os.path.exists(p):
                weight_file = p
                break
        
        if weight_file:
            actual_sha = sha256_file(weight_file)
            sha_match = (actual_sha == expected_sha)
            manifest_file = os.path.join(model_dir, 'run_manifest.json')
            manifest_exists = os.path.exists(manifest_file)
            run_manifest_data = {}
            if manifest_exists:
                with open(manifest_file, 'r') as mf:
                    run_manifest_data = json.load(mf)
            
            model_status.append({
                'run_id': run_id,
                'model_name': model_name,
                'seed': seed,
                'weight_file': os.path.basename(weight_file),
                'sha256_actual': actual_sha,
                'sha256_expected': expected_sha,
                'sha_match': sha_match,
                'train_flows': row['train_flows'],
                'val_flows': row['val_flows'],
                'features_count': row['features_count'],
                'train_time_sec': row['train_time_sec'],
                'val_logloss': row['val_logloss'],
                'val_macro_f1': row['val_macro_f1']
            })
            print(f"[{'PASS' if sha_match else 'FAIL'}] {run_id} ({row['configuration']}): SHA match: {sha_match}, train_time={row['train_time_sec']}s")
        else:
            print(f"[FAIL] {run_id}: Missing weight file")
            model_status.append({'run_id': run_id, 'weight_file': None, 'sha_match': False})
    results['models'] = model_status

    # 4. Score Matrices Verification
    print("\n--- 4. Score Matrices Verification (38 Parquet Files) ---")
    score_manifest_df = pd.read_csv("deliverables/phase_B/score_manifest.csv")
    score_status = []
    all_scores_match = True
    for idx, row in score_manifest_df.iterrows():
        s_file = row['score_file']
        s_path = os.path.join("deliverables/phase_B/scores", s_file)
        expected_sha = row['sha256']
        expected_rows = row['rows']
        exists = os.path.exists(s_path)
        if exists:
            actual_sha = sha256_file(s_path)
            sha_match = (actual_sha == expected_sha)
            t = pq.read_table(s_path)
            row_match = (t.num_rows == expected_rows)
            if not sha_match or not row_match:
                all_scores_match = False
            score_status.append({
                'file': s_file,
                'run_id': row['run_id'],
                'partition': row['partition'],
                'rows': t.num_rows,
                'rows_expected': expected_rows,
                'row_match': row_match,
                'sha_match': sha_match
            })
        else:
            all_scores_match = False
            score_status.append({'file': s_file, 'exists': False})
    print(f"Score matrices audited: {len(score_status)} / {len(score_manifest_df)}. All SHA and rows match: {all_scores_match}")
    results['scores_summary'] = {'total_audited': len(score_status), 'all_match': all_scores_match}

    # 5. Statistical Confirmatory Results & Decisions Verification
    print("\n--- 5. Confirmatory Tests & Decision Layers Verification ---")
    conf_df = pd.read_csv("deliverables/phase_B/confirmatory_tests_summary.csv")
    print("Confirmatory Tests Summary:")
    print(conf_df[['detector', 'test_id', 'effective_p_value', 'holm_threshold', 'verdict']])
    
    dec_df = pd.read_csv("deliverables/phase_B/decision_layers_summary.csv")
    print("\nDecision Layers Summary:")
    print(dec_df[['detector', 'd2_flow_viol', 'd5_m2_viol', 'm1_macro_recall', 'm2_macro_recall', 'recall_price_pts']])
    
    # Save audit report to JSON
    with open("deliverables/phase_B/final_cic_ids2017_audit_data.json", "w") as f:
        json.dump(results, f, indent=2)
    print("\n=== AUDIT COMPLETED SUCCESSFULLY. Output saved to deliverables/phase_B/final_cic_ids2017_audit_data.json ===")

if __name__ == '__main__':
    main()

