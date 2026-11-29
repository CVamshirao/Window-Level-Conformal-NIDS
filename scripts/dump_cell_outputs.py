import json
import os

transcripts = [
    r"C:\Users\vamshi rao\.gemini\antigravity\brain\844822c2-6fa7-4afa-a5c3-13c4ea495c8e\.system_generated\logs\transcript_full.jsonl",
    r"C:\Users\vamshi rao\.gemini\antigravity\brain\d1c18248-75ad-4788-9f59-169a2b49fba6\.system_generated\logs\transcript_full.jsonl"
]

os.makedirs("extracted_colab_outputs", exist_ok=True)

found_keys = {}

for tp in transcripts:
    if not os.path.exists(tp):
        continue
    print(f"Reading {tp}...")
    with open(tp, 'r', encoding='utf-8') as f:
        for line in f:
            d = json.loads(line)
            c = d.get('content', '')
            if not isinstance(c, str):
                continue
            
            # Check if this content contains colab cell outputs
            markers = {
                "cell_5_ingestion": "=== PRIMARY PHASE 2 COMBINED DATASET INGESTION ===",
                "cell_5b_preflight": "=== RAM-ADAPTED HARDWARE, HOST RAM & ACCELERATOR PREFLIGHT ===",
                "cell_6_training_loop": "=== AUTHORIZED EXECUTION: COMMENCING PHASE 2 MODEL TRAINING PIPELINE ===",
                "cell_12_score_matrices": "=== CELL 7: INCREMENTAL CHUNKED SCORE MATRIX EXPORTER ===",
                "cell_13_manifest": "=== CELL 8: CRYPTOGRAPHIC MANIFEST GENERATOR & PIPELINE FINALIZATION ===",
                "cell_14_loading_prep": "=== CELL 9: MODEL LOADING AND EVALUATION PREPARATION ===",
                "cell_15_metrics": "=== CELL 10: COMPREHENSIVE MULTICLASS MODEL EVALUATION ===",
                "cell_16_cross_seed": "=== CELL 11: CROSS-SEED & CROSS-MODEL STATISTICAL COMPARISON ===",
                "cell_17_roc_pr": "=== CELL 12: SIX-ATTACK-CLASS ROC & PRECISION-RECALL CURVE EVALUATION ===",
                "cell_18_importance": "=== CELL 13: DISTINCT MODEL-SPECIFIC FEATURE IMPORTANCE ANALYSIS ===",
                "cell_19_figures": "=== CELL 14: PUBLICATION-QUALITY FIGURE GENERATION SUITE ===",
                "cell_20_summary": "=== CELL 15: FINAL RESULTS COMPILATION & EXECUTIVE SUMMARY ==="
            }
            
            for key, marker in markers.items():
                if marker in c:
                    # If this is longer than what we have, save it
                    if key not in found_keys or len(c) > len(found_keys[key]):
                        found_keys[key] = c

for k, v in found_keys.items():
    out_path = os.path.join("extracted_colab_outputs", f"{k}.txt")
    with open(out_path, 'w', encoding='utf-8') as out_f:
        out_f.write(v)
    print(f"Saved {k} ({len(v)} chars) -> {out_path}")

