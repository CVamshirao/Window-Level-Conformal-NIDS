# CELL 12: ROC and Precision–Recall Evaluation & Curve Generation
# (EXPLICIT EVALUATION ON WITHIN-BURST CAMPAIGN ATTACK-ONLY HOLDOUT: NO BENIGN TRAFFIC PRESENT)
import os
import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import roc_curve, auc, precision_recall_curve, average_precision_score

print('=' * 75)
print('=== CELL 12: SIX-ATTACK-CLASS ROC & PRECISION-RECALL CURVE EVALUATION ===')
print('=== (WITHIN-BURST CAMPAIGN HOLDOUT: 6 ATTACK CLASSES, 0 BENIGN FLOWS)  ===')
print('=' * 75)

FIG_ROC_PR_DIR = os.path.join(STORAGE_ROOT, 'results/publication_figures/roc_pr_curves')
os.makedirs(FIG_ROC_PR_DIR, exist_ok=True)

roc_pr_results = []
roc_curve_data = {}
pr_curve_data = {}

if not trained_models:
    print('[ROC/PR Notice] Trained models not available. Skipping ROC & Precision-Recall evaluation.')
else:
    target_partition_key = 'holdout' if 'holdout' in eval_datasets else 'validation'
    eval_data = eval_datasets[target_partition_key]
    X_eval = eval_data['X']
    y_eval = eval_data['y']
    
    SEVEN_CLASSES = [
        (0, 'BENIGN'),
        (1, 'FTP-BRUTE'),
        (2, 'DOS-SLOWLORIS'),
        (3, 'DOS-SLOWHTTPTEST'),
        (4, 'DOS-GOLDENEYE'),
        (5, 'WEB'),
        (6, 'BOT')
    ]
    
    present_classes = sorted(np.unique(y_eval))
    print(f"[Partition Profile] Evaluated Partition: '{target_partition_key}' | Rows: {len(y_eval):,}")
    print(f"[Partition Profile] Present Class IDs: {present_classes}")
    if 0 not in present_classes:
        print("  --> NOTICE: Class 0 (BENIGN) is completely ABSENT from this holdout partition.")
        print("  --> All One-vs-Rest ROC/PR curves strictly evaluate discrimination among the six attack types.")
    
    for model_id, m_dict in trained_models.items():
        model = m_dict['model']
        algo = m_dict['algorithm']
        best_iter = m_dict.get('best_iteration', None)
        
        if algo == 'LightGBM':
            probs = model.predict(X_eval, num_iteration=best_iter)
        elif algo == 'XGBoost':
            dmat = xgb.DMatrix(X_eval)
            if best_iter is not None and best_iter > 0:
                probs = model.predict(dmat, iteration_range=(0, best_iter + 1))
            else:
                probs = model.predict(dmat)
        elif algo == 'Random Forest':
            probs = model.predict_proba(X_eval)
            if probs.shape[1] < 7:
                fp = np.zeros((len(X_eval), 7), dtype=np.float64)
                for l_idx, c_id in enumerate(model.classes_):
                    fp[:, c_id] = probs[:, l_idx]
                probs = fp
        
        for c_id, c_name in SEVEN_CLASSES:
            y_bin = (y_eval == c_id).astype(int)
            n_pos = np.sum(y_bin)
            
            if n_pos == 0:
                roc_pr_results.append({
                    'model_id': model_id,
                    'algorithm': algo,
                    'class_id': c_id,
                    'class_name': c_name,
                    'present_in_partition': False,
                    'n_positives': 0,
                    'roc_auc': np.nan,
                    'pr_auc': np.nan,
                    'note': 'Class absent from within-burst campaign holdout'
                })
                continue
                
            y_score = probs[:, c_id]
            fpr, tpr, _ = roc_curve(y_bin, y_score)
            roc_auc_val = auc(fpr, tpr)
            
            precision, recall, _ = precision_recall_curve(y_bin, y_score)
            pr_auc_val = average_precision_score(y_bin, y_score)
            
            roc_pr_results.append({
                'model_id': model_id,
                'algorithm': algo,
                'class_id': c_id,
                'class_name': c_name,
                'present_in_partition': True,
                'n_positives': int(n_pos),
                'roc_auc': float(roc_auc_val),
                'pr_auc': float(pr_auc_val),
                'note': 'Six-attack-class OvR discrimination'
            })
            
            curve_key = f"{model_id}_{c_name}"
            roc_curve_data[curve_key] = (fpr, tpr, roc_auc_val)
            pr_curve_data[curve_key] = (recall, precision, pr_auc_val)
            
    df_roc_pr = pd.DataFrame(roc_pr_results)
    out_csv = os.path.join(RESULTS_TABLES_DIR, 'STAGE_3_MULTICLASS_ROC_PR_METRICS.csv')
    df_roc_pr.to_csv(out_csv, index=False)
    print(f"[Results Export] ROC/PR metrics exported to: {out_csv}")
    
    primary_models = [m for m in trained_models.keys() if '2026' in m]
    if primary_models:
        fig, axes = plt.subplots(1, 2, figsize=(14, 6), dpi=600)
        
        # A. ROC Curves
        ax_roc = axes[0]
        for c_id, c_name in SEVEN_CLASSES[1:]: # Skip absent Benign
            for m_id in primary_models:
                ck = f"{m_id}_{c_name}"
                if ck in roc_curve_data:
                    fpr, tpr, a_val = roc_curve_data[ck]
                    ax_roc.plot(fpr, tpr, label=f"{m_id.split('_')[0]}-{c_name} ({a_val:.3f})", lw=1.5)
        ax_roc.plot([0, 1], [0, 1], 'k--', lw=1, alpha=0.6)
        ax_roc.set_xlim([0.0, 1.0])
        ax_roc.set_ylim([0.0, 1.05])
        ax_roc.set_xlabel('False Positive Rate', fontsize=11)
        ax_roc.set_ylabel('True Positive Rate', fontsize=11)
        ax_roc.set_title('Six-Attack-Class OvR ROC Curves\n(Within-Burst Campaign Holdout: No Benign Traffic)', fontsize=12, fontweight='bold')
        ax_roc.grid(True, alpha=0.3)
        ax_roc.legend(fontsize=7, loc='lower right', ncol=2)
        
        # B. PR Curves
        ax_pr = axes[1]
        for c_id, c_name in SEVEN_CLASSES[1:]:
            for m_id in primary_models:
                ck = f"{m_id}_{c_name}"
                if ck in pr_curve_data:
                    rec, prec, p_val = pr_curve_data[ck]
                    ax_pr.plot(rec, prec, label=f"{m_id.split('_')[0]}-{c_name} (AP={p_val:.3f})", lw=1.5)
        ax_pr.set_xlim([0.0, 1.0])
        ax_pr.set_ylim([0.0, 1.05])
        ax_pr.set_xlabel('Recall', fontsize=11)
        ax_pr.set_ylabel('Precision', fontsize=11)
        ax_pr.set_title('Six-Attack-Class OvR Precision-Recall Curves\n(Within-Burst Campaign Holdout: No Benign Traffic)', fontsize=12, fontweight='bold')
        ax_pr.grid(True, alpha=0.3)
        ax_pr.legend(fontsize=7, loc='lower left', ncol=2)
        
        plt.tight_layout()
        base_fig_name = os.path.join(FIG_ROC_PR_DIR, 'FIGURE_SIX_ATTACK_CLASS_ROC_PR_CURVES')
        for fmt in ['png', 'pdf', 'svg']:
            plt.savefig(f"{base_fig_name}.{fmt}", dpi=600 if fmt=='png' else None, bbox_inches='tight')
        plt.close()
        print(f"[Figure Export] Publication ROC/PR curves saved to: {base_fig_name}.[png|pdf|svg]")

print('[Cell 12 Finished] Multiclass ROC and Precision-Recall analysis complete.')
