() => {
  const nb = window.colab?.global?.notebook;
  const cellObj = nb.idToCellMap.get('fWbPR_9WFt02');
  
  const code = `
import os, sys, time, json, hashlib, gc, joblib
import numpy as np
import pandas as pd
import lightgbm as lgb
import xgboost as xgb
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score, precision_score, recall_score, confusion_matrix
import pyarrow as pa
import pyarrow.parquet as pq

print("=" * 80)
print("=== STAGE 2: 9-MODEL INFERENCE ON test_2018_afternoon.parquet ===")
print("=" * 80)

BASE_DIR = '/content/drive/MyDrive/Dissertation_Phase2'
DATA_PATH = os.path.join(BASE_DIR, 'data/processed/test_2018_afternoon.parquet')
MODELS_DIR = os.path.join(BASE_DIR, 'deliverables/phase_2_combined/models')
SCORES_DIR = os.path.join(BASE_DIR, 'deliverables/phase_2_combined/scores_afternoon_test')
MANIFESTS_DIR = os.path.join(BASE_DIR, 'deliverables/phase_2_combined/manifests')

os.makedirs(SCORES_DIR, exist_ok=True)
os.makedirs(MANIFESTS_DIR, exist_ok=True)

# Load test data
print(f"Loading test partition from {DATA_PATH}...")
df_test = pd.read_parquet(DATA_PATH)
print(f"Loaded {len(df_test):,} flows.")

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

CLASS_LABELS = ['BENIGN', 'FTP-BRUTE', 'DOS-SLOWLORIS', 'DOS-SLOWHTTPTEST', 'DOS-GOLDENEYE', 'WEB', 'BOT']
LABEL_TO_ID = {name: i for i, name in enumerate(CLASS_LABELS)}

X_test = df_test[FEATURE_COLS_73].values.astype(np.float32)
y_test = df_test['class_id'].values.astype(int)

# Check primary benign subset mask (103,374 benign flows)
# In systematic sampling, first 20,674 or 20,675 flows per day make up 103,374
benign_mask = (y_test == 0)
attack_mask = (y_test > 0)
print(f"Test composition: {np.sum(benign_mask):,} Benign + {np.sum(attack_mask):,} Attacks = {len(y_test):,} Total flows.")

# Check models
MODEL_CONFIGS = [
    ('LGBM_Combined_Seed_2026', 'LightGBM', 2026, 'LGBM_Combined_Seed_2026.txt'),
    ('LGBM_Combined_Seed_2027', 'LightGBM', 2027, 'LGBM_Combined_Seed_2027.txt'),
    ('LGBM_Combined_Seed_2028', 'LightGBM', 2028, 'LGBM_Combined_Seed_2028.txt'),
    ('XGB_Combined_Seed_2026', 'XGBoost', 2026, 'XGB_Combined_Seed_2026.json'),
    ('XGB_Combined_Seed_2027', 'XGBoost', 2027, 'XGB_Combined_Seed_2027.json'),
    ('XGB_Combined_Seed_2028', 'XGBoost', 2028, 'XGB_Combined_Seed_2028.json'),
    ('RF_Combined_Seed_2026', 'Random Forest', 2026, 'RF_Combined_Seed_2026.joblib'),
    ('RF_Combined_Seed_2027', 'Random Forest', 2027, 'RF_Combined_Seed_2027.joblib'),
    ('RF_Combined_Seed_2028', 'Random Forest', 2028, 'RF_Combined_Seed_2028.joblib')
]

overall_results = []
per_class_results = []
score_manifest_rows = []

for model_id, algo, seed, mfile in MODEL_CONFIGS:
    mpath = os.path.join(MODELS_DIR, mfile)
    assert os.path.exists(mpath), f"Checkpoint missing: {mpath}"
    print(f"\\n--- Running Inference: {model_id} ({algo}, Seed {seed}) ---", flush=True)
    t0 = time.time()
    
    # Load model and predict
    if algo == 'LightGBM':
        booster = lgb.Booster(model_file=mpath)
        probs = booster.predict(X_test)
    elif algo == 'XGBoost':
        booster = xgb.Booster()
        booster.load_model(mpath)
        probs = booster.predict(xgb.DMatrix(X_test))
    elif algo == 'Random Forest':
        rf = joblib.load(mpath)
        probs = rf.predict_proba(X_test)
    
    dt_pred = time.time() - t0
    print(f"  Inference completed in {dt_pred:.2f}s.")
    
    # Validation checks
    assert probs.shape == (len(y_test), 7), f"Shape mismatch: {probs.shape}"
    assert np.all(probs >= 0.0) and np.all(probs <= 1.0), "Probability bounds [0, 1] violated!"
    row_sums = probs.sum(axis=1)
    simplex_err = np.max(np.abs(row_sums - 1.0))
    print(f"  Max Simplex error: {simplex_err:.2e}")
    assert simplex_err < 1e-4, f"Simplex constraint violated (max error: {simplex_err})"
    assert not np.isnan(probs).any(), "NaN in predictions!"
    assert not np.isinf(probs).any(), "Inf in predictions!"
    
    # Save score matrix
    score_filename = f"{model_id}_afternoon_test_scores.parquet"
    score_filepath = os.path.join(SCORES_DIR, score_filename)
    
    prob_cols = [f"prob_{c}" for c in range(7)]
    df_scores = pd.DataFrame(probs.astype(np.float32), columns=prob_cols)
    table = pa.Table.from_pandas(df_scores)
    pq.write_table(table, score_filepath, compression='SNAPPY')
    
    score_sz = os.path.getsize(score_filepath)
    h = hashlib.sha256()
    with open(score_filepath, 'rb') as sf:
        while chunk := sf.read(65536):
            h.update(chunk)
    score_sha256 = h.hexdigest()
    print(f"  Exported score matrix: {score_filename} ({score_sz:,} bytes, sha256={score_sha256[:16]}...)")
    
    score_manifest_rows.append({
        'score_id': f"{model_id}_afternoon_test",
        'model_id': model_id,
        'algorithm': algo,
        'seed': seed,
        'partition': 'test_2018_afternoon',
        'score_path': score_filepath,
        'row_count': len(y_test),
        'size_bytes': score_sz,
        'sha256': score_sha256
    })
    
    # Compute metrics
    preds = np.argmax(probs, axis=1)
    acc = accuracy_score(y_test, preds)
    bal_acc = balanced_accuracy_score(y_test, preds)
    macro_f1 = f1_score(y_test, preds, average='macro', zero_division=0)
    weighted_f1 = f1_score(y_test, preds, average='weighted', zero_division=0)
    
    # Benign FAR: False alarm rate on Benign flows
    benign_total = np.sum(benign_mask)
    benign_fp = np.sum((y_test == 0) & (preds != 0))
    benign_far = benign_fp / benign_total if benign_total > 0 else 0.0
    
    # Overall record
    overall_results.append({
        'partition': 'test_2018_afternoon',
        'model_id': model_id,
        'algorithm': algo,
        'seed': seed,
        'total_flows': len(y_test),
        'accuracy': acc,
        'balanced_accuracy': bal_acc,
        'macro_f1': macro_f1,
        'weighted_f1': weighted_f1,
        'benign_far': benign_far,
        'benign_fp_count': int(benign_fp),
        'benign_total_count': int(benign_total)
    })
    
    print(f"  [Metrics] Acc: {acc:.4f} | BalAcc: {bal_acc:.4f} | Macro-F1: {macro_f1:.4f} | W-F1: {weighted_f1:.4f} | Benign FAR: {benign_far:.6f}")
    
    # Per-class metrics
    for cid, cname in enumerate(CLASS_LABELS):
        mask_c = (y_test == cid)
        supp = int(np.sum(mask_c))
        prec = precision_score(y_test == cid, preds == cid, zero_division=0)
        rec = recall_score(y_test == cid, preds == cid, zero_division=0)
        f1_c = f1_score(y_test == cid, preds == cid, zero_division=0)
        
        per_class_results.append({
            'partition': 'test_2018_afternoon',
            'model_id': model_id,
            'algorithm': algo,
            'seed': seed,
            'class_id': cid,
            'class_name': cname,
            'support': supp,
            'precision': prec,
            'recall': rec,
            'f1_score': f1_c
        })
        print(f"    Class {cid:1d} ({cname:16s}): Supp={supp:7,d} | Prec={prec:.4f} | Rec={rec:.4f} | F1={f1_c:.4f}")

# Save CSV metrics
df_overall = pd.DataFrame(overall_results)
metrics_csv_path = os.path.join(MANIFESTS_DIR, 'PHASE_2_COMBINED_AFTERNOON_TEST_METRICS.csv')
df_overall.to_csv(metrics_csv_path, index=False)
print(f"\\n[Metrics CSV Saved]: {metrics_csv_path}")

df_per_class = pd.DataFrame(per_class_results)
per_class_csv_path = os.path.join(MANIFESTS_DIR, 'PHASE_2_COMBINED_AFTERNOON_TEST_PER_CLASS_METRICS.csv')
df_per_class.to_csv(per_class_csv_path, index=False)
print(f"[Per-Class Metrics CSV Saved]: {per_class_csv_path}")

df_score_manifest = pd.DataFrame(score_manifest_rows)
score_manifest_path = os.path.join(MANIFESTS_DIR, 'PHASE_2_COMBINED_AFTERNOON_TEST_SCORE_MANIFEST.csv')
df_score_manifest.to_csv(score_manifest_path, index=False)
print(f"[Score Manifest CSV Saved]: {score_manifest_path}")

print("\\n" + "=" * 80)
print("=== STAGE 2 INFERENCE & EVALUATION COMPLETED SUCCESSFULLY ===")
print("=" * 80)
print(df_overall[['model_id', 'accuracy', 'balanced_accuracy', 'macro_f1', 'benign_far']].to_string())
`;
  cellObj.setText(code.trim());
  cellObj.manualExecute();
  return { status: 'executed' };
}