import json

with open("deliverables/phase_B/complete_evaluation_metrics.json") as f:
    d = json.load(f)

for model_id, m in d.items():
    print("=" * 65)
    print(f"Model: {model_id} ({m.get('architecture')}, {m.get('configuration')}, seed {m.get('seed')})")
    val = m.get("validation_evaluation", {})
    print(f"  Val Macro F1: {val.get('macro_f1', 0):.4f}, Accuracy: {val.get('accuracy', 0):.5f}, Bot F1: {val.get('per_class_f1', {}).get('BOT', 0):.4f}, Bot PR-AUC: {val.get('bot_pr_auc', 0):.4f}")
    
    holdout = m.get("holdout_evaluation", {})
    d0 = holdout.get("d0_argmax", {})
    print(f"  Holdout Metrics (6,665 monitored attack flows):")
    print(f"    {'D0 (Argmax)':12s}: Macro Recall={d0.get('macro_recall', 0):.4f}, Micro Recall={d0.get('micro_recall', 0):.4f}, Macro F1={d0.get('macro_f1', 0):.4f}")
    for reg, rdata in holdout.get("layer_performance", {}).items():
        print(f"    {reg:12s}: Macro Recall={rdata.get('macro_recall', 0):.4f}, Micro Recall={rdata.get('micro_recall', 0):.4f}, Macro F1={rdata.get('macro_f1', 0):.4f}")
    
    test_benign = m.get("test_benign_evaluation", {})
    print("  Test Benign Performance (702,570 flows, 44 windows):")
    for reg in ['D0', 'D1', 'D2', 'D4_M1', 'D5_M2']:
        bdata = test_benign.get(reg, {})
        v_rate = bdata.get('window_violation_rate', 0.0)
        v_wins = bdata.get('violated_windows', 0)
        tot_wins = bdata.get('total_windows', 44)
        fps = sum([ch.get('fp_count', 0) for ch in bdata.get('per_channel_fp', {}).values()])
        print(f"    {reg:12s}: Breach Rate={v_rate:.4f} ({v_wins}/{tot_wins}), Total FA Flows={fps}")
