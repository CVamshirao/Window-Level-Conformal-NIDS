import json
import numpy as np
import pandas as pd

print("=== Phase 1B: Exact Threshold False-Alarm Audit ===")

models = [
    {"id": "lightgbm_c1_seed_2026", "name": "LightGBM C1 (seed 2026)", "cal_tau_m1": 0.5}, # we will check calibrated tau
    {"id": "xgboost_c2_seed_2026", "name": "XGBoost C2 (seed 2026)", "cal_tau_m1": 0.5},
    {"id": "random_forest_c3_seed_2026", "name": "Random Forest C3 (seed 2026)", "cal_tau_m1": 0.5}
]

# Check if there is an M1 calibrated threshold recorded in regimes_evaluation_summary or similar
# In Phase B, M1 calibration for BOT:
# Let's inspect calibration scores to see the conformal threshold for k*=0, delta=0.05
# Under M1 union bound, alpha_bot = 0.05 / 6 = 0.008333, or if delta_c=0.05,
# quantile on B=14 windows. For B=14, ceil((14+1)*(1-0.05))=15, which is max over 14 windows.

recall_targets = [
    ("Baseline (tau=0.5)", 0.5, "fixed"),
    ("Recall 10%", 0.10, "target"),
    ("Recall 25%", 0.25, "target"),
    ("Recall 50%", 0.50, "target"),
    ("Recall 75%", 0.75, "target"),
    ("Recall 90%", 0.90, "target"),
    ("Recall 100% (All 366 flows)", 1.00, "target")
]

rows = []

for m in models:
    mid = m["id"]
    mname = m["name"]
    print(f"\nProcessing model: {mname}")
    
    df_ho = pd.read_parquet(f'deliverables/phase_B/scores/{mid}_holdout_scores.parquet')
    df_cal = pd.read_parquet(f'deliverables/phase_B/scores/{mid}_cal_scores.parquet')
    df_test = pd.read_parquet(f'deliverables/phase_B/scores/{mid}_test_scores.parquet')
    
    # Filter bot holdout scores
    bot_ho = df_ho[df_ho['true_label'].isin(['BOT', 'Botnet', 'Bot'])]['score_bot'].values
    n_bot = len(bot_ho)
    print(f"Total Botnet holdout flows: {n_bot}")
    
    # Filter benign cal and test
    cal_benign = df_cal[df_cal['true_label'] == 'BENIGN'][['score_bot', 'window_id']]
    test_benign = df_test[df_test['true_label'] == 'BENIGN'][['score_bot', 'window_id']]
    
    n_cal_benign = len(cal_benign)
    n_test_benign = len(test_benign)
    cal_windows = cal_benign['window_id'].unique()
    test_windows = test_benign['window_id'].unique()
    n_cal_win = len(cal_windows)
    n_test_win = len(test_windows)
    
    print(f"Cal benign flows: {n_cal_benign} across {n_cal_win} windows")
    print(f"Test benign flows: {n_test_benign} across {n_test_win} windows")
    
    # Compute calibrated conformal threshold M1 (max benign score across calibration windows for k*=0)
    # Per window max of score_bot in cal:
    cal_win_max = cal_benign.groupby('window_id')['score_bot'].max()
    # Conformal threshold at delta=0.05 with B=14: j = floor(delta*(B+1)) = floor(0.05*15) = 0 -> cannot reject any, so tau = max over all cal windows
    m1_conformal_tau = cal_win_max.max()
    
    current_targets = [
        ("M1 Conformal Calibrated", m1_conformal_tau, "conformal")
    ] + recall_targets
    
    # Sort bot scores descending
    bot_sorted = np.sort(bot_ho)[::-1]
    
    for label, val, kind in current_targets:
        if kind == "fixed" or kind == "conformal":
            tau = float(val)
            rec = float((bot_ho >= tau).sum() / n_bot)
            detected_cnt = int((bot_ho >= tau).sum())
        elif kind == "target":
            target_rec = val
            needed_k = int(np.ceil(target_rec * n_bot))
            # The threshold required to detect at least needed_k flows:
            tau = float(bot_sorted[needed_k - 1])
            rec = float((bot_ho >= tau).sum() / n_bot)
            detected_cnt = int((bot_ho >= tau).sum())
            
        # Count false alarms in cal
        cal_fa_mask = (cal_benign['score_bot'] >= tau)
        cal_fa_count = int(cal_fa_mask.sum())
        cal_fpr = float(cal_fa_count / n_cal_benign)
        
        # Breached cal windows
        cal_fa_by_win = cal_benign[cal_fa_mask].groupby('window_id').size()
        cal_breached_win_count = int(len(cal_fa_by_win))
        cal_window_breach_rate = float(cal_breached_win_count / n_cal_win)
        
        # Count false alarms in test
        test_fa_mask = (test_benign['score_bot'] >= tau)
        test_fa_count = int(test_fa_mask.sum())
        test_fpr = float(test_fa_count / n_test_benign)
        
        # Breached test windows
        test_fa_by_win = test_benign[test_fa_mask].groupby('window_id').size()
        test_breached_win_count = int(len(test_fa_by_win))
        test_window_breach_rate = float(test_breached_win_count / n_test_win)
        
        # Conformal budget compliance check (e.g. delta_budget = 0.05)
        conformal_compliant_cal = (cal_window_breach_rate <= 0.05)
        conformal_compliant_test = (test_window_breach_rate <= 0.05)
        
        rows.append({
            "model_id": mid,
            "model_name": mname,
            "evaluation_regime": label,
            "decision_threshold_tau": tau,
            "bot_detected_count": detected_cnt,
            "bot_total_count": n_bot,
            "bot_recall": rec,
            "cal_benign_flows": n_cal_benign,
            "cal_false_alarms": cal_fa_count,
            "cal_flow_fpr": cal_fpr,
            "cal_windows_total": n_cal_win,
            "cal_windows_breached": cal_breached_win_count,
            "cal_window_breach_rate": cal_window_breach_rate,
            "test_benign_flows": n_test_benign,
            "test_false_alarms": test_fa_count,
            "test_flow_fpr": test_fpr,
            "test_windows_total": n_test_win,
            "test_windows_breached": test_breached_win_count,
            "test_window_breach_rate": test_window_breach_rate,
            "conformal_compliant_test_delta05": conformal_compliant_test
        })

df_res = pd.DataFrame(rows)
df_res.to_csv('deliverables/phase_B/PHASE_1B_THRESHOLD_FALSE_ALARM_AUDIT.csv', index=False)
df_res.to_csv('PHASE_1B_THRESHOLD_FALSE_ALARM_AUDIT.csv', index=False)
print("\nGenerated PHASE_1B_THRESHOLD_FALSE_ALARM_AUDIT.csv successfully.")

