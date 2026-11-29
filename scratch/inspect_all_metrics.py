import json
import pandas as pd
import numpy as np

# Load Phase B metrics
with open("deliverables/phase_B/complete_evaluation_metrics.json", "r") as f:
    b_data = json.load(f)

# Load Combined 2018 afternoon test metrics
comb_df = pd.read_csv("deliverables/phase_2_combined/manifests/PHASE_2_COMBINED_AFTERNOON_TEST_METRICS.csv")

print("=== COMBINED 2018 AFTERNOON TEST METRICS ===")
print(comb_df[["Algorithm", "Model_ID", "Seed", "Accuracy", "Balanced_Accuracy", "Macro_F1", "Weighted_F1", "Benign_FAR_Percent"]])

# Load Phase B holdout metrics from PER_ATTACK_CLASS_METRICS.csv or complete_evaluation_metrics.json
p_b_per_class = "deliverables/phase_B/PER_ATTACK_CLASS_METRICS.csv"
if os.path.exists(p_b_per_class):
    df_b_class = pd.read_csv(p_b_per_class)
    print("\n=== PHASE B PER-CLASS METRICS HEAD ===")
    print(df_b_class.head(15))

