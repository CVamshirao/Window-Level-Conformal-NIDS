# CELL 13: Model-Specific Feature Importance Analysis (Distinct Native Metrics)
import os
import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

print('=' * 75)
print('=== CELL 13: DISTINCT MODEL-SPECIFIC FEATURE IMPORTANCE ANALYSIS ===')
print('=== (PRESERVING NATIVE METRIC DEFINITIONS ACROSS ARCHITECTURES) ===')
print('=' * 75)

FIG_IMPORTANCE_DIR = os.path.join(STORAGE_ROOT, 'results/publication_figures/feature_importance')
os.makedirs(FIG_IMPORTANCE_DIR, exist_ok=True)

if not trained_models:
    print('[Feature Importance Notice] No trained models available. Skipping feature importance.')
else:
    importance_records = []
    
    # 1. LightGBM: Native Total Gain across splits
    lgbm_primary = [m for m in trained_models.keys() if 'LGBM' in m and '2026' in m]
    if lgbm_primary:
        m_id = lgbm_primary[0]
        model = trained_models[m_id]['model']
        gains = model.feature_importance(importance_type='gain')
        for f_name, g_val in zip(FEATURE_COLS_73, gains):
            importance_records.append({
                'model_id': m_id,
                'algorithm': 'LightGBM',
                'feature': f_name,
                'native_metric_name': 'Gain',
                'native_metric_description': 'Total Gain of splits which use the feature',
                'importance_value': float(g_val)
            })
            
    # 2. XGBoost: Average Gain across splits
    xgb_primary = [m for m in trained_models.keys() if 'XGB' in m and '2026' in m]
    if xgb_primary:
        m_id = xgb_primary[0]
        model = trained_models[m_id]['model']
        score_dict = model.get_score(importance_type='gain')
        for idx, f_name in enumerate(FEATURE_COLS_73):
            f_key = f"f{idx}"
            avg_gain = score_dict.get(f_key, score_dict.get(f_name, 0.0))
            importance_records.append({
                'model_id': m_id,
                'algorithm': 'XGBoost',
                'feature': f_name,
                'native_metric_name': 'Average Gain',
                'native_metric_description': 'Average gain across splits using the feature (get_score(gain))',
                'importance_value': float(avg_gain)
            })
            
    # 3. Random Forest: Mean Decrease in Impurity (Gini MDI)
    rf_primary = [m for m in trained_models.keys() if 'RF' in m and '2026' in m]
    if rf_primary:
        m_id = rf_primary[0]
        model = trained_models[m_id]['model']
        mdi_values = model.feature_importances_
        for f_name, mdi_val in zip(FEATURE_COLS_73, mdi_values):
            importance_records.append({
                'model_id': m_id,
                'algorithm': 'Random Forest',
                'feature': f_name,
                'native_metric_name': 'Mean Decrease in Impurity',
                'native_metric_description': 'Mean Decrease in Gini Impurity (MDI)',
                'importance_value': float(mdi_val)
            })
            
    df_imp = pd.DataFrame(importance_records)
    out_csv = os.path.join(RESULTS_TABLES_DIR, 'STAGE_3_DISTINCT_FEATURE_IMPORTANCE.csv')
    df_imp.to_csv(out_csv, index=False)
    print(f"[Feature Importance Export] Complete importance records saved to: {out_csv}")
    
    # Architecture 1: LightGBM (Total Gain)
    df_lgb = df_imp[df_imp['algorithm'] == 'LightGBM'].sort_values('importance_value', ascending=False).head(20)
    if not df_lgb.empty:
        fig, ax = plt.subplots(figsize=(10, 8), dpi=600)
        y_pos = np.arange(len(df_lgb))
        ax.barh(y_pos, df_lgb['importance_value'].values[::-1], color='#1f77b4', edgecolor='black', lw=0.5)
        ax.set_yticks(y_pos)
        ax.set_yticklabels(df_lgb['feature'].values[::-1], fontsize=9)
        ax.set_xlabel('Total Split Gain', fontsize=11, fontweight='bold')
        ax.set_title('Top 20 Features — LightGBM (Seed 2026)\nNative Metric: Total Gain of Splits', fontsize=12, fontweight='bold')
        ax.grid(True, axis='x', alpha=0.3)
        plt.tight_layout()
        base_name = os.path.join(FIG_IMPORTANCE_DIR, 'FIGURE_FEATURE_IMPORTANCE_LIGHTGBM_GAIN')
        for fmt in ['png', 'pdf', 'svg']:
            plt.savefig(f"{base_name}.{fmt}", dpi=600 if fmt=='png' else None, bbox_inches='tight')
        plt.close()
        
    # Architecture 2: XGBoost (Average Gain)
    df_xgb = df_imp[df_imp['algorithm'] == 'XGBoost'].sort_values('importance_value', ascending=False).head(20)
    if not df_xgb.empty:
        fig, ax = plt.subplots(figsize=(10, 8), dpi=600)
        y_pos = np.arange(len(df_xgb))
        ax.barh(y_pos, df_xgb['importance_value'].values[::-1], color='#ff7f0e', edgecolor='black', lw=0.5)
        ax.set_yticks(y_pos)
        ax.set_yticklabels(df_xgb['feature'].values[::-1], fontsize=9)
        ax.set_xlabel('Average Split Gain', fontsize=11, fontweight='bold')
        ax.set_title('Top 20 Features — XGBoost (Seed 2026)\nNative Metric: Average Gain (get_score(gain))', fontsize=12, fontweight='bold')
        ax.grid(True, axis='x', alpha=0.3)
        plt.tight_layout()
        base_name = os.path.join(FIG_IMPORTANCE_DIR, 'FIGURE_FEATURE_IMPORTANCE_XGBOOST_AVG_GAIN')
        for fmt in ['png', 'pdf', 'svg']:
            plt.savefig(f"{base_name}.{fmt}", dpi=600 if fmt=='png' else None, bbox_inches='tight')
        plt.close()

    # Architecture 3: Random Forest (Gini MDI)
    df_rf = df_imp[df_imp['algorithm'] == 'Random Forest'].sort_values('importance_value', ascending=False).head(20)
    if not df_rf.empty:
        fig, ax = plt.subplots(figsize=(10, 8), dpi=600)
        y_pos = np.arange(len(df_rf))
        ax.barh(y_pos, df_rf['importance_value'].values[::-1], color='#2ca02c', edgecolor='black', lw=0.5)
        ax.set_yticks(y_pos)
        ax.set_yticklabels(df_rf['feature'].values[::-1], fontsize=9)
        ax.set_xlabel('Mean Decrease in Impurity (Gini)', fontsize=11, fontweight='bold')
        ax.set_title('Top 20 Features — Random Forest (Seed 2026)\nNative Metric: Mean Decrease in Impurity', fontsize=12, fontweight='bold')
        ax.grid(True, axis='x', alpha=0.3)
        plt.tight_layout()
        base_name = os.path.join(FIG_IMPORTANCE_DIR, 'FIGURE_FEATURE_IMPORTANCE_RF_GINI_MDI')
        for fmt in ['png', 'pdf', 'svg']:
            plt.savefig(f"{base_name}.{fmt}", dpi=600 if fmt=='png' else None, bbox_inches='tight')
        plt.close()

    print("[Figure Export] Saved separate feature importance charts (PNG 600-DPI, PDF, SVG) for LightGBM, XGBoost, and RF.")

print('[Cell 13 Finished] Feature importance analysis complete.')
