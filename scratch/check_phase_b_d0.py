import json

data = json.load(open('deliverables/phase_B/complete_evaluation_metrics.json'))
for m, v in data.items():
    d0 = v.get('holdout_evaluation', {}).get('d0_argmax', {})
    print(f"{m:26s} | Acc: {d0.get('accuracy'):.4f} | BalAcc: {d0.get('balanced_accuracy'):.4f} | MacroF1: {d0.get('macro_f1'):.4f} | MacroPrec: {d0.get('macro_precision'):.4f} | MacroRec: {d0.get('macro_recall'):.4f}")

