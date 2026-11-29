import json
import numpy as np

with open('deliverables/phase_B/complete_evaluation_metrics.json') as f:
    eval_metrics = json.load(f)

seeds = [2026, 2027, 2028]
print("=== XGBOOST BASELINE (C2) ON HOLDOUT (D0 ARGMAX) ===")
macro_f1s = []
bot_recalls = []
accuracies = []
macro_recalls = []

for s in seeds:
    k = f'xgboost_c2_seed_{s}'
    d0 = eval_metrics[k]['holdout_evaluation']['d0_argmax']
    mf1 = d0['macro_f1']
    acc = d0['accuracy']
    mrec = d0['macro_recall']
    macro_f1s.append(mf1)
    accuracies.append(acc)
    macro_recalls.append(mrec)
    
    # check bot recall
    # In layer_performance D2 or PER_ATTACK_CLASS_METRICS or d0
    # Let's check holdout BOT recall
    # In D0, let's see how many bot were detected
    print(f"Seed {s}: Macro-F1 = {mf1:.6f}, Accuracy = {acc:.6f}, Macro-Recall = {mrec:.6f}")

print("\nStatistical summary (N=3):")
print(f"Macro-F1: Mean = {np.mean(macro_f1s):.6f}, Std (ddof=1) = {np.std(macro_f1s, ddof=1):.6f}, Min = {np.min(macro_f1s):.6f}, Max = {np.max(macro_f1s):.6f}")
print(f"Accuracy: Mean = {np.mean(accuracies):.6f}, Std (ddof=1) = {np.std(accuracies, ddof=1):.6f}, Min = {np.min(accuracies):.6f}, Max = {np.max(accuracies):.6f}")
print(f"Macro-Recall: Mean = {np.mean(macro_recalls):.6f}, Std (ddof=1) = {np.std(macro_recalls, ddof=1):.6f}, Min = {np.min(macro_recalls):.6f}, Max = {np.max(macro_recalls):.6f}")

