# CELL 14: Publication-Quality Experimental Figures (600 DPI, Vector PDF & SVG)
import os
import matplotlib
import matplotlib.patches as patches
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix

print('=' * 75)
print('=== CELL 14: PUBLICATION-QUALITY FIGURE GENERATION SUITE ===')
print('=' * 75)

FIG_PUB_DIR = os.path.join(STORAGE_ROOT, 'results/publication_figures')
FIG_METH_DIR = os.path.join(FIG_PUB_DIR, 'methodology')
FIG_EMP_DIR = os.path.join(FIG_PUB_DIR, 'empirical')
for d in [FIG_PUB_DIR, FIG_METH_DIR, FIG_EMP_DIR]:
    os.makedirs(d, exist_ok=True)

# -------------------------------------------------------------------------
# SECTION A: AUTHORITATIVE METHODOLOGY DIAGRAMS (METHODOLOGY V3.2.3)
# (SAFE TO RUN PRE-TRAINING: 15-MIN WINDOWS, B=14 CLEAN, j=1, EXACT M2 SEQUENCE)
# -------------------------------------------------------------------------
print('[Figure Suite] Rendering authoritative methodology diagrams...')

# --- Figure 1: End-to-End AI-NIDS Framework ---
fig, ax = plt.subplots(figsize=(15, 7), dpi=600)
ax.set_xlim(0, 15)
ax.set_ylim(0, 7)
ax.axis('off')

b1 = patches.FancyBboxPatch((0.5, 3.8), 2.8, 2.5, boxstyle="round,pad=0.2", fc="#E3F2FD", ec="#1565C0", lw=2)
ax.add_patch(b1)
ax.text(1.9, 5.8, "Raw Network Traffic", ha="center", va="center", fontsize=11, fontweight="bold", color="#0D47A1")
ax.text(1.9, 4.8, "PCAP / ISCX Flow Captures\nDual Benchmark Corpora\nCIC-IDS2017 + CSE-CIC-IDS2018\nHigh-throughput network tap", ha="center", va="center", fontsize=8)

ax.annotate("", xy=(3.8, 5.0), xytext=(3.3, 5.0), arrowprops=dict(arrowstyle="->", lw=2, color="#1565C0"))

b2 = patches.FancyBboxPatch((3.9, 3.8), 3.2, 2.5, boxstyle="round,pad=0.2", fc="#FFF3E0", ec="#E65100", lw=2)
ax.add_patch(b2)
ax.text(5.5, 5.8, "Canonical Feature Pipeline", ha="center", va="center", fontsize=11, fontweight="bold", color="#BF360C")
ax.text(5.5, 4.8, "Canonical 73-Feature Alignment\nPorts Strictly Excluded (anti-leakage)\nFinite Pooled Median Imputation\nChronological Stream Sorting", ha="center", va="center", fontsize=8)

ax.annotate("", xy=(7.6, 5.0), xytext=(7.1, 5.0), arrowprops=dict(arrowstyle="->", lw=2, color="#E65100"))

b3 = patches.FancyBboxPatch((7.7, 3.8), 3.2, 2.5, boxstyle="round,pad=0.2", fc="#E8F5E9", ec="#2E7D32", lw=2)
ax.add_patch(b3)
ax.text(9.3, 5.8, "Supervised Multi-Class NIDS", ha="center", va="center", fontsize=11, fontweight="bold", color="#1B5E20")
ax.text(9.3, 4.8, "Frozen Ensembles (LGBM, XGB, RF)\nUnweighted Natural Class Prior\nPredicted Probabilities p_k(x)\nSeeds: 2026, 2027, 2028", ha="center", va="center", fontsize=8)

ax.annotate("", xy=(11.4, 5.0), xytext=(10.9, 5.0), arrowprops=dict(arrowstyle="->", lw=2, color="#2E7D32"))

b4 = patches.FancyBboxPatch((11.5, 3.8), 3.0, 2.5, boxstyle="round,pad=0.2", fc="#F3E5F5", ec="#6A1B9A", lw=2)
ax.add_patch(b4)
ax.text(13.0, 5.8, "Window Risk Control (M2)", ha="center", va="center", fontsize=11, fontweight="bold", color="#4A148C")
ax.text(13.0, 4.8, "Delta_W = 15-Minute Windows\nB = 14 Clean Calibration Windows\nJoint False Alarm Budget alpha=0.01\nWindow Violation Target delta=0.10", ha="center", va="center", fontsize=8)

b5 = patches.FancyBboxPatch((2.0, 0.8), 11.0, 2.2, boxstyle="round,pad=0.2", fc="#ECEFF1", ec="#37474F", lw=2)
ax.add_patch(b5)
ax.text(7.5, 2.3, "Operational Deployment & Bounded Risk Guarantees", ha="center", va="center", fontsize=11, fontweight="bold", color="#263238")
ax.text(7.5, 1.5, "Real-time 15-minute monitoring windows satisfy PAC-style false-alarm constraints.\nAlleviates SOC operator alert fatigue under temporal flow burstiness.\nGuarantees hold conditional on frozen model scores and window exchangeability.", ha="center", va="center", fontsize=9)

ax.annotate("", xy=(7.5, 3.0), xytext=(7.5, 3.8), arrowprops=dict(arrowstyle="->", lw=2, color="#37474F"))

plt.title("Figure 1: End-to-End AI-NIDS Architectural Pipeline (Methodology v3.2.3)", fontsize=13, fontweight="bold", pad=15)
for fmt in ['png', 'pdf', 'svg']:
    plt.savefig(f"{FIG_METH_DIR}/FIGURE_1_END_TO_END_AI_NIDS_FRAMEWORK.{fmt}", dpi=600 if fmt=='png' else None, bbox_inches='tight')
plt.close()

# --- Figure 5: M2 Window-Level Conformal Calibration Architecture (EXACT 5-STEP SEQUENCE) ---
fig, ax = plt.subplots(figsize=(15, 9), dpi=600)
ax.set_xlim(0, 15)
ax.set_ylim(0, 9)
ax.axis('off')

s1 = patches.FancyBboxPatch((0.5, 5.5), 4.2, 2.8, boxstyle="round,pad=0.2", fc="#E3F2FD", ec="#1565C0", lw=2)
ax.add_patch(s1)
ax.text(2.6, 7.8, "Step 1: Threshold Path Construction", ha="center", va="center", fontsize=11, fontweight="bold", color="#0D47A1")
ax.text(2.6, 6.6, "Derived from Validation Partition (df_val):\ntheta_c(lambda) = Q_c(1 - lambda * w_c)\nChannel weights: w_c >= 0, sum w_c = 1.0\nMonotonic parametric search path\nControls trade-off across attack channels", ha="center", va="center", fontsize=8.5)

ax.annotate("", xy=(5.2, 6.9), xytext=(4.7, 6.9), arrowprops=dict(arrowstyle="->", lw=2, color="#1565C0"))

s2 = patches.FancyBboxPatch((5.3, 5.5), 4.4, 2.8, boxstyle="round,pad=0.2", fc="#FFF3E0", ec="#E65100", lw=2)
ax.add_patch(s2)
ax.text(7.5, 7.8, "Step 2: Window Compliance Limits", ha="center", va="center", fontsize=11, fontweight="bold", color="#BF360C")
ax.text(7.5, 6.6, "Computed on B = 14 Clean Calibration Windows:\nDelta_W = 15 minutes (900s) per D14\nFor each window b in {1, ..., 14}:\nlambda_b* = sup { lambda in [0, 1] :\n  sum_c V_{b,c}(theta_c(lambda)) <= alpha_joint }", ha="center", va="center", fontsize=8.5)

ax.annotate("", xy=(10.2, 6.9), xytext=(9.7, 6.9), arrowprops=dict(arrowstyle="->", lw=2, color="#E65100"))

s3 = patches.FancyBboxPatch((10.3, 5.5), 4.2, 2.8, boxstyle="round,pad=0.2", fc="#E8F5E9", ec="#2E7D32", lw=2)
ax.add_patch(s3)
ax.text(12.4, 7.8, "Step 3: Order Statistic Selection", ha="center", va="center", fontsize=11, fontweight="bold", color="#1B5E20")
ax.text(12.4, 6.6, "Order Statistic Rank j:\nj = floor(delta_joint * (B + 1)) = floor(0.10 * 15) = 1\nSort window limits: lambda_(1)* <= ... <= lambda_(14)*\nCalibrated Parameter:\nlambda_hat = lambda_(1)* (Most Conservative)", ha="center", va="center", fontsize=8.5)

ax.annotate("", xy=(12.4, 4.4), xytext=(12.4, 5.5), arrowprops=dict(arrowstyle="->", lw=2, color="#2E7D32"))

s4 = patches.FancyBboxPatch((8.0, 1.2), 6.5, 2.8, boxstyle="round,pad=0.2", fc="#F3E5F5", ec="#6A1B9A", lw=2)
ax.add_patch(s4)
ax.text(11.25, 3.4, "Step 4: Final Channel Threshold Vector", ha="center", va="center", fontsize=11, fontweight="bold", color="#4A148C")
ax.text(11.25, 2.3, "Operational Channel Thresholds:\ntheta* = [ theta_1(lambda_hat), ..., theta_6(lambda_hat) ]\nApplied to all incoming 15-minute operational test windows.\nFlow classified as attack channel c iff p_c(x) > theta_c(lambda_hat).", ha="center", va="center", fontsize=8.5)

s5 = patches.FancyBboxPatch((0.5, 1.2), 7.0, 2.8, boxstyle="round,pad=0.2", fc="#ECEFF1", ec="#37474F", lw=2)
ax.add_patch(s5)
ax.text(4.0, 3.4, "Step 5: Conditional PAC Risk Guarantee", ha="center", va="center", fontsize=11, fontweight="bold", color="#263238")
ax.text(4.0, 2.2, "Under exchangeability of clean 15-minute calibration and test windows:\nP( P(False Alarm in W | Benign) <= alpha_joint ) >= 1 - delta_joint\nWith alpha_joint = 0.01 and delta_joint = 0.10.\nGuarantees false alarm budget compliance without asymptotic approximations.", ha="center", va="center", fontsize=8.5)

ax.annotate("", xy=(7.5, 2.6), xytext=(8.0, 2.6), arrowprops=dict(arrowstyle="->", lw=2, color="#37474F"))

plt.title("Figure 5: M2 Window-Level Conformal Calibration Architecture (Methodology v3.2.3)", fontsize=13, fontweight="bold", pad=15)
for fmt in ['png', 'pdf', 'svg']:
    plt.savefig(f"{FIG_METH_DIR}/FIGURE_5_M2_WINDOW_CONFORMAL_ARCHITECTURE.{fmt}", dpi=600 if fmt=='png' else None, bbox_inches='tight')
plt.close()

print(f"[Methodology Figures Rendered] Saved to: {FIG_METH_DIR}")

# -------------------------------------------------------------------------
# SECTION B: EMPIRICAL PERFORMANCE FIGURES (EXECUTED ONLY AFTER TRAINING)
# -------------------------------------------------------------------------
if not trained_models:
    print('[Figure Suite Notice] Trained models not loaded in memory.')
    print('Methodology architecture diagrams generated. Empirical figures will render automatically after training.')
else:
    print('[Figure Suite] Rendering empirical evaluation and confusion matrix figures...')
    CLASS_NAMES_7 = ['BENIGN', 'FTP-BRUTE', 'SLOWLORIS', 'SLOWHTTP', 'GOLDENEYE', 'WEB', 'BOT']
    
    # 1. Figure 6: Validation Confusion Matrices (2 Supported True Rows: Benign & Bot x 7 Predicted Cols)
    if 'validation' in eval_datasets:
        val_entry = eval_datasets['validation']
        X_val_m = val_entry['X']
        y_val_m = val_entry['y']
        
        primary_models = [('LGBM_Seed_2026', 'LightGBM'), ('XGB_Seed_2026', 'XGBoost'), ('RF_Seed_2026', 'Random Forest')]
        active_primary = [(mid, algo) for mid, algo in primary_models if mid in trained_models]
        
        if active_primary:
            fig, axes = plt.subplots(1, len(active_primary), figsize=(6 * len(active_primary), 4.5), dpi=600)
            if len(active_primary) == 1:
                axes = [axes]
                
            for idx, (mid, algo) in enumerate(active_primary):
                ax = axes[idx]
                m = trained_models[mid]['model']
                b_iter = trained_models[mid].get('best_iteration', None)
                if algo == 'LightGBM':
                    p = m.predict(X_val_m, num_iteration=b_iter)
                elif algo == 'XGBoost':
                    dm = xgb.DMatrix(X_val_m)
                    p = m.predict(dm, iteration_range=(0, b_iter+1)) if b_iter else m.predict(dm)
                elif algo == 'Random Forest':
                    p = m.predict_proba(X_val_m)
                    if p.shape[1] < 7:
                        fp = np.zeros((len(X_val_m), 7))
                        for li, ci in enumerate(m.classes_):
                            fp[:, ci] = p[:, li]
                        p = fp
                y_pred = np.argmax(p, axis=1)
                
                # Supported true classes on validation are [0, 6] (BENIGN, BOT)
                supported_classes = [0, 6]
                cm_2x7 = np.zeros((2, 7))
                for r_idx, c_true in enumerate(supported_classes):
                    mask = (y_val_m == c_true)
                    total_true = np.sum(mask)
                    for c_pred in range(7):
                        cm_2x7[r_idx, c_pred] = np.sum(y_pred[mask] == c_pred) / total_true if total_true > 0 else 0.0
                        
                im = ax.imshow(cm_2x7, cmap='Blues', vmin=0, vmax=1, aspect='auto')
                ax.set_xticks(range(7))
                ax.set_yticks(range(2))
                ax.set_xticklabels(CLASS_NAMES_7, rotation=45, ha='right', fontsize=8)
                ax.set_yticklabels(['BENIGN (0)', 'BOT (6)'], fontsize=9, fontweight='bold')
                ax.set_title(f"{algo} (Seed 2026)\nValidation Confusion Matrix (2 True x 7 Pred)", fontsize=11, fontweight='bold')
                ax.set_ylabel('True Label (Supported Rows)', fontsize=9)
                ax.set_xlabel('Predicted Label', fontsize=9)
                
                for r in range(2):
                    for c in range(7):
                        val_pct = cm_2x7[r, c] * 100
                        ax.text(c, r, f"{val_pct:.1f}%", ha='center', va='center',
                                color='white' if cm_2x7[r, c] > 0.5 else 'black', fontsize=8)
                                
            plt.tight_layout()
            base_fig6 = os.path.join(FIG_EMP_DIR, 'FIGURE_6_VALIDATION_CONFUSION_MATRICES')
            for fmt in ['png', 'pdf', 'svg']:
                plt.savefig(f"{base_fig6}.{fmt}", dpi=600 if fmt=='png' else None, bbox_inches='tight')
            plt.close()
            print(f"  [Rendered] {base_fig6}.[png|pdf|svg]")
            
    # 2. Figure 7: Holdout Confusion Matrices (6 True Attack Rows x 7 Predicted Cols)
    if 'holdout' in eval_datasets:
        ho_entry = eval_datasets['holdout']
        X_ho_m = ho_entry['X']
        y_ho_m = ho_entry['y']
        
        active_primary = [(mid, algo) for mid, algo in primary_models if mid in trained_models]
        if active_primary:
            fig, axes = plt.subplots(1, len(active_primary), figsize=(6 * len(active_primary), 5), dpi=600)
            if len(active_primary) == 1:
                axes = [axes]
                
            for idx, (mid, algo) in enumerate(active_primary):
                ax = axes[idx]
                m = trained_models[mid]['model']
                b_iter = trained_models[mid].get('best_iteration', None)
                if algo == 'LightGBM':
                    p = m.predict(X_ho_m, num_iteration=b_iter)
                elif algo == 'XGBoost':
                    dm = xgb.DMatrix(X_ho_m)
                    p = m.predict(dm, iteration_range=(0, b_iter+1)) if b_iter else m.predict(dm)
                elif algo == 'Random Forest':
                    p = m.predict_proba(X_ho_m)
                    if p.shape[1] < 7:
                        fp = np.zeros((len(X_ho_m), 7))
                        for li, ci in enumerate(m.classes_):
                            fp[:, ci] = p[:, li]
                        p = fp
                y_pred = np.argmax(p, axis=1)
                
                # True attack classes present on holdout are 1 to 6
                attack_classes = list(range(1, 7))
                cm_6x7 = np.zeros((6, 7))
                for r_idx, c_true in enumerate(attack_classes):
                    mask = (y_ho_m == c_true)
                    total_true = np.sum(mask)
                    for c_pred in range(7):
                        cm_6x7[r_idx, c_pred] = np.sum(y_pred[mask] == c_pred) / total_true if total_true > 0 else 0.0
                        
                im = ax.imshow(cm_6x7, cmap='Blues', vmin=0, vmax=1, aspect='auto')
                ax.set_xticks(range(7))
                ax.set_yticks(range(6))
                ax.set_xticklabels(CLASS_NAMES_7, rotation=45, ha='right', fontsize=8)
                ax.set_yticklabels(CLASS_NAMES_7[1:], fontsize=8, fontweight='bold')
                ax.set_title(f"{algo} (Seed 2026)\nHoldout Confusion Matrix (6 True x 7 Pred)", fontsize=11, fontweight='bold')
                ax.set_ylabel('True Attack Label (No Benign Present)', fontsize=9)
                ax.set_xlabel('Predicted Label (Inc. Benign False Dismissal)', fontsize=9)
                
                for r in range(6):
                    for c in range(7):
                        val_pct = cm_6x7[r, c] * 100
                        ax.text(c, r, f"{val_pct:.1f}%", ha='center', va='center',
                                color='white' if cm_6x7[r, c] > 0.5 else 'black', fontsize=7)
                                
            plt.tight_layout()
            base_fig7 = os.path.join(FIG_EMP_DIR, 'FIGURE_7_HOLDOUT_CONFUSION_MATRICES')
            for fmt in ['png', 'pdf', 'svg']:
                plt.savefig(f"{base_fig7}.{fmt}", dpi=600 if fmt=='png' else None, bbox_inches='tight')
            plt.close()
            print(f"  [Rendered] {base_fig7}.[png|pdf|svg]")

    # 3. Figure 8: Per-Class Precision, Recall, F1 Bar Charts (Validation)
    per_class_csv = os.path.join(RESULTS_TABLES_DIR, 'STAGE_3_PER_CLASS_DETAILED_METRICS.csv')
    if os.path.exists(per_class_csv):
        df_pc = pd.read_csv(per_class_csv)
        df_pc_val = df_pc[df_pc['partition'] == 'validation']
        
        fig, axes = plt.subplots(1, 3, figsize=(18, 5), dpi=600)
        metrics = [('recall', 'Recall (True Positive Rate)', '#1f77b4'),
                   ('precision', 'Precision', '#ff7f0e'),
                   ('f1_score', 'F1-Score', '#2ca02c')]
                   
        for ax_i, (met_col, met_name, col_hex) in enumerate(metrics):
            ax = axes[ax_i]
            x_pos = np.arange(len(CLASS_NAMES_7))
            width = 0.25
            
            for a_idx, algo in enumerate(['LightGBM', 'XGBoost', 'Random Forest']):
                a_df = df_pc_val[df_pc_val['algorithm'] == algo]
                means, errs = [], []
                for cid in range(7):
                    vals = a_df[a_df['class_id'] == cid][met_col].dropna().values
                    means.append(np.mean(vals) if len(vals) > 0 else 0.0)
                    errs.append(np.std(vals, ddof=1) if len(vals) > 1 else 0.0)
                    
                ax.bar(x_pos + (a_idx - 1) * width, means, width, yerr=errs, capsize=3, label=algo, alpha=0.85)
                
            ax.set_xticks(x_pos)
            ax.set_xticklabels(CLASS_NAMES_7, rotation=45, ha='right', fontsize=9)
            ax.set_ylim([0, 1.05])
            ax.set_title(met_name, fontsize=11, fontweight='bold')
            ax.grid(True, axis='y', alpha=0.3)
            if ax_i == 0:
                ax.legend(fontsize=8)
                
        plt.tight_layout()
        base_fig8 = os.path.join(FIG_EMP_DIR, 'FIGURE_8_PER_CLASS_METRICS_ERROR_BARS')
        for fmt in ['png', 'pdf', 'svg']:
            plt.savefig(f"{base_fig8}.{fmt}", dpi=600 if fmt=='png' else None, bbox_inches='tight')
        plt.close()
        print(f"  [Rendered] {base_fig8}.[png|pdf|svg]")
        
    # 4. Figure 9: Macro-F1 vs Weighted-F1 Comparison
    eval_csv_path = os.path.join(RESULTS_TABLES_DIR, 'STAGE_3_PRIMARY_MODEL_EVALUATION.csv')
    if os.path.exists(eval_csv_path):
        df_ev = pd.read_csv(eval_csv_path)
        fig, ax = plt.subplots(figsize=(10, 5), dpi=600)
        
        algo_order = ['LightGBM', 'XGBoost', 'Random Forest']
        x = np.arange(len(algo_order))
        w = 0.35
        
        mf1_means, mf1_errs = [], []
        wf1_means, wf1_errs = [], []
        
        for algo in algo_order:
            sub = df_ev[(df_ev['partition'] == 'validation') & (df_ev['algorithm'] == algo)]
            mf1_means.append(sub['macro_f1'].mean())
            mf1_errs.append(sub['macro_f1'].std(ddof=1) if len(sub) > 1 else 0.0)
            wf1_means.append(sub['weighted_f1'].mean())
            wf1_errs.append(sub['weighted_f1'].std(ddof=1) if len(sub) > 1 else 0.0)
            
        ax.bar(x - w/2, mf1_means, w, yerr=mf1_errs, capsize=4, label='Validation Macro-F1', color='#1f77b4', alpha=0.85)
        ax.bar(x + w/2, wf1_means, w, yerr=wf1_errs, capsize=4, label='Validation Weighted-F1', color='#2ca02c', alpha=0.85)
        
        ax.set_xticks(x)
        ax.set_xticklabels(algo_order, fontsize=10, fontweight='bold')
        ax.set_ylabel('F1 Score Metric', fontsize=11, fontweight='bold')
        ax.set_ylim([0.0, 1.05])
        ax.set_title('Macro-F1 vs Weighted-F1 Performance Comparison (Validation)', fontsize=12, fontweight='bold')
        ax.grid(True, axis='y', alpha=0.3)
        ax.legend(fontsize=9)
        
        plt.tight_layout()
        base_fig9 = os.path.join(FIG_EMP_DIR, 'FIGURE_9_MACRO_VS_WEIGHTED_F1')
        for fmt in ['png', 'pdf', 'svg']:
            plt.savefig(f"{base_fig9}.{fmt}", dpi=600 if fmt=='png' else None, bbox_inches='tight')
        plt.close()
        print(f"  [Rendered] {base_fig9}.[png|pdf|svg]")
        
    # 5. Figure 10: Wall-Clock Training Duration Comparison
    model_manifest_csv = os.path.join(MANIFESTS_DIR, 'PHASE_2_STAGE3_MODEL_MANIFEST.csv')
    if os.path.exists(model_manifest_csv):
        df_mm = pd.read_csv(model_manifest_csv)
        fig, ax = plt.subplots(figsize=(8, 5), dpi=600)
        
        algo_names = ['LightGBM', 'XGBoost', 'Random Forest']
        means, errs = [], []
        for algo in algo_names:
            durations = df_mm[df_mm['algorithm'] == algo]['training_duration_seconds'].values
            means.append(np.mean(durations) if len(durations) > 0 else 0.0)
            errs.append(np.std(durations, ddof=1) if len(durations) > 1 else 0.0)
            
        ax.bar(algo_names, means, yerr=errs, capsize=5, color=['#1f77b4', '#ff7f0e', '#2ca02c'], edgecolor='black', alpha=0.85)
        ax.set_ylabel('Wall-Clock Training Time (seconds)', fontsize=11, fontweight='bold')
        ax.set_title('Stage 3 Primary Model Training Durations (3.47M Rows)', fontsize=12, fontweight='bold')
        ax.grid(True, axis='y', alpha=0.3)
        for i, v in enumerate(means):
            ax.text(i, v + errs[i] + 1.0, f"{v:.1f}s", ha='center', fontweight='bold', fontsize=9)
            
        plt.tight_layout()
        base_fig10 = os.path.join(FIG_EMP_DIR, 'FIGURE_10_TRAINING_DURATIONS')
        for fmt in ['png', 'pdf', 'svg']:
            plt.savefig(f"{base_fig10}.{fmt}", dpi=600 if fmt=='png' else None, bbox_inches='tight')
        plt.close()
        print(f"  [Rendered] {base_fig10}.[png|pdf|svg]")

# Generate Figure Catalog Index Markdown
catalog_md_path = os.path.join(FIG_PUB_DIR, 'FIGURE_CATALOG_AND_INDEX.md')
catalog_lines = [
    "# PUBLICATION FIGURES CATALOG & DESCRIPTIVE INDEX",
    "",
    "**Project:** M.Tech Dissertation — Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  ",
    "**Standard:** NIDS Methodology Final v3.2.3 & Final Clarification Erratum  ",
    "**Image Standards:** High-Resolution (600 DPI PNG) + Vector Formats (PDF, SVG)  ",
    "",
    "## 1. Methodology & Architecture Suite",
    "- **Figure 1:** `FIGURE_1_END_TO_END_AI_NIDS_FRAMEWORK` — Complete streaming flow ingestion, canonical preprocessing, multi-class model inference, and M2 conformal calibration.",
    "- **Figure 5:** `FIGURE_5_M2_WINDOW_CONFORMAL_ARCHITECTURE` — 5-step conformal calibration sequence over 15-minute operational windows (B=14 clean windows, PAC guarantee).",
    "",
    "## 2. Empirical Performance Suite",
    "- **Figure 6:** `FIGURE_6_VALIDATION_CONFUSION_MATRICES` — Validation confusion matrices (2 supported true rows: Benign/Bot x 7 predicted columns).",
    "- **Figure 7:** `FIGURE_7_HOLDOUT_CONFUSION_MATRICES` — Holdout confusion matrices (6 true attack classes x 7 predicted columns).",
    "- **Figure 8:** `FIGURE_8_PER_CLASS_METRICS_ERROR_BARS` — Per-class precision, recall, and F1 across seeds with sample std error bars.",
    "- **Figure 9:** `FIGURE_9_MACRO_VS_WEIGHTED_F1` — Macro-F1 vs Weighted-F1 comparison across architectures.",
    "- **Figure 10:** `FIGURE_10_TRAINING_DURATIONS` — Wall-clock training duration comparison across 3.47M rows.",
    "- **Figure 11 / ROC-PR:** `FIGURE_SIX_ATTACK_CLASS_ROC_PR_CURVES` — Six-attack-class OvR ROC and Precision-Recall curves on campaign holdout.",
    "- **Figure 12 / Feature Importance:** Distinct native importance charts for LightGBM (Gain), XGBoost (Avg Gain), and Random Forest (Gini MDI)."
]
with open(catalog_md_path, 'w', encoding='utf-8') as cf:
    cf.write('\n'.join(catalog_lines))
print(f"[Catalog Export] Publication figures catalog written to: {catalog_md_path}")

print('[Cell 14 Finished] Publication figure suite complete.')
