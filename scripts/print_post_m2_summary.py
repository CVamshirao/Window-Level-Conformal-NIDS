import pandas as pd

df = pd.read_csv("reports/comprehensive_dissertation_audit/FINAL_POST_M2_MODEL_COMPARISON.csv")
print("=== POST M2 MODEL COMPARISON ===")
cols_to_show = ["model", "seed", "rule", "overall_accuracy", "macro_f1", "bot_recall", "slowloris_recall", "val_benign_far", "cal_clean_far", "cal_window_breaches", "cal_breach_rate"]
print(df[cols_to_show].to_string())

