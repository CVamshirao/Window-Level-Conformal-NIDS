#!/usr/bin/env python3
"""
Script: reconstruct_phase2_validation_metrics.py
Author: Independent Implementation Agent
Purpose: Reconstruct per-class confusion matrices and metrics from canonical Phase 2 validation score files.
Condition C1 Deliverable.
"""

import os
import glob
import json
import numpy as np
import pandas as pd

CLASS_NAMES = ['BENIGN', 'FTP-BRUTE', 'DOS-SLOWLORIS', 'DOS-SLOWHTTPTEST', 'DOS-GOLDENEYE', 'WEB', 'BOT']
PROB_COLS = ['score_benign', 'score_ftp_brute', 'score_dos_slowloris', 'score_dos_slowhttptest', 'score_dos_goldeneye', 'score_web', 'score_bot']

def reconstruct():
    val_files = sorted(glob.glob('deliverables/phase_B/scores/*val_scores.parquet'))
    results = {}
    
    print(f"Found {len(val_files)} validation score files.")
    
    for vf in val_files:
        model_name = os.path.basename(vf).replace('_val_scores.parquet', '')
        df = pd.read_parquet(vf)
        
        # In the evaluation pipeline, class_id == -1 (e.g. unmonitored PortScan) was excluded from 7-class metric evaluation
        df_eval = df[df['class_id'] != -1].copy()
        
        probs = df_eval[PROB_COLS].values
        preds = np.argmax(probs, axis=1)
        y_true = df_eval['class_id'].values
        
        cm = np.zeros((7, 7), dtype=int)
        for t, p in zip(y_true, preds):
            cm[t, p] += 1
            
        per_class = {}
        f1s, recalls, precisions = [], [], []
        
        for c_idx, c_name in enumerate(CLASS_NAMES):
            tp = int(cm[c_idx, c_idx])
            fn = int(np.sum(cm[c_idx, :]) - tp)
            fp = int(np.sum(cm[:, c_idx]) - tp)
            tn = int(len(y_true) - tp - fn - fp)
            support = int(np.sum(cm[c_idx, :]))
            
            prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
            rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
            f1 = 2 * prec * rec / (prec + rec) if (prec + rec) > 0 else 0.0
            
            per_class[c_name] = {
                'support': support,
                'tp': tp,
                'fp': fp,
                'fn': fn,
                'tn': tn,
                'precision': float(prec),
                'recall': float(rec),
                'f1': float(f1)
            }
            f1s.append(f1)
            recalls.append(rec)
            precisions.append(prec)
            
        macro_f1 = float(np.mean(f1s))
        macro_rec = float(np.mean(recalls))
        macro_prec = float(np.mean(precisions))
        acc = float(np.sum(preds == y_true) / len(y_true))
        
        results[model_name] = {
            'score_file': vf,
            'total_rows_in_file': len(df),
            'total_evaluated_rows': len(y_true),
            'unmonitored_rows_excluded': int(np.sum(df['class_id'] == -1)),
            'accuracy': acc,
            'macro_precision': macro_prec,
            'macro_recall': macro_rec,
            'macro_f1': macro_f1,
            'per_class': per_class,
            'confusion_matrix': cm.tolist()
        }
        
        print(f"Model: {model_name:30s} | Evaluated: {len(y_true):5d} | Acc: {acc:.6f} | Macro-F1: {macro_f1:.6f}")
        for c_name in ['BENIGN', 'BOT']:
            pc = per_class[c_name]
            print(f"   [{c_name:6s}] Supp: {pc['support']:5d} | TP: {pc['tp']:5d} | FP: {pc['fp']:5d} | FN: {pc['fn']:5d} | Prec: {pc['precision']:.4f} | Rec: {pc['recall']:.4f} | F1: {pc['f1']:.4f}")

    os.makedirs('audit_workspace/phase2_reconciliation', exist_ok=True)
    out_path = 'audit_workspace/phase2_reconciliation/reconstructed_validation_metrics.json'
    with open(out_path, 'w') as fp:
        json.dump(results, fp, indent=2)
    print(f"\nSaved detailed metrics and confusion matrices to {out_path}")
    return results

if __name__ == '__main__':
    reconstruct()
