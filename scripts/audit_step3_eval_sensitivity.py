import os
import sys
import json
import numpy as np
import pandas as pd
import lightgbm as lgb
from sklearn.metrics import confusion_matrix, classification_report, log_loss, f1_score, accuracy_score

with open("data/processed/partition_metadata.json", "r", encoding="utf-8") as f:
    part_meta = json.load(f)

feature_cols = part_meta["feature_cols"]
a7h_classes = part_meta["a7h_classes"]
class_names_8 = [k for k, v in sorted(a7h_classes.items(), key=lambda x: x[1])]

# 1. Arm A7-H
print("\n--- Arm A7-H (DoS Hulk) Evaluation ---")
df_holdout = pd.read_parquet("data/processed/holdout.parquet")
# Holdout contains DoS-Hulk!
print(f"Holdout norm_label counts:")
print(df_holdout["norm_label"].value_counts())

# In df_holdout, what are the class IDs for A7H?
# DoS-Hulk is class 7
df_holdout["class_id_a7h"] = [a7h_classes.get(lbl, -1) for lbl in df_holdout["norm_label"]]
mask_a7h = df_holdout["class_id_a7h"] >= 0
X_holdout_a7h = df_holdout.loc[mask_a7h, feature_cols]
y_holdout_a7h = df_holdout.loc[mask_a7h, "class_id_a7h"].values

model_a7h = lgb.Booster(model_file="deliverables/phase_B/models/lightgbm_a7h_seed_2026/model.txt")
probs_a7h = model_a7h.predict(X_holdout_a7h)
preds_a7h = np.argmax(probs_a7h, axis=1)

print("Arm A7-H Holdout Confusion Matrix (8 classes):")
cm_a7h = confusion_matrix(y_holdout_a7h, preds_a7h, labels=list(range(8)))
print(cm_a7h)
print("\nArm A7-H Holdout Classification Report:")
print(classification_report(y_holdout_a7h, preds_a7h, labels=list(range(8)), target_names=class_names_8, zero_division=0))

# 2. Arm C5 (Destination Port)
print("\n--- Arm C5 (Destination Port) Evaluation ---")
df_val = pd.read_parquet("data/processed/val.parquet")
feature_cols_c5 = feature_cols + ["Destination Port"]
val_mask_7 = df_val["class_id"] >= 0
X_val_c5 = df_val.loc[val_mask_7, feature_cols_c5]
y_val_7 = df_val.loc[val_mask_7, "class_id"].values

model_c5 = lgb.Booster(model_file="deliverables/phase_B/models/lightgbm_c5_seed_2026/model.txt")
probs_c5 = model_c5.predict(X_val_c5)
preds_c5 = np.argmax(probs_c5, axis=1)

print("Arm C5 Val Confusion Matrix (7 classes):")
cm_c5 = confusion_matrix(y_val_7, preds_c5, labels=list(range(7)))
print(cm_c5)

