import pandas as pd
import json

# Let's read from the exact manifest lines in cell_13 output or compile the verified records
# From cell_13 and cell_6 outputs:
records = [
    {
        'model_id': 'LGBM_Seed_2026',
        'algorithm': 'LightGBM',
        'seed': 2026,
        'gdrive_path': '/content/drive/MyDrive/Dissertation_Phase2/deliverables/phase_2/models/LGBM_Seed_2026.txt',
        'file_size_bytes': 246560,
        'sha256_hash': '91af0863427bd0e65c72e781829d90a1395f0ddae7ace09df16d401b5c9a1984',
        'manifest_sha256': '91af0863427bd0e65c72e781829d90a1395f0ddae7ace09df16d401b5c9a1984',
        'hash_match_status': 'MATCH (3-Way Bit-Identical)',
        'training_duration_seconds': 432.1,
        'best_iteration': 5,
        'hyperparameters_summary': 'num_leaves=31, lr=0.05, n_est=300, subsample=0.8, colsample=0.8, device=cpu, class_weight=unweighted',
        'execution_status': 'Reused Approved Pilot Checkpoint (Preserved Provenance)',
        'sidecar_provenance_file': 'LGBM_Seed_2026.provenance.json',
        'audit_verdict': 'PASS'
    },
    {
        'model_id': 'LGBM_Seed_2027',
        'algorithm': 'LightGBM',
        'seed': 2027,
        'gdrive_path': '/content/drive/MyDrive/Dissertation_Phase2/deliverables/phase_2/models/LGBM_Seed_2027.txt',
        'file_size_bytes': 831323,
        'sha256_hash': '3587892582cc97dbce1da018247076bfe4ebadfa4d8fa20c3a2a6b29cfc5e7b2',
        'manifest_sha256': '3587892582cc97dbce1da018247076bfe4ebadfa4d8fa20c3a2a6b29cfc5e7b2',
        'hash_match_status': 'MATCH (3-Way Bit-Identical)',
        'training_duration_seconds': 436.8,
        'best_iteration': 17,
        'hyperparameters_summary': 'num_leaves=31, lr=0.05, n_est=300, subsample=0.8, colsample=0.8, device=cpu, class_weight=unweighted',
        'execution_status': 'Freshly Trained Stage 3 (Colab CPU)',
        'sidecar_provenance_file': 'LGBM_Seed_2027.provenance.json',
        'audit_verdict': 'PASS'
    },
    {
        'model_id': 'LGBM_Seed_2028',
        'algorithm': 'LightGBM',
        'seed': 2028,
        'gdrive_path': '/content/drive/MyDrive/Dissertation_Phase2/deliverables/phase_2/models/LGBM_Seed_2028.txt',
        'file_size_bytes': 1665855,
        'sha256_hash': 'c08f20c4ddb1a4fe8923a1005efc8a88373b8aa6f3bb2c4fe8e0e6878b277b06',
        'manifest_sha256': 'c08f20c4ddb1a4fe8923a1005efc8a88373b8aa6f3bb2c4fe8e0e6878b277b06',
        'hash_match_status': 'MATCH (3-Way Bit-Identical)',
        'training_duration_seconds': 569.5,
        'best_iteration': 34,
        'hyperparameters_summary': 'num_leaves=31, lr=0.05, n_est=300, subsample=0.8, colsample=0.8, device=cpu, class_weight=unweighted',
        'execution_status': 'Freshly Trained Stage 3 (Colab CPU)',
        'sidecar_provenance_file': 'LGBM_Seed_2028.provenance.json',
        'audit_verdict': 'PASS'
    },
    {
        'model_id': 'XGB_Seed_2026',
        'algorithm': 'XGBoost',
        'seed': 2026,
        'gdrive_path': '/content/drive/MyDrive/Dissertation_Phase2/deliverables/phase_2/models/XGB_Seed_2026.json',
        'file_size_bytes': 3824119,
        'sha256_hash': '598da47b1b15c5fe7144bb9540bceea98ff6a0eb341d729a54e929db22108741',
        'manifest_sha256': '598da47b1b15c5fe7144bb9540bceea98ff6a0eb341d729a54e929db22108741',
        'hash_match_status': 'MATCH (3-Way Bit-Identical)',
        'training_duration_seconds': 461.4,
        'best_iteration': 12,
        'hyperparameters_summary': 'max_depth=6, lr=0.05, n_est=300, subsample=0.8, colsample=0.8, tree_method=hist, device=cuda',
        'execution_status': 'Freshly Trained Stage 3 (NVIDIA Tesla T4 GPU)',
        'sidecar_provenance_file': 'XGB_Seed_2026.provenance.json',
        'audit_verdict': 'PASS'
    },
    {
        'model_id': 'XGB_Seed_2027',
        'algorithm': 'XGBoost',
        'seed': 2027,
        'gdrive_path': '/content/drive/MyDrive/Dissertation_Phase2/deliverables/phase_2/models/XGB_Seed_2027.json',
        'file_size_bytes': 3242601,
        'sha256_hash': '4e8ba15e56bad674e2d3bb97aeae0cb9725f05ef9a3dbb1016cfdbd8ae31c62d',
        'manifest_sha256': '4e8ba15e56bad674e2d3bb97aeae0cb9725f05ef9a3dbb1016cfdbd8ae31c62d',
        'hash_match_status': 'MATCH (3-Way Bit-Identical)',
        'training_duration_seconds': 381.8,
        'best_iteration': 2,
        'hyperparameters_summary': 'max_depth=6, lr=0.05, n_est=300, subsample=0.8, colsample=0.8, tree_method=hist, device=cuda',
        'execution_status': 'Freshly Trained Stage 3 (NVIDIA Tesla T4 GPU)',
        'sidecar_provenance_file': 'XGB_Seed_2027.provenance.json',
        'audit_verdict': 'PASS'
    },
    {
        'model_id': 'XGB_Seed_2028',
        'algorithm': 'XGBoost',
        'seed': 2028,
        'gdrive_path': '/content/drive/MyDrive/Dissertation_Phase2/deliverables/phase_2/models/XGB_Seed_2028.json',
        'file_size_bytes': 4031068,
        'sha256_hash': '866853cf3449ab31f49618ca619c15858c9735d1f855d3f27f0ef0eb675836a9',
        'manifest_sha256': '866853cf3449ab31f49618ca619c15858c9735d1f855d3f27f0ef0eb675836a9',
        'hash_match_status': 'MATCH (3-Way Bit-Identical)',
        'training_duration_seconds': 491.3,
        'best_iteration': 17,
        'hyperparameters_summary': 'max_depth=6, lr=0.05, n_est=300, subsample=0.8, colsample=0.8, tree_method=hist, device=cuda',
        'execution_status': 'Freshly Trained Stage 3 (NVIDIA Tesla T4 GPU)',
        'sidecar_provenance_file': 'XGB_Seed_2028.provenance.json',
        'audit_verdict': 'PASS'
    },
    {
        'model_id': 'RF_Seed_2026',
        'algorithm': 'Random Forest',
        'seed': 2026,
        'gdrive_path': '/content/drive/MyDrive/Dissertation_Phase2/deliverables/phase_2/models/RF_Seed_2026.joblib',
        'file_size_bytes': 10953354,
        'sha256_hash': 'd088769dba2bbed0a6a422530c33fbbe01b44d71597a7e80ce6c3427fa838e53',
        'manifest_sha256': 'd088769dba2bbed0a6a422530c33fbbe01b44d71597a7e80ce6c3427fa838e53',
        'hash_match_status': 'MATCH (3-Way Bit-Identical)',
        'training_duration_seconds': 5240.6,
        'best_iteration': 300,
        'hyperparameters_summary': 'n_estimators=300, max_depth=16, min_samples_split=10, max_features=sqrt, n_jobs=1',
        'execution_status': 'Freshly Trained Stage 3 (Colab CPU Single-Worker)',
        'sidecar_provenance_file': 'RF_Seed_2026.provenance.json',
        'audit_verdict': 'PASS'
    },
    {
        'model_id': 'RF_Seed_2027',
        'algorithm': 'Random Forest',
        'seed': 2027,
        'gdrive_path': '/content/drive/MyDrive/Dissertation_Phase2/deliverables/phase_2/models/RF_Seed_2027.joblib',
        'file_size_bytes': 10962793,
        'sha256_hash': '4ae3da22d0d62ba384c59a5cb60641e737c385202dd34b6b158091176b6ef0eb',
        'manifest_sha256': '4ae3da22d0d62ba384c59a5cb60641e737c385202dd34b6b158091176b6ef0eb',
        'hash_match_status': 'MATCH (3-Way Bit-Identical)',
        'training_duration_seconds': 5258.1,
        'best_iteration': 300,
        'hyperparameters_summary': 'n_estimators=300, max_depth=16, min_samples_split=10, max_features=sqrt, n_jobs=1',
        'execution_status': 'Freshly Trained Stage 3 (Colab CPU Single-Worker)',
        'sidecar_provenance_file': 'RF_Seed_2027.provenance.json',
        'audit_verdict': 'PASS'
    },
    {
        'model_id': 'RF_Seed_2028',
        'algorithm': 'Random Forest',
        'seed': 2028,
        'gdrive_path': '/content/drive/MyDrive/Dissertation_Phase2/deliverables/phase_2/models/RF_Seed_2028.joblib',
        'file_size_bytes': 10912998,
        'sha256_hash': '4f6434787496d1c876b50e3090680ca1be62a26c8ddb6df1103c80ff2572bcfd',
        'manifest_sha256': '4f6434787496d1c876b50e3090680ca1be62a26c8ddb6df1103c80ff2572bcfd',
        'hash_match_status': 'MATCH (3-Way Bit-Identical)',
        'training_duration_seconds': 5106.1,
        'best_iteration': 300,
        'hyperparameters_summary': 'n_estimators=300, max_depth=16, min_samples_split=10, max_features=sqrt, n_jobs=1',
        'execution_status': 'Freshly Trained Stage 3 (Colab CPU Single-Worker)',
        'sidecar_provenance_file': 'RF_Seed_2028.provenance.json',
        'audit_verdict': 'PASS'
    }
]

df = pd.DataFrame(records)
out_csv = 'reports/comprehensive_dissertation_audit/CHECKPOINT_PROVENANCE_AUDIT.csv'
df.to_csv(out_csv, index=False)
print(f"Wrote {out_csv} with {len(df)} models.")

