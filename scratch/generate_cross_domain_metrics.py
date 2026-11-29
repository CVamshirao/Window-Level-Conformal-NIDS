import pandas as pd
import json

# Phase B metrics from complete_evaluation_metrics.json
pb_data = json.load(open('deliverables/phase_B/complete_evaluation_metrics.json'))
# Combined holdout metrics
comb_holdout = pd.read_csv('results/figures/combined/FIGURE_1_HOLDOUT_METRICS_DATA.csv')
# Combined afternoon metrics
comb_afternoon = pd.read_csv('deliverables/phase_2_combined/manifests/PHASE_2_COMBINED_AFTERNOON_TEST_METRICS.csv')
# Combined open-world stress metrics
comb_stress = pd.read_csv('deliverables/phase_2_combined/manifests/PHASE_2_COMBINED_OPENWORLD_STRESS_METRICS.csv')

records = []

# Mapping algorithms and seeds
algos = [
    ('LightGBM', 'C1', 'LGBM'),
    ('XGBoost', 'C2', 'XGB'),
    ('Random Forest', 'C3', 'RF')
]
seeds = [2026, 2027, 2028]

for algo, cfg, prefix in algos:
    for seed in seeds:
        # 1. Phase B model
        pb_id = f"{algo.lower().replace(' ', '_')}_{cfg.lower()}_seed_{seed}"
        pb_model_entry = pb_data.get(pb_id, {})
        pb_d0 = pb_model_entry.get('holdout_evaluation', {}).get('d0_argmax', {})
        
        pb_record = {
            'Model_ID': f"{prefix}_PhaseB_Seed_{seed}",
            'Algorithm': algo,
            'Generation': 'Phase B (Single-Dataset)',
            'Seed': seed,
            'Training_Corpus': 'CIC-IDS2017 Only (1,062,665 flows)',
            'Features_Count': 74,
            'Source_Port_Status': 'Included (Feature 0)',
            'Holdout_6Class_Macro_F1': round(pb_d0.get('macro_f1', 0.0), 4),
            'Holdout_Accuracy': round(pb_d0.get('accuracy', 0.0), 4),
            'Holdout_Balanced_Accuracy': round(pb_d0.get('balanced_accuracy', 0.0), 4),
            'Afternoon_2018_Test_Macro_F1': 'BLOCKED_REQ11_PORT_ABSENCE',
            'Afternoon_2018_Test_Accuracy': 'BLOCKED_REQ11_PORT_ABSENCE',
            'Afternoon_2018_Test_Balanced_Accuracy': 'BLOCKED_REQ11_PORT_ABSENCE',
            'Afternoon_2018_Test_Benign_FAR_Percent': 'BLOCKED_REQ11_PORT_ABSENCE',
            'Afternoon_2018_Test_Benign_FP_Count': 'BLOCKED_REQ11_PORT_ABSENCE',
            'Feb20_LOIC_HTTP_Catch_Rate': 'BLOCKED_REQ11_PORT_ABSENCE',
            'Feb21_HOIC_UDP_Catch_Rate': 'BLOCKED_REQ11_PORT_ABSENCE',
            'Evaluation_Status': 'BLOCKED_BY_SOURCE_PORT_ABSENCE'
        }
        records.append(pb_record)
        
        # 2. Combined model
        comb_id = f"{prefix}_Combined_Seed_{seed}"
        comb_h_row = comb_holdout[comb_holdout['Model'] == f"{prefix} {seed}"].iloc[0]
        comb_a_row = comb_afternoon[comb_afternoon['Model_ID'] == comb_id].iloc[0]
        
        # Stress rows
        s_feb20 = comb_stress[(comb_stress['Model_ID'] == comb_id) & (comb_stress['Stress_Partition'] == 'Feb20_LOIC_HTTP')].iloc[0]
        s_feb21 = comb_stress[(comb_stress['Model_ID'] == comb_id) & (comb_stress['Stress_Partition'] == 'Feb21_HOIC_UDP')].iloc[0]
        
        comb_record = {
            'Model_ID': comb_id,
            'Algorithm': algo,
            'Generation': 'Phase 2 Stage 3 (Combined)',
            'Seed': seed,
            'Training_Corpus': 'CIC-IDS2017 + CSE-CIC-IDS2018 (3,146,331 flows)',
            'Features_Count': 73,
            'Source_Port_Status': 'Purged (0.0% splits)',
            'Holdout_6Class_Macro_F1': round(comb_h_row['Six_Class_Attack_Macro_F1'], 4),
            'Holdout_Accuracy': round(comb_h_row['Accuracy'], 4),
            'Holdout_Balanced_Accuracy': round(comb_h_row['Balanced_Accuracy'], 4),
            'Afternoon_2018_Test_Macro_F1': round(comb_a_row['Macro_F1'], 4),
            'Afternoon_2018_Test_Accuracy': round(comb_a_row['Accuracy'], 4),
            'Afternoon_2018_Test_Balanced_Accuracy': round(comb_a_row['Balanced_Accuracy'], 4),
            'Afternoon_2018_Test_Benign_FAR_Percent': round(comb_a_row['Benign_FAR_Percent'], 4),
            'Afternoon_2018_Test_Benign_FP_Count': int(comb_a_row['Benign_FP_Count']),
            'Feb20_LOIC_HTTP_Catch_Rate': round(s_feb20['Catch_Rate_Tau_0_5'], 4),
            'Feb21_HOIC_UDP_Catch_Rate': round(s_feb21['Catch_Rate_Tau_0_5'], 4),
            'Evaluation_Status': 'VERIFIED_EVALUATED'
        }
        records.append(comb_record)

out_df = pd.DataFrame(records)
out_path = 'deliverables/phase_2_combined/single_vs_combined_comparison/SINGLE_VS_COMBINED_CROSS_DOMAIN_METRICS.csv'
out_df.to_csv(out_path, index=False)
print("Successfully generated:", out_path)
print(out_df[['Model_ID', 'Generation', 'Holdout_6Class_Macro_F1', 'Afternoon_2018_Test_Macro_F1', 'Afternoon_2018_Test_Benign_FAR_Percent']].to_string())

