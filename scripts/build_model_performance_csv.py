import re
import os
import pandas as pd

with open("extracted_colab_outputs/cell_15_metrics.txt", "r", encoding="utf-8") as f:
    text = f.read()

# Models list
models = [
    ("LGBM_Seed_2026", "LightGBM", 2026),
    ("LGBM_Seed_2027", "LightGBM", 2027),
    ("LGBM_Seed_2028", "LightGBM", 2028),
    ("XGB_Seed_2026", "XGBoost", 2026),
    ("XGB_Seed_2027", "XGBoost", 2027),
    ("XGB_Seed_2028", "XGBoost", 2028),
    ("RF_Seed_2026", "Random Forest", 2026),
    ("RF_Seed_2027", "Random Forest", 2027),
    ("RF_Seed_2028", "Random Forest", 2028)
]

records = []

# Parse validation metrics
for m_id, algo, seed in models:
    val_pattern = rf"--- \[VALIDATION\] {m_id} .*?---(.*?)--- \["
    val_match = re.search(val_pattern, text, re.DOTALL)
    if not val_match:
        # Check if last model in validation
        val_pattern = rf"--- \[VALIDATION\] {m_id} .*?---(.*?)=== PARTITION: CAMPAIGN HOLDOUT"
        val_match = re.search(val_pattern, text, re.DOTALL)
        
    val_block = val_match.group(1) if val_match else ""
    
    # Parse holdout metrics
    hold_pattern = rf"--- \[HOLDOUT\] {m_id} .*?---(.*?)--- \["
    hold_match = re.search(hold_pattern, text, re.DOTALL)
    if not hold_match:
        hold_pattern = rf"--- \[HOLDOUT\] {m_id} .*?---(.*?)(?:\[Results Export\]|\Z)"
        hold_match = re.search(hold_pattern, text, re.DOTALL)
    hold_block = hold_match.group(1) if hold_match else ""
    
    # Validation extraction
    val_acc = re.search(r"Accuracy:\s*([\d\.]+)", val_block)
    val_bal_acc = re.search(r"Bal Acc:\s*([\d\.]+)", val_block)
    val_macro_f1 = re.search(r"Macro-F1:\s*([\d\.]+)", val_block)
    val_weighted_f1 = re.search(r"Weighted-F1:\s*([\d\.]+)", val_block)
    
    val_benign_p = re.search(r"BENIGN.*?Prec=([\d\.]+)", val_block)
    val_benign_r = re.search(r"BENIGN.*?Rec=([\d\.]+)", val_block)
    val_benign_f1 = re.search(r"BENIGN.*?F1=([\d\.]+)", val_block)
    
    val_bot_p = re.search(r"BOT.*?Prec=([\d\.]+)", val_block)
    val_bot_r = re.search(r"BOT.*?Rec=([\d\.]+)", val_block)
    val_bot_f1 = re.search(r"BOT.*?F1=([\d\.]+)", val_block)
    
    val_bot_prob_benign = re.search(r"Mean BOT Prob on BENIGN:\s*([\d\.]+)", val_block)
    val_bot_prob_bot = re.search(r"Mean BOT Prob on BOT:\s*([\d\.]+)", val_block)
    
    # Holdout extraction
    hold_acc = re.search(r"Accuracy:\s*([\d\.]+)", hold_block)
    hold_bal_acc = re.search(r"Bal Acc:\s*([\d\.]+)", hold_block)
    hold_macro_f1 = re.search(r"Macro-F1:\s*([\d\.]+)", hold_block)
    hold_weighted_f1 = re.search(r"Weighted-F1:\s*([\d\.]+)", hold_block)
    
    hold_ftp_f1 = re.search(r"FTP-BRUTE.*?F1=([\d\.]+)", hold_block)
    hold_slowloris_f1 = re.search(r"DOS-SLOWLORIS.*?F1=([\d\.]+)", hold_block)
    hold_slowloris_r = re.search(r"DOS-SLOWLORIS.*?Rec=([\d\.]+)", hold_block)
    hold_slowhttp_f1 = re.search(r"DOS-SLOWHTTPTEST.*?F1=([\d\.]+)", hold_block)
    hold_slowhttp_r = re.search(r"DOS-SLOWHTTPTEST.*?Rec=([\d\.]+)", hold_block)
    hold_goldeneye_f1 = re.search(r"DOS-GOLDENEYE.*?F1=([\d\.]+)", hold_block)
    hold_web_f1 = re.search(r"WEB.*?F1=([\d\.]+)", hold_block)
    hold_bot_f1 = re.search(r"BOT.*?F1=([\d\.]+)", hold_block)
    hold_bot_r = re.search(r"BOT.*?Rec=([\d\.]+)", hold_block)
    hold_bot_p = re.search(r"BOT.*?Prec=([\d\.]+)", hold_block)
    
    rec = {
        "model_id": m_id,
        "algorithm": algo,
        "seed": seed,
        # Validation
        "val_total_flows": 77429,
        "val_accuracy": float(val_acc.group(1)) if val_acc else None,
        "val_balanced_acc": float(val_bal_acc.group(1)) if val_bal_acc else None,
        "val_macro_f1_present": float(val_macro_f1.group(1)) if val_macro_f1 else None,
        "val_weighted_f1": float(val_weighted_f1.group(1)) if val_weighted_f1 else None,
        "val_benign_support": 77359,
        "val_benign_precision": float(val_benign_p.group(1)) if val_benign_p else None,
        "val_benign_recall": float(val_benign_r.group(1)) if val_benign_r else None,
        "val_benign_f1": float(val_benign_f1.group(1)) if val_benign_f1 else None,
        "val_bot_support": 70,
        "val_bot_precision": float(val_bot_p.group(1)) if val_bot_p else None,
        "val_bot_recall": float(val_bot_r.group(1)) if val_bot_r else None,
        "val_bot_f1": float(val_bot_f1.group(1)) if val_bot_f1 else None,
        "val_mean_p_bot_given_benign": float(val_bot_prob_benign.group(1)) if val_bot_prob_benign else None,
        "val_mean_p_bot_given_bot": float(val_bot_prob_bot.group(1)) if val_bot_prob_bot else None,
        # Holdout
        "holdout_total_flows": 6704,
        "holdout_accuracy": float(hold_acc.group(1)) if hold_acc else None,
        "holdout_balanced_acc": float(hold_bal_acc.group(1)) if hold_bal_acc else None,
        "holdout_macro_f1_6attack": float(hold_macro_f1.group(1)) if hold_macro_f1 else None,
        "holdout_weighted_f1": float(hold_weighted_f1.group(1)) if hold_weighted_f1 else None,
        "holdout_ftp_brute_f1": float(hold_ftp_f1.group(1)) if hold_ftp_f1 else None,
        "holdout_slowloris_recall": float(hold_slowloris_r.group(1)) if hold_slowloris_r else None,
        "holdout_slowloris_f1": float(hold_slowloris_f1.group(1)) if hold_slowloris_f1 else None,
        "holdout_slowhttp_recall": float(hold_slowhttp_r.group(1)) if hold_slowhttp_r else None,
        "holdout_slowhttp_f1": float(hold_slowhttp_f1.group(1)) if hold_slowhttp_f1 else None,
        "holdout_goldeneye_f1": float(hold_goldeneye_f1.group(1)) if hold_goldeneye_f1 else None,
        "holdout_web_f1": float(hold_web_f1.group(1)) if hold_web_f1 else None,
        "holdout_bot_precision": float(hold_bot_p.group(1)) if hold_bot_p else None,
        "holdout_bot_recall": float(hold_bot_r.group(1)) if hold_bot_r else None,
        "holdout_bot_f1": float(hold_bot_f1.group(1)) if hold_bot_f1 else None,
        # Primary failure diagnostic
        "failure_modes_identified": (
            "Validation BOT Recall 0.0% due to uncalibrated argmax under 0.09% prior; "
            "Holdout Slowloris recall depressed by protocol confusion with SlowHTTPTest; "
            "Holdout BOT recall <2.0% at argmax tau=0.5"
        )
    }
    records.append(rec)

os.makedirs("reports/comprehensive_dissertation_audit", exist_ok=True)
df_out = pd.DataFrame(records)
out_csv = "reports/comprehensive_dissertation_audit/MODEL_PERFORMANCE_AND_FAILURE_ANALYSIS.csv"
df_out.to_csv(out_csv, index=False)
print(f"Saved {len(df_out)} model performance rows to {out_csv}")
print(df_out[['model_id', 'val_macro_f1_present', 'holdout_macro_f1_6attack', 'holdout_bot_recall', 'holdout_slowloris_recall']])

