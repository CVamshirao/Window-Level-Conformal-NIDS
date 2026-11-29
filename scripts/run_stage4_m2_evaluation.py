import os
import pyarrow.parquet as pq
import pandas as pd
import numpy as np
import json

scores_dir = "deliverables/phase_B/scores"

models = ["lightgbm_c1", "xgboost_c2", "random_forest_c3"]
seeds = [2026, 2027, 2028]

channel_names = [
    "FTP-BRUTE",
    "DOS-SLOWLORIS",
    "DOS-SLOWHTTPTEST",
    "DOS-GOLDENEYE",
    "WEB",
    "BOT"
]

channel_score_cols = [
    "score_ftp_brute",
    "score_dos_slowloris",
    "score_dos_slowhttptest",
    "score_dos_goldeneye",
    "score_web",
    "score_bot"
]

# Methodology weights: w = (3/9, 1/9, 1/9, 1/9, 2/9, 1/9)
weights = [3.0/9.0, 1.0/9.0, 1.0/9.0, 1.0/9.0, 2.0/9.0, 1.0/9.0]

# Risk parameters
alpha_joint = 0.01
alpha_c = alpha_joint / 6.0  # 0.0016666666666666668
delta_joint = 0.10

clean_windows = [
    "Friday_W19", "Monday_W19", "Monday_W20", "Monday_W21", "Monday_W22",
    "Thursday_W19", "Thursday_W20", "Thursday_W21", "Tuesday_W19", "Tuesday_W20",
    "Tuesday_W21", "Wednesday_W21", "Wednesday_W22", "Wednesday_W24"
]

def run_m2_evaluation():
    print("==========================================================================")
    print("=== EXECUTING METHOD M2 CONFORMAL CALIBRATION & INDEPENDENT EVALUATION ===")
    print("==========================================================================\n")
    
    calibration_results = []
    performance_comparison = []
    
    for m in models:
        for s in seeds:
            tag = f"{m}_seed_{s}"
            print(f"\n-------------------------------------------------------------")
            print(f"MODEL RUN: {tag}")
            print(f"-------------------------------------------------------------")
            
            # 1. Load Validation Scores for Benign Quantiles
            val_path = os.path.join(scores_dir, f"{tag}_val_scores.parquet")
            df_val = pq.read_table(val_path).to_pandas()
            df_val_benign = df_val[df_val["true_label"] == "BENIGN"]
            n_val_benign = len(df_val_benign)
            
            # Compute empirical quantile functions Q_c on validation benign
            val_scores_by_channel = [df_val_benign[col].values for col in channel_score_cols]
            
            # Helper: quantile function Q_c(p)
            # Under left-inverse infimum definition, np.quantile or empirical ecdf
            def get_threshold(c_idx, lam):
                prob_level = 1.0 - lam * weights[c_idx]
                prob_level = np.clip(prob_level, 0.0, 1.0)
                # use method='inverted_cdf' or standard linear
                return np.quantile(val_scores_by_channel[c_idx], prob_level, method="inverted_cdf")
            
            # 2. Load Calibration Scores and compute window-level statistics on 14 clean windows
            cal_path = os.path.join(scores_dir, f"{tag}_cal_scores.parquet")
            df_cal = pq.read_table(cal_path).to_pandas()
            df_cal_clean = df_cal[df_cal["window_id"].isin(clean_windows)]
            
            window_penalties = []
            window_details = {}
            
            for w_id in clean_windows:
                df_w = df_cal_clean[df_cal_clean["window_id"] == w_id]
                m_b = len(df_w)
                k_b_c = int(np.floor(alpha_c * m_b))
                
                channel_lambdas = []
                for c_idx, col in enumerate(channel_score_cols):
                    scores_w = np.sort(df_w[col].values)[::-1] # descending
                    # compliance onset Omega_{b,c} is (k_b_c + 1)-th largest score
                    # 0-indexed: index k_b_c
                    onset_idx = min(k_b_c, m_b - 1)
                    omega_bc = scores_w[onset_idx]
                    
                    # Find min lambda such that Q_c(1 - lambda * w_c) >= omega_bc
                    # Equivalently, fraction of validation scores strictly below omega_bc
                    p_star = np.mean(val_scores_by_channel[c_idx] < omega_bc)
                    # lambda_{b,c}^* = (1 - p_star) / w_c
                    lam_bc = (1.0 - p_star) / weights[c_idx]
                    channel_lambdas.append(lam_bc)
                    
                lambda_b = max(channel_lambdas)
                window_penalties.append(lambda_b)
                window_details[w_id] = {
                    "m_b": m_b,
                    "k_b_c": k_b_c,
                    "lambda_b": lambda_b,
                    "channel_lambdas": channel_lambdas
                }
                
            window_penalties = np.array(window_penalties)
            # Order statistic index: j = floor(delta_joint * (B + 1)) = floor(0.10 * 15) = 1
            # In 1-indexed descending order, j=1 is max(Lambda_b)
            # In ascending order, index is B - j = 14 - 1 = 13 (or max: Lambda_{(14)})
            sorted_penalties = np.sort(window_penalties)
            # To ensure at most floor(delta_joint * B) breaches: floor(0.10 * 14) = 1 breach allowed
            # lambda* = Lambda_{(14)} (0 breaches) or Lambda_{(13)} (1 breach)
            # Following conservative j=1 order statistic specification:
            lambda_star = np.max(window_penalties)
            
            # Compute calibrated channel thresholds theta_c(lambda*)
            calibrated_thresholds = [get_threshold(c_idx, lambda_star) for c_idx in range(6)]
            
            print(f"  [M2 Calibrated Lambda*]: {lambda_star:.6f}")
            print("  [Calibrated Channel Thresholds]:")
            for c_idx, cname in enumerate(channel_names):
                print(f"    - {cname:18s} (w={weights[c_idx]:.3f}): theta = {calibrated_thresholds[c_idx]:.6f}")
                
            cal_info = {
                "model": m,
                "seed": s,
                "lambda_star": float(lambda_star),
                "channel_thresholds": {channel_names[i]: float(calibrated_thresholds[i]) for i in range(6)},
                "window_penalties": [float(p) for p in sorted_penalties]
            }
            calibration_results.append(cal_info)
            
            # 3. Evaluate Calibrated Rule vs Default Argmax on Holdout
            holdout_path = os.path.join(scores_dir, f"{tag}_holdout_scores.parquet")
            df_holdout = pq.read_table(holdout_path).to_pandas()
            # Monitored holdout excludes DOS-HULK
            df_holdout_monitored = df_holdout[df_holdout["true_label"] != "DOS-HULK"].copy()
            n_holdout = len(df_holdout_monitored)
            
            # Score arrays for holdout
            holdout_scores_matrix = df_holdout_monitored[channel_score_cols].values
            holdout_benign_score = df_holdout_monitored["score_benign"].values
            holdout_true_labels = df_holdout_monitored["true_label"].values
            
            # Full 7-class score matrix for argmax
            full_holdout_scores = df_holdout_monitored[["score_benign"] + channel_score_cols].values
            
            # Rule 1: Default Argmax
            pred_indices_r1 = np.argmax(full_holdout_scores, axis=1) # 0=Benign, 1..6=Attacks
            all_classes = ["BENIGN"] + channel_names
            preds_r1 = [all_classes[idx] for idx in pred_indices_r1]
            
            # Rule 2: Calibrated M2 Multi-Threshold Rule
            # For each flow, check which channels exceed their calibrated threshold
            preds_r2 = []
            for row_idx in range(n_holdout):
                row_scores = holdout_scores_matrix[row_idx]
                exceeded = [c_idx for c_idx in range(6) if row_scores[c_idx] > calibrated_thresholds[c_idx]]
                if len(exceeded) == 0:
                    preds_r2.append("BENIGN")
                else:
                    # Pick channel with highest score among exceeded
                    best_c = exceeded[np.argmax(row_scores[exceeded])]
                    preds_r2.append(channel_names[best_c])
                    
            # 4. Evaluate False Alarm Rate on Benign Validation & Calibration
            # Rule 1 validation FAR
            val_scores_matrix = df_val_benign[channel_score_cols].values
            full_val_scores = df_val_benign[["score_benign"] + channel_score_cols].values
            val_r1_pred = np.argmax(full_val_scores, axis=1)
            val_r1_far = np.mean(val_r1_pred != 0)
            
            # Rule 2 validation FAR
            val_r2_alarms = np.any([val_scores_matrix[:, c] > calibrated_thresholds[c] for c in range(6)], axis=0)
            val_r2_far = np.mean(val_r2_alarms)
            
            # Calibration FAR across 14 clean windows
            cal_clean_scores = df_cal_clean[channel_score_cols].values
            cal_r2_alarms = np.any([cal_clean_scores[:, c] > calibrated_thresholds[c] for c in range(6)], axis=0)
            cal_r2_far = np.mean(cal_r2_alarms)
            
            # Window violation count on 14 calibration windows
            window_breaches = 0
            for w_id in clean_windows:
                df_w = df_cal_clean[df_cal_clean["window_id"] == w_id]
                w_scores = df_w[channel_score_cols].values
                w_alarms = np.any([w_scores[:, c] > calibrated_thresholds[c] for c in range(6)], axis=0)
                w_far = np.mean(w_alarms)
                if w_far > alpha_joint:
                    window_breaches += 1
            cal_breach_rate = window_breaches / len(clean_windows)
            
            # 5. Compute Detailed Metrics for Rule 1 vs Rule 2 on Holdout
            for r_name, p_list in [("Default Argmax", preds_r1), ("Calibrated M2", preds_r2)]:
                p_arr = np.array(p_list)
                total_detected = np.sum(p_arr != "BENIGN")
                total_missed = np.sum(p_arr == "BENIGN")
                
                # Per-class metrics
                class_metrics = {}
                prec_list = []
                rec_list = []
                f1_list = []
                
                for cname in channel_names:
                    tp = np.sum((holdout_true_labels == cname) & (p_arr == cname))
                    fp = np.sum((holdout_true_labels != cname) & (p_arr == cname))
                    fn = np.sum((holdout_true_labels == cname) & (p_arr != cname))
                    support = np.sum(holdout_true_labels == cname)
                    
                    prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
                    rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
                    f1 = (2 * prec * rec) / (prec + rec) if (prec + rec) > 0 else 0.0
                    
                    prec_list.append(prec)
                    rec_list.append(rec)
                    f1_list.append(f1)
                    class_metrics[cname] = {"prec": prec, "rec": rec, "f1": f1, "tp": tp, "fp": fp, "fn": fn, "support": support}
                    
                macro_prec = np.mean(prec_list)
                macro_rec = np.mean(rec_list)
                macro_f1 = np.mean(f1_list)
                overall_acc = np.mean(p_arr == holdout_true_labels)
                
                perf_entry = {
                    "model": m,
                    "seed": s,
                    "rule": r_name,
                    "overall_accuracy": overall_acc,
                    "macro_precision": macro_prec,
                    "macro_recall": macro_rec,
                    "macro_f1": macro_f1,
                    "bot_recall": class_metrics["BOT"]["rec"],
                    "bot_precision": class_metrics["BOT"]["prec"],
                    "bot_f1": class_metrics["BOT"]["f1"],
                    "slowloris_recall": class_metrics["DOS-SLOWLORIS"]["rec"],
                    "slowhttptest_recall": class_metrics["DOS-SLOWHTTPTEST"]["rec"],
                    "goldeneye_recall": class_metrics["DOS-GOLDENEYE"]["rec"],
                    "web_recall": class_metrics["WEB"]["rec"],
                    "ftp_recall": class_metrics["FTP-BRUTE"]["rec"],
                    "total_detected_attacks": int(total_detected),
                    "total_missed_attacks": int(total_missed),
                    "val_benign_far": val_r1_far if r_name == "Default Argmax" else val_r2_far,
                    "cal_clean_far": 0.0 if r_name == "Default Argmax" else cal_r2_far,
                    "cal_window_breaches": 0 if r_name == "Default Argmax" else window_breaches,
                    "cal_breach_rate": 0.0 if r_name == "Default Argmax" else cal_breach_rate
                }
                performance_comparison.append(perf_entry)
                
                print(f"    [{r_name:15s}] Acc: {overall_acc:.4f} | Macro-F1: {macro_f1:.4f} | Bot Rec: {class_metrics['BOT']['rec']:.4f} (TP={class_metrics['BOT']['tp']}/{class_metrics['BOT']['support']}) | Val FAR: {perf_entry['val_benign_far']:.4f}")
                
    # Save Results
    df_perf = pd.DataFrame(performance_comparison)
    out_perf_csv = "reports/comprehensive_dissertation_audit/FINAL_POST_M2_MODEL_COMPARISON.csv"
    df_perf.to_csv(out_perf_csv, index=False)
    print(f"\nSaved performance comparison CSV to: {out_perf_csv}")
    
    with open("reports/comprehensive_dissertation_audit/FINAL_M2_CALIBRATION_RESULTS.json", "w") as fp:
        json.dump(calibration_results, fp, indent=2)
    print("Saved M2 calibration JSON to: reports/comprehensive_dissertation_audit/FINAL_M2_CALIBRATION_RESULTS.json")

if __name__ == "__main__":
    run_m2_evaluation()

