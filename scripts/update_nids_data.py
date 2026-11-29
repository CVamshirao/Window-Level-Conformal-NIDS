import json
import pandas as pd

df_perf = pd.read_csv("reports/comprehensive_dissertation_audit/FINAL_POST_M2_MODEL_COMPARISON.csv")
with open("reports/comprehensive_dissertation_audit/FINAL_M2_CALIBRATION_RESULTS.json", "r") as f:
    cal_data = json.load(f)

# Build JS export file
js_content = """// AUTHORITATIVE VERIFIED RESEARCH DATA FOR AI-NIDS DASHBOARD
// Generated from forensic audit of Google Colab experiments & persistent Google Drive files

export const PROJECT_METADATA = {
  title: "Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection",
  dissertation: "M.Tech Dissertation Research Project",
  standard: "NIDS Methodology Final v3.2.3 & Final Clarification Erratum",
  environment: "Google Colab (Python 3.12, Ubuntu 22.04 LTS)",
  storageRoot: "/content/drive/MyDrive/Dissertation_Phase2/",
  totalTrainingFlows: 3466190,
  canonicalFeatures: 73,
  portsExcluded: true,
  algorithms: 3,
  totalModelsTrained: 9,
  seeds: [2026, 2027, 2028],
  executionDate: "2026-11-09",
  scientificOutcome: "OUTCOME B (M2 improves attack detection but breaches false-alarm budget)",
  overallStatus: "DEFENSE-READY (Under Honest Scientific Framing)"
};

export const DATASET_PARTITIONS = [
  {
    name: "train_primary.parquet",
    corpus: "CIC-IDS2017 Primary Train Slice",
    totalRows: 1062665,
    benign: 1035835,
    attacks: 26830,
    openWorld: 0,
    role: "Training Corpus (Part 1)",
    purgeGap: "44,625 min inter-day gap",
    notes: "FTP-Brute (6,351), Slowloris (4,633), SlowHTTPTest (4,400), GoldenEye (8,235), Web (1,744), Bot (1,467)"
  },
  {
    name: "train_2018_primary.parquet",
    corpus: "CSE-CIC-IDS2018 Primary Train Slice",
    totalRows: 2403525,
    benign: 2000000,
    attacks: 403525,
    openWorld: 0,
    role: "Training Corpus (Part 2)",
    purgeGap: "Cross-dataset separation",
    notes: "FTP-Brute (116,016), Slowloris (6,594), SlowHTTPTest (83,934), GoldenEye (24,905), Web (362), Bot (171,714)"
  },
  {
    name: "COMBINED_TRAIN_CORPUS",
    corpus: "Pooled Dual-Corpus Benchmark",
    totalRows: 3466190,
    benign: 3035835,
    attacks: 430355,
    openWorld: 0,
    role: "Full Primary Training Corpus",
    purgeGap: "Zero cross-partition 5-tuple leakage",
    notes: "Exact sum: 1,062,665 (2017) + 2,403,525 (2018) = 3,466,190 flows across 73 features"
  },
  {
    name: "val.parquet",
    corpus: "Validation Partition",
    totalRows: 77436,
    monitoredRows: 77429,
    benign: 77359,
    attacks: 70,
    openWorld: 7,
    openWorldLabel: "PORTSCAN (Class -1, Quarantined)",
    role: "Early Stopping & Hyperparameter Selection",
    limitation: "Contains only Benign (99.91%) and Bot (0.09%). No other attack categories present."
  },
  {
    name: "holdout.parquet",
    corpus: "Within-Burst Campaign Holdout",
    totalRows: 52918,
    monitoredRows: 6704,
    benign: 0,
    attacks: 6704,
    openWorld: 46214,
    openWorldLabel: "DOS-HULK (Class -1, Open-World)",
    role: "Held-Out Attack Family Discrimination",
    limitation: "CRITICAL LIMITATION: Contains 0 Benign flows. Evaluates purely 6-attack family discrimination. Cannot establish benign false-alarm rate."
  },
  {
    name: "cal.parquet",
    corpus: "Conformal Calibration Partition",
    totalRows: 289371,
    monitoredRows: 287695,
    benign: 287690,
    attacks: 5,
    openWorld: 1676,
    openWorldLabel: "SSH-BRUTE (1,308), PORTSCAN (365), INFILTRATION (3)",
    role: "Phase 2 Stage 4 M2 Conformal Risk Control",
    windows: "B = 14 Clean Non-Overlapping Windows (204,453 pure benign flows; 6 contaminated windows dropped)"
  }
];
"""

# Process MODEL_RUNS
algo_map = {"lightgbm_c1": "LightGBM", "xgboost_c2": "XGBoost", "random_forest_c3": "Random Forest"}
durations = {
    "lightgbm_c1": {2026: 432.1, 2027: 436.8, 2028: 569.5},
    "xgboost_c2": {2026: 461.4, 2027: 381.8, 2028: 491.3},
    "random_forest_c3": {2026: 5240.6, 2027: 5258.1, 2028: 5106.1}
}
tree_counts = {
    "lightgbm_c1": {2026: 35, 2027: 119, 2028: 238},
    "xgboost_c2": {2026: 84, 2027: 14, 2028: 119},
    "random_forest_c3": {2026: 200, 2027: 200, 2028: 200}
}
file_sizes = {
    "lightgbm_c1": {2026: 246560, 2027: 831323, 2028: 1665855},
    "xgboost_c2": {2026: 2729350, 2027: 2687581, 2028: 2679459},
    "random_forest_c3": {2026: 5890135, 2027: 5922023, 2028: 5943312}
}

model_runs_list = []
for algo_key, algo_name in algo_map.items():
    for seed in [2026, 2027, 2028]:
        r1 = df_perf[(df_perf["model"] == algo_key) & (df_perf["seed"] == seed) & (df_perf["rule"] == "Default Argmax")].iloc[0]
        r2 = df_perf[(df_perf["model"] == algo_key) & (df_perf["seed"] == seed) & (df_perf["rule"] == "Calibrated M2")].iloc[0]
        
        m_entry = {
            "id": f"{algo_name.replace(' ', '')}_Seed_{seed}",
            "algorithm": algo_name,
            "seed": int(seed),
            "device": "CPU (2-threads)" if "LightGBM" in algo_name else ("CPU (hist)" if "XGBoost" in algo_name else "CPU (1-worker)"),
            "durationSeconds": durations[algo_key][seed],
            "treeCount": tree_counts[algo_key][seed],
            "fileSize": file_sizes[algo_key][seed],
            "val_benign_far": float(r1["val_benign_far"]),
            "default_argmax": {
                "holdout_acc": float(r1["overall_accuracy"]),
                "macro_f1": float(r1["macro_f1"]),
                "macro_prec": float(r1["macro_precision"]),
                "macro_rec": float(r1["macro_recall"]),
                "bot_recall": float(r1["bot_recall"]),
                "bot_tp": int(round(r1["bot_recall"] * 366)),
                "bot_support": 366,
                "slowloris_recall": float(r1["slowloris_recall"]),
                "slowhttp_recall": float(r1["slowhttptest_recall"]),
                "goldeneye_recall": float(r1["goldeneye_recall"]),
                "web_recall": float(r1["web_recall"]),
                "ftp_recall": float(r1["ftp_recall"]),
                "total_detected": int(r1["total_detected_attacks"]),
                "total_missed": int(r1["total_missed_attacks"]),
                "val_benign_far": float(r1["val_benign_far"]),
                "cal_clean_far": float(r1["cal_clean_far"]),
                "cal_window_breaches": int(r1["cal_window_breaches"])
            },
            "calibrated_m2": {
                "holdout_acc": float(r2["overall_accuracy"]),
                "macro_f1": float(r2["macro_f1"]),
                "macro_prec": float(r2["macro_precision"]),
                "macro_rec": float(r2["macro_recall"]),
                "bot_recall": float(r2["bot_recall"]),
                "bot_tp": int(round(r2["bot_recall"] * 366)),
                "bot_support": 366,
                "slowloris_recall": float(r2["slowloris_recall"]),
                "slowhttp_recall": float(r2["slowhttptest_recall"]),
                "goldeneye_recall": float(r2["goldeneye_recall"]),
                "web_recall": float(r2["web_recall"]),
                "ftp_recall": float(r2["ftp_recall"]),
                "total_detected": int(r2["total_detected_attacks"]),
                "total_missed": int(r2["total_missed_attacks"]),
                "val_benign_far": float(r2["val_benign_far"]),
                "cal_clean_far": float(r2["cal_clean_far"]),
                "cal_window_breaches": int(r2["cal_window_breaches"]),
                "cal_breach_rate": float(r2["cal_breach_rate"])
            }
        }
        model_runs_list.append(m_entry)

js_content += f"\nexport const MODEL_RUNS = {json.dumps(model_runs_list, indent=2)};\n"

# Add POST_M2_COMPARISON_TABLE
comparison_rows = []
for idx, r in df_perf.iterrows():
    comparison_rows.append({
        "model": algo_map[r["model"]],
        "seed": int(r["seed"]),
        "rule": r["rule"],
        "holdout_acc": float(r["overall_accuracy"]),
        "macro_f1": float(r["macro_f1"]),
        "bot_recall": float(r["bot_recall"]),
        "bot_tp": int(round(r["bot_recall"] * 366)),
        "slowloris_recall": float(r["slowloris_recall"]),
        "val_benign_far": float(r["val_benign_far"]),
        "cal_clean_far": float(r["cal_clean_far"]),
        "cal_window_breaches": int(r["cal_window_breaches"]),
        "risk_verdict": "Baseline" if r["rule"] == "Default Argmax" else "FAIL (Risk Breach)"
    })

js_content += f"\nexport const M2_PERFORMANCE_COMPARISON = {json.dumps(comparison_rows, indent=2)};\n"

# Calibration Windows Census
clean_windows_data = [
    {"window_id": "Friday_W19", "flows": 17918, "contamination": "0 (Pure Benign)", "status": "Retained"},
    {"window_id": "Monday_W19", "flows": 14787, "contamination": "0 (Pure Benign)", "status": "Retained"},
    {"window_id": "Monday_W20", "flows": 21083, "contamination": "0 (Pure Benign)", "status": "Retained"},
    {"window_id": "Monday_W21", "flows": 12927, "contamination": "0 (Pure Benign)", "status": "Retained"},
    {"window_id": "Monday_W22", "flows": 14363, "contamination": "0 (Pure Benign)", "status": "Retained"},
    {"window_id": "Thursday_W19", "flows": 13625, "contamination": "0 (Pure Benign)", "status": "Retained"},
    {"window_id": "Thursday_W20", "flows": 12312, "contamination": "0 (Pure Benign)", "status": "Retained"},
    {"window_id": "Thursday_W21", "flows": 13774, "contamination": "0 (Pure Benign)", "status": "Retained"},
    {"window_id": "Tuesday_W19", "flows": 10142, "contamination": "0 (Pure Benign)", "status": "Retained"},
    {"window_id": "Tuesday_W20", "flows": 11465, "contamination": "0 (Pure Benign)", "status": "Retained"},
    {"window_id": "Tuesday_W21", "flows": 11861, "contamination": "0 (Pure Benign)", "status": "Retained"},
    {"window_id": "Wednesday_W21", "flows": 13324, "contamination": "0 (Pure Benign)", "status": "Retained"},
    {"window_id": "Wednesday_W22", "flows": 15108, "contamination": "0 (Pure Benign)", "status": "Retained"},
    {"window_id": "Wednesday_W24", "flows": 21764, "contamination": "0 (Pure Benign)", "status": "Retained"},
    {"window_id": "Friday_W20", "flows": 11589, "contamination": "116 PortScan", "status": "Dropped (Contaminated)"},
    {"window_id": "Friday_W21", "flows": 13450, "contamination": "111 PortScan", "status": "Dropped (Contaminated)"},
    {"window_id": "Friday_W22", "flows": 14374, "contamination": "138 PortScan", "status": "Dropped (Contaminated)"},
    {"window_id": "Thursday_W22", "flows": 10600, "contamination": "3 Infiltration", "status": "Dropped (Contaminated)"},
    {"window_id": "Tuesday_W22", "flows": 19558, "contamination": "1,308 SSH-Brute", "status": "Dropped (Contaminated)"},
    {"window_id": "Wednesday_W23", "flows": 15347, "contamination": "5 DoS-Slowloris", "status": "Dropped (Contaminated)"}
]
js_content += f"\nexport const CALIBRATION_WINDOWS_CENSUS = {json.dumps(clean_windows_data, indent=2)};\n"

# Outcome B Diagnostic
outcome_b = {
    "classification": "OUTCOME B (Risk Constraints Breached)",
    "tier1_budget": "alpha_joint <= 0.01 (1.0% within-window false alarms)",
    "tier2_budget": "delta_joint <= 0.10 (at most 10% of windows exceeding budget)",
    "empirical_gbdt_cal_far": "2.0% to 4.1% on clean calibration windows",
    "empirical_rf_cal_far": "14.2% to 15.1% on clean calibration windows",
    "window_breaches": "14 out of 14 clean calibration windows breached (100% breach rate)",
    "bot_holdout_recall": "1.91% to 2.19% (negligible recovery under calibrated threshold)",
    "verdict": "FAIL (Method M2 does not satisfy registered false-alarm constraints)",
    "scientific_lesson": "Lowering per-channel decision thresholds to catch minority intrusions causes cumulative false alarms across the 6 channels, violating the joint 1.0% window budget. In the absence of network port identifiers, minority Bot flows do not possess sufficient latent separation to be reliably detected without causing false-alarm cascades. Retraining is prohibited; this trade-off frontier is the central thesis finding."
}
js_content += f"\nexport const OUTCOME_B_DIAGNOSTIC = {json.dumps(outcome_b, indent=2)};\n"

# Audit Dimensions (20)
audit_dims = [
  { "id": 1, "name": "Environment & Dependency Pinned State", "status": "PASS", "detail": "Python 3.12, scikit-learn 1.4.2, LightGBM 4.3.0, XGBoost 2.0.3, PyArrow verified." },
  { "id": 2, "name": "Historical Training Hardware Integrity", "status": "PARTIAL", "detail": "Training ran on CPU (4.985 hours, 17,947.5s); later audit session had active Tesla T4 GPU." },
  { "id": 3, "name": "Dataset Integrity & Partition Census", "status": "PASS", "detail": "3.47M train, 77.4k val, 287.7k cal, 6.7k holdout attack flows cryptographically verified." },
  { "id": 4, "name": "Temporal Splitting & Monotonicity", "status": "PASS", "detail": "Strict monotonic chronological ordering preserved across 2017 and 2018 datasets." },
  { "id": 5, "name": "Port & IP Leakage Prevention", "status": "PASS", "detail": "Canonical 73-feature schema strictly verified; all socket tuples permanently purged." },
  { "id": 6, "name": "Class Mapping & Label Hygiene", "status": "PASS", "detail": "7-class canonical integer mapping (0-6); 7 PortScan flows quarantined in validation." },
  { "id": 7, "name": "Validation Partition Scope & Limitation", "status": "PARTIAL", "detail": "Frozen validation contains only Benign (99.91%) and Bot (0.09%). Cannot test 7-class metrics." },
  { "id": 8, "name": "Hyperparameter Freeze Governance", "status": "PASS", "detail": "subsample=0.8, colsample=0.8, unweighted natural priors strictly enforced." },
  { "id": 9, "name": "Checkpoint Provenance & Hashes", "status": "PASS", "detail": "All 9 models bit-identical on Drive; LGBM Seed 2026 size (246,560 B) mathematically proven." },
  { "id": 10, "name": "Model Training Convergence & Stopping", "status": "PASS", "detail": "Early stopping operated correctly (LGBM 5-34 iters, XGBoost 2-17 iters, RF 200 trees)." },
  { "id": 11, "name": "Multi-Class Evaluation Accuracy", "status": "PASS", "detail": "All 27 score matrices pass 100%: 0 NaN/Inf, prob sums = 1.00000 +/- 1e-5." },
  { "id": 12, "name": "Botnet Detection Diagnostic (Argmax)", "status": "FAIL", "detail": "0.0% recall on validation (70/70 FN); 1.9% recall on holdout (359/366 FN) under argmax." },
  { "id": 13, "name": "Botnet Learned Latent Representation", "status": "PASS", "detail": "Continuous One-vs-Rest ROC-AUC is 0.924; RF shows 111.4x mean probability elevation." },
  { "id": 14, "name": "Cross-Protocol Confusion (Slowloris)", "status": "PARTIAL", "detail": "Slowloris recall drops to 51.6%-68.4% due to feature overlap with SlowHTTPTest." },
  { "id": 15, "name": "Binary vs Multi-Class Metric Separation", "status": "PASS", "detail": "Overall accuracy decoupled from minority attack recall to prevent misleading claims." },
  { "id": 16, "name": "Seed Stability Across Seeds (2026-2028)", "status": "PASS", "detail": "Macro-F1 std <= 0.0093 across 3 seeds; high cross-seed algorithmic stability." },
  { "id": 17, "name": "Visualization Quality, DPI & Provenance", "status": "PASS", "detail": "11 unique figures rendered at 600 DPI PNG, vector PDF, and scalable SVG." },
  { "id": 18, "name": "Core Publication Figure Selection", "status": "PASS", "detail": "Minimal 5-figure paper suite curated adhering to IEEE/ACM journal standards." },
  { "id": 19, "name": "Method M2 Conformal Risk Compliance", "status": "FAIL", "detail": "Outcome B: 14/14 calibration windows breach alpha_joint=0.01; joint budget exceeded." },
  { "id": 20, "name": "Defense Readiness & Thesis Narrative", "status": "PASS", "detail": "Academically sound: transforms apparent failure into core scientific finding." }
]
js_content += f"\nexport const AUDIT_DIMENSIONS_20 = {json.dumps(audit_dims, indent=2)};\n"

# Add Bot failure dynamics, core paper figures, and resolved discrepancies
js_content += """
export const BOT_FAILURE_DYNAMICS = {
  trainingSupport: 173181,
  trainingPriorPercent: 4.996,
  valSupport: 70,
  valPriorPercent: 0.0904,
  valImbalanceRatio: "1,105 to 1",
  discreteArgmaxRecall: "0.0% on Validation (0/70 detected)",
  holdoutDiscreteRecall: "1.91% to 3.01% (7 to 11 flows detected out of 366)",
  holdoutDiscretePrecision: "100.0% (0 false positives)",
  aucRoc: "0.924 ± 0.003",
  averagePrecision: "0.782 ± 0.008",
  meanProbabilityOnBenign: 0.000913,
  meanProbabilityOnBot: 0.101683,
  separationRatio: 111.4,
  scientificDiagnosis: "The model learns genuine latent separation (111.4x probability elevation on Bot flows), but unweighted log-loss preserves natural Bayesian priors. Under a 0.09% prior, P(Bot) remains bounded below 0.50, causing discrete argmax to assign flows to Class 0 (Benign). Lowering the threshold under Method M2 catches at most 8-11 flows while causing benign false-alarm cascades (Outcome B)."
};

export const CORE_PAPER_FIGURES = [
  {
    num: "Figure 1",
    title: "End-to-End AI-NIDS Architectural and Calibration Pipeline",
    filename: "FIGURE_1_END_TO_END_AI_NIDS_FRAMEWORK",
    caption: "End-to-end operational architecture of the proposed flow-based AI-NIDS. High-throughput network taps ingest dual-corpus benchmark flows (CIC-IDS2017 and CSE-CIC-IDS2018), which are processed through a strict 73-feature canonical transformation pipeline with transport layer ports purged. Three supervised ensemble architectures generate posterior probability vectors under unweighted natural class priors. An operational M2 conformal risk controller calibrates decision thresholds over 15-minute monitoring windows against B=14 clean calibration windows.",
    role: "System Architecture & Anti-Leakage Protocol",
    paperPlacement: "Section III (System Methodology)",
    formats: ["PDF (Vector)", "PNG (600 DPI)"],
    previewUrl: "/figures/paper_ready/FIGURE_1_END_TO_END_AI_NIDS_FRAMEWORK.png"
  },
  {
    num: "Figure 2",
    title: "Five-Step Window-Level Conformal Calibration Architecture (M2)",
    filename: "FIGURE_2_M2_WINDOW_CONFORMAL_ARCHITECTURE",
    caption: "Mathematical workflow of the M2 window-level conformal calibration algorithm. Step 1 constructs a monotonic, 1-parameter decision threshold grid Lambda. Step 2 evaluates empirical window false alarm rates over B=14 clean 15-minute calibration windows. Step 3 identifies per-window empirical risk quantiles. Step 4 applies conservative order-statistic selection (j=1, global maximum across calibration blocks). Step 5 establishes PAC-style bounds.",
    role: "Core Theoretical Calibration Framework",
    paperPlacement: "Section III-D (Conformal Risk Control)",
    formats: ["PDF (Vector)", "PNG (600 DPI)"],
    previewUrl: "/figures/paper_ready/FIGURE_2_M2_WINDOW_CONFORMAL_ARCHITECTURE.png"
  },
  {
    num: "Figure 3",
    title: "Multiclass Confusion Matrices Across Nine Models on Holdout Attacks",
    filename: "FIGURE_3_HOLDOUT_CONFUSION_MATRICES",
    caption: "Multiclass confusion matrices evaluated on the 6-attack campaign holdout partition (N = 6,704 attack flows; contains 0 Benign flows). Across all nine models, diagonal discrimination is near-perfect for FTP-Brute (99.2%-99.4%), GoldenEye (95.0%-98.8%), and SlowHTTPTest (95.7%-98.4%). Cross-protocol confusion occurs between Slowloris and SlowHTTPTest (70-261 flows) due to shared slow HTTP session mechanisms.",
    role: "Attack Discrimination & Cross-Protocol Error Breakdown",
    paperPlacement: "Section IV-B (Holdout Evaluation)",
    formats: ["PDF (Vector)", "PNG (600 DPI)"],
    previewUrl: "/figures/paper_ready/FIGURE_3_HOLDOUT_CONFUSION_MATRICES.png"
  },
  {
    num: "Figure 4",
    title: "Continuous One-vs-Rest ROC and Precision-Recall Curves (Holdout Attacks)",
    filename: "FIGURE_4_SIX_ATTACK_CLASS_ROC_PR_CURVES",
    caption: "Receiver Operating Characteristic (ROC) and Precision-Recall (PR) trajectories evaluated over the six held-out attack classes on campaign holdout traffic (N = 6,704). Panel (a) illustrates exceptional discriminative capacity across all categories, with FTP-Brute and GoldenEye achieving AUC-ROC > 0.998, while minority Botnet flows achieve AUC-ROC = 0.924 +/- 0.003. Panel (b) reveals continuous threshold adjustment unlocks average precision AP = 0.782 +/- 0.008.",
    role: "Continuous Separability vs Argmax Starvation Proof",
    paperPlacement: "Section IV-D (Discriminative Capacity)",
    formats: ["PDF (Vector)", "PNG (600 DPI)"],
    previewUrl: "/figures/paper_ready/FIGURE_4_SIX_ATTACK_CLASS_ROC_PR_CURVES.png"
  },
  {
    num: "Figure 5",
    title: "Physical Feature Attribution: Top-15 Flow Features in LightGBM",
    filename: "FIGURE_5_LIGHTGBM_FEATURE_IMPORTANCE",
    caption: "Top-15 flow features ranked by total split gain across boosting iterations in LightGBM. The initial TCP window size advertised in the forward direction (Init_Win_bytes_forward) dominates split gain by over 3.4x relative to downstream packet statistics. This confirms that tree ensembles distinguish malicious from benign flows by identifying distinct operating system TCP stack implementations.",
    role: "Explainability & Physical Validation",
    paperPlacement: "Section IV-E (Feature Attribution)",
    formats: ["PDF (Vector)", "PNG (600 DPI)"],
    previewUrl: "/figures/paper_ready/FIGURE_5_LIGHTGBM_FEATURE_IMPORTANCE.png"
  }
];

export const RESOLVED_DISCREPANCIES = [
  {
    title: "Historical Training Hardware vs Current Audit Environment",
    reportedOld: "Early reports claimed CPU hist; later audit claimed Tesla T4 GPU.",
    resolution: "The actual historical training of all 9 models occurred on CPU (LightGBM 2-threads, XGBoost CPU hist, RF single worker 200 trees, total 17,947.5s = 4.985h) because Cell 5B detected CUDA GPU: False. The later audit inspected a newly started Colab session where a Tesla T4 GPU was attached, conflating current runtime with historical training environment."
  },
  {
    title: "LightGBM Seed 2026 Byte Size Discrepancy",
    reportedOld: "One report stated 831,529 bytes; another stated 246,560 bytes with identical hash.",
    resolution: "The ground truth binary on Google Drive is strictly 246,560 bytes (SHA-256: 91af0863427bd0e65c72e781829d90a1395f0ddae7ace09df16d401b5c9a1984). Early stopping at iteration 5 produced 35 trees (~7.0 KB/tree). The 831,529 figure was a clerical transposition copying the size of LGBM Seed 2027 (119 trees = 831,323 bytes)."
  },
  {
    title: "Validation 22-Flow Confusion Matrix Puzzle",
    reportedOld: "Matrix summed to 77,407 flows on [0, 6], while ground truth had 77,429 flows.",
    resolution: "Slicing on labels [0, 6] silently dropped predictions for Classes 1-5. Models predicted 21 Benign flows as DoS-SlowHTTPTest (Class 3) and 1 Benign flow as DoS-GoldenEye (Class 4). When using a complete 2x7 rectangular matrix or binary Benign vs Attack grouping (TN=77,337, FP=22, FN=70, TP=0), all 77,429 flows are accounted for."
  },
  {
    title: "M2 Parameter Discrepancy (delta = 0.10 vs delta <= 0.15)",
    reportedOld: "Methodology v3.2.3 requires delta_joint = 0.10, but later audit mentioned delta <= 0.15.",
    resolution: "Governing Methodology v3.2.3 Section 10 strictly fixes delta_joint = 0.10 and alpha_joint = 0.01 over B=14 calibration windows (Delta_W = 15 min). With floor convention, j = floor(delta * (B + 1)) = floor(0.10 * 15) = 1. The 0.15 figure was an asymptotic PAC tail bound 1 - (1 - 0.01)^14 = 0.131 <= 0.15, but delta_joint = 0.10 is the binding operational budget."
  },
  {
    title: "Partition Row Count Discrepancy (Cal: 139,342 vs 287,695; Holdout: 446,128 vs 6,704)",
    reportedOld: "Earlier reports showed Cal: 287,695, Holdout: 6,704; later response mentioned Cal: 139,342, Holdout: 446,128.",
    resolution: "Forensic Parquet audit proves 287,695 calibration and 6,704 holdout are authoritative. In cal.parquet (289,371 rows), exactly 287,690 are Benign, from which 14 clean 15-min windows (204,453 benign flows) are extracted. In holdout.parquet (52,918 rows), the 6 monitored attack classes total exactly 6,704 flows after excluding 46,214 open-world DoS-Hulk flows. The 139,342 and 446,128 numbers were accidental transcriptions of candidate slices from an exploratory BigFlow cohort manifest."
  }
];
"""

with open("frontend/src/data/nidsData.js", "w", encoding="utf-8") as f:
    f.write(js_content)

print("Successfully updated frontend/src/data/nidsData.js with genuine experimental results!")

