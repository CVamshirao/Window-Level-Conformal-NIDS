import json
import re
import pandas as pd

def load_cell_15_text():
    with open('extracted_colab_outputs/cell_15_metrics.txt', 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # Find the line containing the json string
    for line in lines:
        line_s = line.strip()
        if line_s.startswith('3: "') and line_s.endswith('"'):
            return json.loads(line_s[3:])
        elif line_s.startswith('"') and line_s.endswith('"') and len(line_s) > 100:
            return json.loads(line_s)
    
    # Fallback: join lines between ```json and ```
    raw = ''.join(lines)
    if '```json' in raw:
        part = raw.split('```json')[1].split('```')[0].strip()
        if part.startswith('3: '):
            part = part[3:].strip()
        return json.loads(part)
    raise ValueError("Could not find json string in cell_15_metrics.txt")

def main():
    text = load_cell_15_text()
    print("Decoded text length:", len(text))
    
    models = [
        ('LGBM_Seed_2026', 'LightGBM', 2026),
        ('LGBM_Seed_2027', 'LightGBM', 2027),
        ('LGBM_Seed_2028', 'LightGBM', 2028),
        ('XGB_Seed_2026', 'XGBoost', 2026),
        ('XGB_Seed_2027', 'XGBoost', 2027),
        ('XGB_Seed_2028', 'XGBoost', 2028),
        ('RF_Seed_2026', 'Random Forest', 2026),
        ('RF_Seed_2027', 'Random Forest', 2027),
        ('RF_Seed_2028', 'Random Forest', 2028),
    ]

    rows = []
    for mid, algo, seed in models:
        # Match validation block
        val_block_start = text.find(f"--- [VALIDATION] {mid}")
        if val_block_start == -1:
            print(f"Validation block not found for {mid}")
            continue
        # Find next block
        next_block = text.find("--- [", val_block_start + 10)
        val_block = text[val_block_start: next_block if next_block != -1 else len(text)]
        
        # Parse validation metrics
        acc_m = re.search(r"Accuracy:\s*([\d\.]+)\s*\|\s*Bal Acc:\s*([\d\.]+)\s*\|\s*Macro-F1:\s*([\d\.]+)\s*\|\s*Weighted-F1:\s*([\d\.]+)", val_block)
        val_acc, val_bal_acc, val_macro_f1, val_weighted_f1 = [float(x) for x in acc_m.groups()]
        
        ben_m = re.search(r"BENIGN \(Class 0\):\s*Prec=([\d\.]+),\s*Rec=([\d\.]+),\s*F1=([\d\.]+)\s*\(Support:\s*([\d,]+)\)", val_block)
        ben_prec, ben_rec, ben_f1 = [float(x) for x in ben_m.groups()[:3]]
        ben_sup = int(ben_m.group(4).replace(',', ''))
        
        bot_m = re.search(r"BOT\s*\(Class 6\):\s*Prec=([\d\.]+),\s*Rec=([\d\.]+),\s*F1=([\d\.]+)\s*\(Support:\s*([\d,]+)\)", val_block)
        bot_prec, bot_rec, bot_f1 = [float(x) for x in bot_m.groups()[:3]]
        bot_sup = int(bot_m.group(4).replace(',', ''))
        
        mean_p_m = re.search(r"Mean BOT Prob on BENIGN:\s*([\d\.]+)\s*\|\s*Mean BOT Prob on BOT:\s*([\d\.]+)", val_block)
        mean_p_ben, mean_p_bot = [float(x) for x in mean_p_m.groups()]
        
        # Match holdout block
        hold_block_start = text.find(f"--- [HOLDOUT] {mid}")
        if hold_block_start == -1:
            print(f"Holdout block not found for {mid}")
            continue
        next_hold_block = text.find("--- [", hold_block_start + 10)
        hold_block = text[hold_block_start: next_hold_block if next_hold_block != -1 else len(text)]
        
        h_acc_m = re.search(r"Accuracy:\s*([\d\.]+)\s*\|\s*Bal Acc:\s*([\d\.]+)\s*\|\s*Macro-F1:\s*([\d\.]+)\s*\|\s*Weighted-F1:\s*([\d\.]+)", hold_block)
        h_acc, h_bal_acc, h_macro_f1, h_weighted_f1 = [float(x) for x in h_acc_m.groups()]
        
        def parse_class_row(name, block):
            m = re.search(rf"{name}\s*:\s*Prec=([\d\.]+),\s*Rec=([\d\.]+),\s*F1=([\d\.]+)\s*\(Support:\s*([\d,]+)\)", block)
            if not m:
                raise ValueError(f"Failed to match class {name} in holdout block")
            return float(m.group(1)), float(m.group(2)), float(m.group(3)), int(m.group(4).replace(',', ''))
            
        ftp_p, ftp_r, ftp_f, ftp_s = parse_class_row("FTP-BRUTE", hold_block)
        slowloris_p, slowloris_r, slowloris_f, slowloris_s = parse_class_row("DOS-SLOWLORIS", hold_block)
        slowhttp_p, slowhttp_r, slowhttp_f, slowhttp_s = parse_class_row("DOS-SLOWHTTPTEST", hold_block)
        golden_p, golden_r, golden_f, golden_s = parse_class_row("DOS-GOLDENEYE", hold_block)
        web_p, web_r, web_f, web_s = parse_class_row("WEB", hold_block)
        bot_h_p, bot_h_r, bot_h_f, bot_h_s = parse_class_row("BOT", hold_block)
        
        best_iter_m = re.search(r"Best Iter:\s*(\d+)", val_block)
        best_iter = int(best_iter_m.group(1)) if best_iter_m else 0
        
        rows.append({
            'model_id': mid,
            'algorithm': algo,
            'seed': seed,
            'best_iteration': best_iter,
            'val_total_flows': 77429,
            'val_accuracy': val_acc,
            'val_balanced_acc': val_bal_acc,
            'val_macro_f1_present': val_macro_f1,
            'val_weighted_f1': val_weighted_f1,
            'val_benign_support': ben_sup,
            'val_benign_precision': ben_prec,
            'val_benign_recall': ben_rec,
            'val_benign_f1': ben_f1,
            'val_bot_support': bot_sup,
            'val_bot_precision': bot_prec,
            'val_bot_recall': bot_rec,
            'val_bot_f1': bot_f1,
            'val_mean_p_bot_given_benign': mean_p_ben,
            'val_mean_p_bot_given_bot': mean_p_bot,
            'holdout_total_flows': 6704,
            'holdout_accuracy': h_acc,
            'holdout_balanced_acc': h_bal_acc,
            'holdout_macro_f1_6attack': h_macro_f1,
            'holdout_weighted_f1': h_weighted_f1,
            'holdout_ftp_brute_precision': ftp_p,
            'holdout_ftp_brute_recall': ftp_r,
            'holdout_ftp_brute_f1': ftp_f,
            'holdout_slowloris_precision': slowloris_p,
            'holdout_slowloris_recall': slowloris_r,
            'holdout_slowloris_f1': slowloris_f,
            'holdout_slowhttp_precision': slowhttp_p,
            'holdout_slowhttp_recall': slowhttp_r,
            'holdout_slowhttp_f1': slowhttp_f,
            'holdout_goldeneye_precision': golden_p,
            'holdout_goldeneye_recall': golden_r,
            'holdout_goldeneye_f1': golden_f,
            'holdout_web_precision': web_p,
            'holdout_web_recall': web_r,
            'holdout_web_f1': web_f,
            'holdout_bot_precision': bot_h_p,
            'holdout_bot_recall': bot_h_r,
            'holdout_bot_f1': bot_h_f,
            'holdout_bot_support': bot_h_s,
            'failure_modes_identified': 'Validation BOT Recall 0.0% due to uncalibrated argmax under extreme natural prior (0.0904%); Holdout Slowloris recall depressed (56-67%) due to cross-protocol confusion with SlowHTTPTest; Holdout BOT recall <2.0% at discrete argmax tau=0.5 with 100% precision'
        })
        
    df = pd.DataFrame(rows)
    out_path = 'reports/comprehensive_dissertation_audit/MODEL_PERFORMANCE_AND_FAILURE_ANALYSIS.csv'
    df.to_csv(out_path, index=False)
    print(f"Successfully written {out_path} with {len(df)} rows.")

if __name__ == '__main__':
    main()

