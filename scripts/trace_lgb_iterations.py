import lightgbm as lgb
import json
import numpy as np
import pandas as pd
from sklearn.metrics import log_loss

with open("data/processed/partition_metadata.json", "r", encoding="utf-8") as f:
    part_meta = json.load(f)
feature_cols = part_meta["feature_cols"]

df_val = pd.read_parquet("data/processed/val.parquet")
val_mask_7 = df_val["class_id"] >= 0
X_val_7 = df_val.loc[val_mask_7, feature_cols]
y_val_7 = df_val.loc[val_mask_7, "class_id"].values

model = lgb.Booster(model_file="deliverables/phase_B/models/lightgbm_c1_seed_2026/model.txt")
total_iters = model.num_trees() // 7
print(f"Total iterations in saved model: {total_iters}")

for i in range(1, total_iters + 1):
    probs = model.predict(X_val_7, num_iteration=i)
    ll = log_loss(y_val_7, probs, labels=list(range(7)))
    preds = np.argmax(probs, axis=1)
    acc = np.mean(preds == y_val_7)
    print(f"Iter {i:2d}: Val LogLoss = {ll:.6f} | Val Acc = {acc:.6f}")
