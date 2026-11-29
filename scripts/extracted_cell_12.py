# CELL 11: Cross-Seed and Cross-Model Statistical Comparison
import os
import numpy as np
import pandas as pd

print('=' * 75)
print('=== CELL 11: CROSS-SEED & CROSS-MODEL STATISTICAL COMPARISON ===')
print('=' * 75)

eval_csv_path = os.path.join(RESULTS_TABLES_DIR, 'STAGE_3_PRIMARY_MODEL_EVALUATION.csv')
per_class_csv_path = os.path.join(RESULTS_TABLES_DIR, 'STAGE_3_PER_CLASS_DETAILED_METRICS.csv')

if not (os.path.exists(eval_csv_path) and os.path.exists(per_class_csv_path)):
    print('[Statistical Comparison Notice] Evaluation metrics not found. Deferred until Cell 10 execution.')
else:
    df_eval = pd.read_csv(eval_csv_path)
    df_per_class = pd.read_csv(per_class_csv_path)
    
    stat_records = []
    for part in df_eval['partition'].unique():
        part_df = df_eval[df_eval['partition'] == part]
        for algo in ['LightGBM', 'XGBoost', 'Random Forest']:
            algo_df = part_df[part_df['algorithm'] == algo]
            if algo_df.empty:
                continue
            rec = {
                'partition': part,
                'algorithm': algo,
                'seeds_count': len(algo_df)
            }
            for m in ['accuracy', 'balanced_accuracy', 'macro_f1', 'weighted_f1']:
                vals = algo_df[m].values
                m_mean = float(np.mean(vals))
                m_std = float(np.std(vals, ddof=1)) if len(vals) > 1 else 0.0
                cv = (m_std / m_mean * 100.0) if m_mean > 0 else 0.0
                rec[f'{m}_mean'] = m_mean
                rec[f'{m}_std'] = m_std
                rec[f'{m}_cv_pct'] = cv
                rec[f'{m}_formatted'] = f"{m_mean:.4f} ± {m_std:.4f}"
            stat_records.append(rec)
            
    df_stats = pd.DataFrame(stat_records)
    stat_csv_path = os.path.join(RESULTS_TABLES_DIR, 'STAGE_3_CROSS_SEED_STATISTICAL_COMPARISON.csv')
    df_stats.to_csv(stat_csv_path, index=False)
    print(f"[Results Export] Cross-seed statistical comparison saved to: {stat_csv_path}")
    print(df_stats[['partition', 'algorithm', 'macro_f1_formatted', 'weighted_f1_formatted']])

print('[Cell 11 Finished] Cross-seed statistical comparison complete.')
