import json
import pandas as pd

df_perf = pd.read_csv("reports/comprehensive_dissertation_audit/FINAL_POST_M2_MODEL_COMPARISON.csv")
with open("reports/comprehensive_dissertation_audit/FINAL_M2_CALIBRATION_RESULTS.json", "r") as f:
    cal_data = json.load(f)

print("Columns in df_perf:", df_perf.columns.tolist())
print("Total rows:", len(df_perf))
print(df_perf.head())

