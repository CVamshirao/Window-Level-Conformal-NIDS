"""
Complete Classification and Decision Layer Evaluation Engine.
Performs thorough evaluation of LightGBM, XGBoost, and Random Forest across seeds 2026, 2027, 2028:
- Validation partition evaluation (77,429 flows, Benign + Bot)
- Within-Burst Holdout evaluation (6 monitored classes, 6,665 flows) across D0, D1, D2, D4/M1, D5/M2
- Test partition benign false alarm evaluation (702,570 flows, 44 windows)
- Test partition unmonitored attack misattribution audit (289,757 flows)
- Full metrics: Acc, Bal Acc, Macro/Weighted Prec/Rec/F1, Per-class metrics, PR-AUC, Confusion Matrices.
"""

import os
import sys
import json
import math
import time
import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    precision_recall_fscore_support,
    confusion_matrix,
    precision_recall_curve,
    auc
)

sys.stdout.reconfigure(line_buffering=True)

def evaluate_all():
    print("=" * 85, flush=True)
    print("=== STARTING COMPLETE NIDS MODEL AUDIT AND EVALUATION ===", flush=True)
    print("=" * 85, flush=True)
    t0 = time.time()
    
    os.makedirs("MODEL_CONFUSION_MATRICES", exist_ok=True)
    os.makedirs("deliverables/phase_B", exist_ok=True)
    
    # 1. Load Partitions Metadata
    with open("data/processed/partition_metadata.json", "r", encoding="utf-8") as f:
        part_meta = json.load(f)
    primary_classes = part_meta["primary_classes"]
    # {BENIGN: 0, FTP-BRUTE: 1, DOS-SLOWLORIS: 2, DOS-SLOWHTTPTEST: 3, DOS-GOLDENEYE: 4, WEB: 5, BOT: 6}
    class_id_to_name = {v: k for k, v in primary_classes.items()}
    class_names_7 = [class_id_to_name[i] for i in range(7)]
    score_cols_7 = [f"score_{c.lower().replace('-', '_')}" for c in class_names_7]
    
    # Monitored attack channels (excluding BENIGN)
    monitored_channels = ["FTP-BRUTE", "DOS-SLOWLORIS", "DOS-SLOWHTTPTEST", "DOS-GOLDENEYE", "WEB", "BOT"]
    monitored_score_cols = [f"score_{c.lower().replace('-', '_')}" for c in monitored_channels]
    
    # Pre-registered constants
    alpha_joint = 0.01
    delta_joint = 0.10
    alpha_c_uniform = alpha_joint / 6.0 # 0.001667
    weights = np.array([3.0, 1.0, 1.0, 1.0, 2.0, 1.0]) / 9.0 # Severity weights
    contaminated_cal_windows = {
        "Tuesday_W22", "Wednesday_W23", "Thursday_W22",
        "Friday_W20", "Friday_W21", "Friday_W22"
    }

    primary_runs = [
        ("lightgbm_c1_seed_2026", "LightGBM", "C1", 2026),
        ("lightgbm_c1_seed_2027", "LightGBM", "C1", 2027),
        ("lightgbm_c1_seed_2028", "LightGBM", "C1", 2028),
        ("xgboost_c2_seed_2026", "XGBoost", "C2", 2026),
        ("xgboost_c2_seed_2027", "XGBoost", "C2", 2027),
        ("xgboost_c2_seed_2028", "XGBoost", "C2", 2028),
        ("random_forest_c3_seed_2026", "Random Forest", "C3", 2026),
        ("random_forest_c3_seed_2027", "Random Forest", "C3", 2027),
        ("random_forest_c3_seed_2028", "Random Forest", "C3", 2028),
    ]

    all_model_evaluations = {}
    per_attack_metrics_rows = []

    for run_id, arch, config, seed in primary_runs:
        print(f"\n" + "-" * 75, flush=True)
        print(f"EVALUATING MODEL: {run_id} ({arch}, Config {config}, Seed {seed})", flush=True)
        print("-" * 75, flush=True)
        
        # Load score matrices
        val_path = f"deliverables/phase_B/scores/{run_id}_val_scores.parquet"
        cal_path = f"deliverables/phase_B/scores/{run_id}_cal_scores.parquet"
        ho_path = f"deliverables/phase_B/scores/{run_id}_holdout_scores.parquet"
        test_path = f"deliverables/phase_B/scores/{run_id}_test_scores.parquet"
        
        df_val = pd.read_parquet(val_path)
        df_cal = pd.read_parquet(cal_path)
        df_ho = pd.read_parquet(ho_path)
        df_test = pd.read_parquet(test_path)
        
        # -------------------------------------------------------------
        # 1. THRESHOLD DERIVATION FOR DECISION LAYERS
        # -------------------------------------------------------------
        val_benign = df_val[df_val["true_label"] == "BENIGN"]
        cal_benign = df_cal[df_cal["true_label"] == "BENIGN"]
        test_benign = df_test[df_test["true_label"] == "BENIGN"]
        
        # Layer D1 (Validation-tuned)
        d1_thresholds = {}
        for col in monitored_score_cols:
            d1_thresholds[col] = float(np.quantile(val_benign[col].values, 1.0 - alpha_c_uniform))
            
        # Layer D2 (Flow Conformal)
        d2_thresholds = {}
        n_cal_b = len(cal_benign)
        q_level = min(1.0, math.ceil((n_cal_b + 1) * (1.0 - alpha_c_uniform)) / n_cal_b)
        for col in monitored_score_cols:
            d2_thresholds[col] = float(np.quantile(cal_benign[col].values, q_level))
            
        # Clean calibration windows (D14)
        cal_window_ids = sorted(df_cal["window_id"].unique())
        clean_cal_windows = [wid for wid in cal_window_ids if wid not in contaminated_cal_windows]
        B_clean = len(clean_cal_windows) # 14
        
        # Layer D4 = M1 (Per-Type Window CRC)
        m1_thresholds = {}
        for col in monitored_score_cols:
            onsets_c = []
            for wid in clean_cal_windows:
                w_b = cal_benign[cal_benign["window_id"] == wid]
                mb = len(w_b)
                if mb == 0: continue
                kb = int(math.floor(alpha_c_uniform * mb))
                s_sorted = np.sort(w_b[col].values)[::-1]
                onset = s_sorted[min(kb, len(s_sorted) - 1)]
                onsets_c.append(onset)
            m1_thresholds[col] = float(np.max(onsets_c))
            
        # Layer D5 = M2 (Joint-Path Window CRC)
        lambda_max = float(np.min(1.0 / weights))
        grid_lambda = np.linspace(0, lambda_max, 2000)
        path_quantiles = {}
        for ch_idx, col in enumerate(monitored_score_cols):
            s_val = val_benign[col].values
            p_levels = np.clip(1.0 - grid_lambda * weights[ch_idx], 0.0, 1.0)
            path_quantiles[col] = np.quantile(s_val, p_levels)
            
        cal_lambda_stars = []
        for wid in clean_cal_windows:
            w_b = cal_benign[cal_benign["window_id"] == wid]
            mb = len(w_b)
            if mb == 0: continue
            w_onsets = []
            for ch_idx, col in enumerate(monitored_score_cols):
                kb = int(math.floor(alpha_c_uniform * mb))
                s_sorted = np.sort(w_b[col].values)[::-1]
                onset = s_sorted[min(kb, len(s_sorted) - 1)]
                w_onsets.append(onset)
            comp_mask = np.ones(len(grid_lambda), dtype=bool)
            for ch_idx, col in enumerate(monitored_score_cols):
                comp_mask &= (path_quantiles[col] >= w_onsets[ch_idx])
            lambda_b_star = float(grid_lambda[comp_mask][-1]) if np.any(comp_mask) else 0.0
            cal_lambda_stars.append(lambda_b_star)
            
        j_m2 = int(math.floor(delta_joint * (len(cal_lambda_stars) + 1))) # 1
        sorted_lambdas = sorted(cal_lambda_stars)
        lambda_hat = sorted_lambdas[max(0, j_m2 - 1)]
        
        m2_thresholds = {}
        for ch_idx, col in enumerate(monitored_score_cols):
            p_val = max(0.0, 1.0 - lambda_hat * weights[ch_idx])
            m2_thresholds[col] = float(np.quantile(val_benign[col].values, p_val))

        # -------------------------------------------------------------
        # 2. VALIDATION PARTITION EVALUATION
        # -------------------------------------------------------------
        # Filter to evaluated primary classes (77,429 flows: BENIGN 77,359 + BOT 70)
        valid_mask_val = df_val["true_label"].isin(class_names_7)
        df_val_eval = df_val[valid_mask_val].copy()
        
        y_val_true_names = df_val_eval["true_label"].values
        y_val_true_ids = np.array([primary_classes[lbl] for lbl in y_val_true_names])
        val_scores_matrix = df_val_eval[score_cols_7].values
        y_val_pred_ids = np.argmax(val_scores_matrix, axis=1)
        
        val_acc = float(accuracy_score(y_val_true_ids, y_val_pred_ids))
        val_bal_acc = float(balanced_accuracy_score(y_val_true_ids, y_val_pred_ids))
        val_prec_m, val_rec_m, val_f1_m, _ = precision_recall_fscore_support(
            y_val_true_ids, y_val_pred_ids, average="macro", zero_division=0
        )
        val_prec_w, val_rec_w, val_f1_w, _ = precision_recall_fscore_support(
            y_val_true_ids, y_val_pred_ids, average="weighted", zero_division=0
        )
        
        # Per-class metrics on val
        val_prec_c, val_rec_c, val_f1_c, val_sup_c = precision_recall_fscore_support(
            y_val_true_ids, y_val_pred_ids, labels=range(7), average=None, zero_division=0
        )
        
        # Confusion matrix on val
        val_cm = confusion_matrix(y_val_true_ids, y_val_pred_ids, labels=range(7))
        val_cm_df = pd.DataFrame(val_cm, index=class_names_7, columns=class_names_7)
        val_cm_path = f"MODEL_CONFUSION_MATRICES/{run_id}_val_confusion_matrix.csv"
        val_cm_df.to_csv(val_cm_path)
        
        # PR-AUC for Bot on val (the only attack present)
        bot_col = "score_bot"
        y_val_bot_binary = (df_val_eval["true_label"] == "BOT").astype(int)
        precision_curve, recall_curve, _ = precision_recall_curve(y_val_bot_binary, df_val_eval[bot_col])
        val_bot_prauc = float(auc(recall_curve, precision_curve))
        
        print(f"  [Validation] Acc: {val_acc*100:.2f}%, Bal Acc: {val_bal_acc*100:.2f}%, Macro F1: {val_f1_m:.4f}, Bot PR-AUC: {val_bot_prauc:.4f}", flush=True)

        # -------------------------------------------------------------
        # 3. WITHIN-BURST HOLDOUT PARTITION EVALUATION
        # -------------------------------------------------------------
        # holdout contains 6 monitored classes (6,665 flows) + DoS Hulk (46,214 flows)
        ho_monitored_mask = df_ho["true_label"].isin(monitored_channels)
        df_ho_eval = df_ho[ho_monitored_mask].copy()
        
        y_ho_true_names = df_ho_eval["true_label"].values
        y_ho_true_ids = np.array([primary_classes[lbl] for lbl in y_ho_true_names])
        ho_scores_matrix = df_ho_eval[score_cols_7].values
        y_ho_pred_d0_ids = np.argmax(ho_scores_matrix, axis=1)
        
        # D0 (Argmax) evaluation on holdout
        ho_d0_acc = float(accuracy_score(y_ho_true_ids, y_ho_pred_d0_ids))
        ho_d0_bal_acc = float(balanced_accuracy_score(y_ho_true_ids, y_ho_pred_d0_ids))
        ho_d0_prec_m, ho_d0_rec_m, ho_d0_f1_m, _ = precision_recall_fscore_support(
            y_ho_true_ids, y_ho_pred_d0_ids, labels=range(1, 7), average="macro", zero_division=0
        )
        ho_d0_prec_w, ho_d0_rec_w, ho_d0_f1_w, _ = precision_recall_fscore_support(
            y_ho_true_ids, y_ho_pred_d0_ids, labels=range(1, 7), average="weighted", zero_division=0
        )
        
        # Confusion matrix for D0 on holdout (6 monitored classes + Benign predicted)
        ho_cm = confusion_matrix(y_ho_true_ids, y_ho_pred_d0_ids, labels=range(7))
        ho_cm_df = pd.DataFrame(ho_cm, index=class_names_7, columns=class_names_7)
        ho_cm_path = f"MODEL_CONFUSION_MATRICES/{run_id}_holdout_d0_confusion_matrix.csv"
        ho_cm_df.to_csv(ho_cm_path)

        # PR-AUC per monitored attack channel on holdout
        ho_prauc_per_channel = {}
        for col in monitored_score_cols:
            ch_name = [c for c in monitored_channels if f"score_{c.lower().replace('-', '_')}" == col][0]
            y_binary = (df_ho_eval["true_label"] == ch_name).astype(int)
            if y_binary.sum() > 0:
                p_c, r_c, _ = precision_recall_curve(y_binary, df_ho_eval[col].values)
                ho_prauc_per_channel[ch_name] = float(auc(r_c, p_c))
            else:
                ho_prauc_per_channel[ch_name] = 0.0

        # Layer-by-layer recall and per-class performance on holdout
        layer_thresholds = {
            "D1": d1_thresholds,
            "D2": d2_thresholds,
            "D4_M1": m1_thresholds,
            "D5_M2": m2_thresholds
        }
        
        holdout_layer_performance = {}
        for layer_name, th_dict in layer_thresholds.items():
            per_class_rec = {}
            for col in monitored_score_cols:
                ch_name = [c for c in monitored_channels if f"score_{c.lower().replace('-', '_')}" == col][0]
                ch_flows = df_ho_eval[df_ho_eval["true_label"] == ch_name]
                th = th_dict[col]
                n_tp = int(np.sum(ch_flows[col].values > th))
                n_sup = len(ch_flows)
                n_fn = n_sup - n_tp
                rec = n_tp / float(n_sup) if n_sup > 0 else 0.0
                per_class_rec[ch_name] = {
                    "support": n_sup,
                    "tp": n_tp,
                    "fn": n_fn,
                    "recall": float(rec),
                    "threshold": float(th),
                    "pr_auc": ho_prauc_per_channel.get(ch_name, 0.0)
                }
                
                # Append to PER_ATTACK_CLASS_METRICS
                per_attack_metrics_rows.append({
                    "model_id": run_id,
                    "architecture": arch,
                    "config": config,
                    "seed": seed,
                    "decision_layer": layer_name,
                    "partition": "HOLDOUT",
                    "attack_class": ch_name,
                    "support": n_sup,
                    "threshold": float(th),
                    "tp": n_tp,
                    "fp": "N/A (Holdout pure attack)",
                    "fn": n_fn,
                    "precision": "N/A",
                    "recall": float(rec),
                    "f1_score": "N/A",
                    "pr_auc": ho_prauc_per_channel.get(ch_name, 0.0)
                })
                
            macro_r = float(np.mean([v["recall"] for v in per_class_rec.values()]))
            holdout_layer_performance[layer_name] = {
                "macro_recall": macro_r,
                "per_class": per_class_rec
            }
            print(f"  [Holdout] Layer {layer_name:<5} Macro Recall: {macro_r*100:.2f}%", flush=True)

        # Also add D0 to per_attack_metrics_rows
        for ch_idx, col in enumerate(monitored_score_cols):
            ch_name = monitored_channels[ch_idx]
            cid = primary_classes[ch_name]
            ch_flows = df_ho_eval[df_ho_eval["true_label"] == ch_name]
            pred_ch = df_ho_eval[df_ho_eval.index.isin(ch_flows.index)]
            n_sup = len(ch_flows)
            n_tp = int(np.sum(y_ho_pred_d0_ids[df_ho_eval["true_label"] == ch_name] == cid))
            n_fn = n_sup - n_tp
            rec = n_tp / float(n_sup) if n_sup > 0 else 0.0
            per_attack_metrics_rows.append({
                "model_id": run_id,
                "architecture": arch,
                "config": config,
                "seed": seed,
                "decision_layer": "D0",
                "partition": "HOLDOUT",
                "attack_class": ch_name,
                "support": n_sup,
                "threshold": "Argmax",
                "tp": n_tp,
                "fp": "N/A",
                "fn": n_fn,
                "precision": "N/A",
                "recall": float(rec),
                "f1_score": "N/A",
                "pr_auc": ho_prauc_per_channel.get(ch_name, 0.0)
            })

        # -------------------------------------------------------------
        # 4. PRIMARY TEST PARTITION: BENIGN FALSE ALARMS & WINDOW BREACHES
        # -------------------------------------------------------------
        test_window_ids = sorted(df_test["window_id"].unique())
        test_b_rows = len(test_benign)
        
        test_benign_layer_results = {}
        for layer_name, th_dict in layer_thresholds.items():
            per_channel_fp = {}
            for col in monitored_score_cols:
                ch_name = [c for c in monitored_channels if f"score_{c.lower().replace('-', '_')}" == col][0]
                th = th_dict[col]
                fp_count = int(np.sum(test_benign[col].values > th))
                fpr = fp_count / float(test_b_rows)
                per_channel_fp[ch_name] = {
                    "fp_count": fp_count,
                    "fpr": float(fpr),
                    "threshold": float(th)
                }
                
            # Window violation census across 44 test windows
            win_viols = []
            for wid in test_window_ids:
                w_b = test_benign[test_benign["window_id"] == wid]
                mb = len(w_b)
                if mb == 0: continue
                w_viol = False
                for col in monitored_score_cols:
                    if np.sum(w_b[col].values > th_dict[col]) > alpha_c_uniform * mb:
                        w_viol = True
                        break
                win_viols.append(1 if w_viol else 0)
            win_viol_rate = float(np.mean(win_viols))
            
            test_benign_layer_results[layer_name] = {
                "window_violation_rate": win_viol_rate,
                "violated_windows": int(np.sum(win_viols)),
                "total_windows": len(win_viols),
                "per_channel_fp": per_channel_fp
            }
            print(f"  [Test Benign] Layer {layer_name:<5} Window Breach Rate: {win_viol_rate*100:.2f}% ({np.sum(win_viols)}/44 windows)", flush=True)

        # D0 Window violation on test benign
        d0_win_viols = []
        for wid in test_window_ids:
            w_b = test_benign[test_benign["window_id"] == wid]
            mb = len(w_b)
            if mb == 0: continue
            w_preds = np.argmax(w_b[score_cols_7].values, axis=1)
            w_viol = False
            for ch_idx, col in enumerate(monitored_score_cols):
                cid = primary_classes[monitored_channels[ch_idx]]
                if np.sum(w_preds == cid) > alpha_c_uniform * mb:
                    w_viol = True
                    break
            d0_win_viols.append(1 if w_viol else 0)
        d0_win_rate = float(np.mean(d0_win_viols))
        test_benign_layer_results["D0"] = {
            "window_violation_rate": d0_win_rate,
            "violated_windows": int(np.sum(d0_win_viols)),
            "total_windows": len(d0_win_viols)
        }

        # -------------------------------------------------------------
        # 5. TEST PARTITION UNMONITORED ATTACK MISATTRIBUTION AUDIT
        # -------------------------------------------------------------
        # 289,757 flows: PortScan 158558, DDoS 128027, SSH-Brute 3143, Infiltration 18, Heartbleed 11
        unmonitored_camps = ["PORTSCAN", "DDOS", "SSH-BRUTE", "INFILTRATION", "HEARTBLEED"]
        df_test_unmon = df_test[df_test["true_label"].isin(unmonitored_camps)].copy()
        
        unmon_audit = {}
        for camp in unmonitored_camps:
            df_c = df_test_unmon[df_test_unmon["true_label"] == camp]
            if len(df_c) == 0: continue
            
            c_scores = df_c[score_cols_7].values
            c_d0_preds = np.argmax(c_scores, axis=1)
            d0_pred_dist = {class_names_7[i]: int(np.sum(c_d0_preds == i)) for i in range(7)}
            
            # Layer D4/M1 firing rate on this unmonitored campaign
            m1_firing = np.zeros(len(df_c), dtype=bool)
            for col in monitored_score_cols:
                m1_firing |= (df_c[col].values > m1_thresholds[col])
            m1_fire_rate = float(np.mean(m1_firing))
            
            # Layer D5/M2 firing rate
            m2_firing = np.zeros(len(df_c), dtype=bool)
            for col in monitored_score_cols:
                m2_firing |= (df_c[col].values > m2_thresholds[col])
            m2_fire_rate = float(np.mean(m2_firing))
            
            unmon_audit[camp] = {
                "support": len(df_c),
                "d0_prediction_distribution": d0_pred_dist,
                "d4_m1_any_alert_rate": m1_fire_rate,
                "d5_m2_any_alert_rate": m2_fire_rate
            }
            print(f"  [Unmonitored] {camp:<12} ({len(df_c):,} flows): D0 Benign Frac = {d0_pred_dist['BENIGN']/len(df_c)*100:.1f}%, M1 Alert = {m1_fire_rate*100:.2f}%, M2 Alert = {m2_fire_rate*100:.2f}%", flush=True)

        all_model_evaluations[run_id] = {
            "model_id": run_id,
            "architecture": arch,
            "configuration": config,
            "seed": seed,
            "validation_evaluation": {
                "evaluated_flows": len(df_val_eval),
                "accuracy": val_acc,
                "balanced_accuracy": val_bal_acc,
                "macro_precision": val_prec_m,
                "macro_recall": val_rec_m,
                "macro_f1": val_f1_m,
                "weighted_precision": val_prec_w,
                "weighted_recall": val_rec_w,
                "weighted_f1": val_f1_w,
                "bot_pr_auc": val_bot_prauc,
                "per_class_f1": {class_names_7[i]: float(val_f1_c[i]) for i in range(7)},
                "per_class_recall": {class_names_7[i]: float(val_rec_c[i]) for i in range(7)},
                "per_class_precision": {class_names_7[i]: float(val_prec_c[i]) for i in range(7)}
            },
            "holdout_evaluation": {
                "evaluated_flows": len(df_ho_eval),
                "d0_argmax": {
                    "accuracy": ho_d0_acc,
                    "balanced_accuracy": ho_d0_bal_acc,
                    "macro_precision": ho_d0_prec_m,
                    "macro_recall": ho_d0_rec_m,
                    "macro_f1": ho_d0_f1_m,
                    "weighted_f1": ho_d0_f1_w
                },
                "pr_auc_per_channel": ho_prauc_per_channel,
                "layer_performance": holdout_layer_performance,
                "holdout_recall_price_d2_minus_m2": holdout_layer_performance["D2"]["macro_recall"] - holdout_layer_performance["D5_M2"]["macro_recall"],
                "holdout_delta_m1_minus_m2": holdout_layer_performance["D4_M1"]["macro_recall"] - holdout_layer_performance["D5_M2"]["macro_recall"],
                "holdout_drop_d2_minus_m1": holdout_layer_performance["D2"]["macro_recall"] - holdout_layer_performance["D4_M1"]["macro_recall"]
            },
            "test_benign_evaluation": test_benign_layer_results,
            "test_unmonitored_audit": unmon_audit
        }

    # Save summary JSON
    with open("deliverables/phase_B/complete_evaluation_metrics.json", "w", encoding="utf-8") as f:
        json.dump(all_model_evaluations, f, indent=2)
    print("\nSaved complete evaluation metrics to deliverables/phase_B/complete_evaluation_metrics.json", flush=True)

    # Save CSV
    df_metrics = pd.DataFrame(per_attack_metrics_rows)
    csv_path = "PER_ATTACK_CLASS_METRICS.csv"
    df_metrics.to_csv(csv_path, index=False)
    df_metrics.to_csv(os.path.join("deliverables/phase_B", csv_path), index=False)
    print(f"Saved {len(df_metrics)} rows to {csv_path}", flush=True)
    
    elapsed = time.time() - t0
    print(f"\nAll evaluations completed successfully in {elapsed:.2f}s!", flush=True)

if __name__ == "__main__":
    evaluate_all()

