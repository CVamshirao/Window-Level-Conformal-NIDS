import pandas as pd
import numpy as np
import math

channel_names = ["DOS-GOLDENEYE", "DOS-SLOWLORIS", "DOS-SLOWHTTPTEST", "FTP-BRUTE", "WEB", "BOT"]
channel_score_cols = [f"score_{c.lower().replace('-', '_')}" for c in channel_names]
K = len(channel_names)
alpha_joint = 0.01
delta_joint = 0.10
weights_raw = np.array([1.0, 1.0, 1.0, 3.0, 2.0, 1.0])
weights = weights_raw / np.sum(weights_raw)
alpha_c_uniform = alpha_joint / float(K) # 0.01 / 6 = 0.001667

contaminated_cal_windows = {
    "Tuesday_W22", "Wednesday_W23", "Thursday_W22",
    "Friday_W20", "Friday_W21", "Friday_W22"
}

for run_id, model_name in [("lightgbm_c1_seed_2026", "LightGBM"), ("xgboost_c2_seed_2026", "XGBoost"), ("random_forest_c3_seed_2026", "Random Forest")]:
    val_score_path = f"deliverables/phase_B/scores/{run_id}_val_scores.parquet"
    cal_score_path = f"deliverables/phase_B/scores/{run_id}_cal_scores.parquet"
    test_score_path = f"deliverables/phase_B/scores/{run_id}_test_scores.parquet"
    ho_score_path = f"deliverables/phase_B/scores/{run_id}_holdout_scores.parquet"

    df_val_sc = pd.read_parquet(val_score_path)
    df_cal_sc = pd.read_parquet(cal_score_path)
    df_test_sc = pd.read_parquet(test_score_path)
    df_ho_sc = pd.read_parquet(ho_score_path)

    val_benign = df_val_sc[df_val_sc["true_label"] == "BENIGN"]
    cal_benign = df_cal_sc[df_cal_sc["true_label"] == "BENIGN"]
    test_benign = df_test_sc[df_test_sc["true_label"] == "BENIGN"]

    # D2 thresholds
    d2_thresholds = {}
    for col in channel_score_cols:
        d2_thresholds[col] = float(np.quantile(cal_benign[col].values, 1.0 - alpha_c_uniform))

    # M1 thresholds
    cal_window_ids = sorted(df_cal_sc["window_id"].unique())
    m2_clean_cal_windows = [wid for wid in cal_window_ids if wid not in contaminated_cal_windows]
    m1_thresholds = {}
    for col in channel_score_cols:
        onsets_c = []
        for wid in m2_clean_cal_windows:
            w_b = cal_benign[cal_benign["window_id"] == wid]
            mb = len(w_b)
            if mb == 0: continue
            kb = int(math.floor(alpha_c_uniform * mb))
            s_sorted = np.sort(w_b[col].values)[::-1]
            onset = s_sorted[min(kb, len(s_sorted) - 1)]
            onsets_c.append(onset)
        m1_thresholds[col] = float(np.max(onsets_c))

    # M2 thresholds
    lambda_max = float(np.min(1.0 / weights))
    grid_lambda = np.linspace(0, lambda_max, 2000)
    path_quantiles = {}
    for ch_idx, col in enumerate(channel_score_cols):
        s_val = val_benign[col].values
        p_levels = np.clip(1.0 - grid_lambda * weights[ch_idx], 0.0, 1.0)
        path_quantiles[col] = np.quantile(s_val, p_levels)

    cal_lambda_stars = []
    for wid in m2_clean_cal_windows:
        w_b = cal_benign[cal_benign["window_id"] == wid]
        mb = len(w_b)
        if mb == 0: continue
        w_onsets = []
        for ch_idx, col in enumerate(channel_score_cols):
            kb = int(math.floor(alpha_c_uniform * mb))
            s_sorted = np.sort(w_b[col].values)[::-1]
            onset = s_sorted[min(kb, len(s_sorted) - 1)]
            w_onsets.append(onset)
        comp_mask = np.ones(len(grid_lambda), dtype=bool)
        for ch_idx, col in enumerate(channel_score_cols):
            comp_mask &= (path_quantiles[col] >= w_onsets[ch_idx])
        lambda_b_star = float(grid_lambda[comp_mask][-1]) if np.any(comp_mask) else 0.0
        cal_lambda_stars.append(lambda_b_star)

    j_m2 = int(math.floor(delta_joint * (len(cal_lambda_stars) + 1)))
    sorted_lambdas = sorted(cal_lambda_stars)
    lambda_hat = sorted_lambdas[max(0, j_m2 - 1)]
    m2_thresholds = {}
    for ch_idx, col in enumerate(channel_score_cols):
        p_val = max(0.0, 1.0 - lambda_hat * weights[ch_idx])
        m2_thresholds[col] = float(np.quantile(val_benign[col].values, p_val))

    # Holdout recalls
    ho_m1, ho_m2, ho_d2 = [], [], []
    for ch_idx, col in enumerate(channel_score_cols):
        camp = channel_names[ch_idx]
        camp_flows = df_ho_sc[df_ho_sc["true_label"] == camp]
        if len(camp_flows) > 0:
            rec_m1 = float(np.mean(camp_flows[col].values > m1_thresholds[col]))
            rec_m2 = float(np.mean(camp_flows[col].values > m2_thresholds[col]))
            rec_d2 = float(np.mean(camp_flows[col].values > d2_thresholds[col]))
            ho_m1.append(rec_m1)
            ho_m2.append(rec_m2)
            ho_d2.append(rec_d2)

    # Test recalls
    te_m1, te_m2, te_d2 = [], [], []
    for ch_idx, col in enumerate(channel_score_cols):
        camp = channel_names[ch_idx]
        camp_flows = df_test_sc[df_test_sc["true_label"] == camp]
        if len(camp_flows) > 0:
            rec_m1 = float(np.mean(camp_flows[col].values > m1_thresholds[col]))
            rec_m2 = float(np.mean(camp_flows[col].values > m2_thresholds[col]))
            rec_d2 = float(np.mean(camp_flows[col].values > d2_thresholds[col]))
            te_m1.append(rec_m1)
            te_m2.append(rec_m2)
            te_d2.append(rec_d2)

    print(f"=== {model_name} ===")
    print(f"  HOLDOUT: D2 = {np.mean(ho_d2)*100:.4f}% | M1 = {np.mean(ho_m1)*100:.4f}% | M2 = {np.mean(ho_m2)*100:.4f}%")
    print(f"  HOLDOUT Recall Price (D2 - M2) = {(np.mean(ho_d2) - np.mean(ho_m2))*100:.4f} pts (round: {round((np.mean(ho_d2) - np.mean(ho_m2))*100, 2)})")
    print(f"  HOLDOUT Delta (M1 - M2)        = {(np.mean(ho_m1) - np.mean(ho_m2))*100:.4f} pts")
    print(f"  TEST:    D2 = {np.mean(te_d2)*100:.4f}% | M1 = {np.mean(te_m1)*100:.4f}% | M2 = {np.mean(te_m2)*100:.4f}%")
    print(f"  TEST    Delta (D2 - M2)        = {(np.mean(te_d2) - np.mean(te_m2))*100:.4f} pts")
    print(f"  TEST    Delta (M1 - M2)        = {(np.mean(te_m1) - np.mean(te_m2))*100:.4f} pts")

