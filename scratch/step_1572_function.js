() => {
  const nb = window.colab?.global?.notebook;
  const cellObj = nb.idToCellMap.get('fWbPR_9WFt02');
  const code = `
import pandas as pd
pd.set_option('display.max_columns', 20)
pd.set_option('display.width', 1000)

base = '/content/drive/MyDrive/Dissertation_Phase2/deliverables/phase_2_combined/manifests'

print("="*100)
print("EVALUATION 1: AFTERNOON TEST (test_2018_afternoon, 319,916 flows)")
print("="*100)
df_eval1 = pd.read_csv(f"{base}/PHASE_2_COMBINED_AFTERNOON_TEST_METRICS.csv")
print(df_eval1.to_string(index=False))

print("\\n" + "="*100)
print("EVALUATION 2: OPEN-WORLD STRESS METRICS (Feb 20 LOIC-HTTP: 576,191; Feb 21 HOIC/LOIC-UDP: 687,742)")
print("="*100)
df_eval2 = pd.read_csv(f"{base}/PHASE_2_COMBINED_OPENWORLD_STRESS_METRICS.csv")
cols_show = ['model_id', 'stress_partition', 'catch_rate_max_attack_ge_0_5', 'catch_rate_argmax_non_benign', 'mean_benign_prob', 'mean_max_attack_prob', 'pct_routed_0_BENIGN', 'pct_routed_6_BOT', 'pct_routed_4_DOS_GOLDENEYE', 'pct_routed_3_DOS_SLOWHTTPTEST']
print(df_eval2[cols_show].to_string(index=False))

print("\\n" + "="*100)
print("MASTER EVALUATION SCORE MANIFEST (First 5 and Last 5 of 27 matrices)")
print("="*100)
df_master = pd.read_csv(f"{base}/PHASE_2_COMBINED_STAGE3_EVALUATION_SCORE_MANIFEST.csv")
print(df_master[['model_id', 'partition_name', 'n_rows', 'file_bytes', 'sha256_hash', 'simplex_max_error']].to_string(index=False))
`;
  cellObj.setText(code.trim());
  cellObj.manualExecute();
  return { status: 'executed' };
}