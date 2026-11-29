import pandas as pd
import numpy as np

df_ho = pd.read_parquet('data/processed/holdout.parquet')
df_ho_score = pd.read_parquet('deliverables/phase_B/scores/xgboost_c2_seed_2026_holdout_scores.parquet')
bot_indices = df_ho[df_ho['norm_label'] == 'BOT'].index

bot_scores = df_ho_score.loc[bot_indices, 'score_bot']
bot_high = df_ho.loc[bot_indices[bot_scores > 0.5]]
bot_low = df_ho.loc[bot_indices[bot_scores <= 0.5]]

print(f"High-scoring BOT flows: {len(bot_high)}")
print(f"Low-scoring BOT flows: {len(bot_low)}")

# Compare feature means
feat_cols = [c for c in df_ho.select_dtypes(include=[np.number]).columns if c not in ['class_id', 'window_id']]
diffs = []
for c in feat_cols:
    m_high = float(bot_high[c].mean())
    m_low = float(bot_low[c].mean())
    std_all = float(df_ho[c].std())
    if std_all > 1e-9:
        diffs.append((c, abs(m_high - m_low) / std_all, m_high, m_low))

diffs.sort(key=lambda x: x[1], reverse=True)
print("\nTop 10 differentiating features between detected and missed BOT flows (std units):")
for c, d_norm, m_h, m_l in diffs[:10]:
    print(f"  {c:30s}: diff_std={d_norm:6.2f} | high_mean={m_h:10.2f} | low_mean={m_l:10.2f}")

# Check what classes low BOT flows are assigned to by XGBoost
print("\nPredicted classes for low-scoring BOT flows:")
low_scores_all = df_ho_score.loc[bot_indices[bot_scores <= 0.5], [f'score_{cls}' for cls in ['benign', 'ftp_brute', 'dos_slowloris', 'dos_slowhttptest', 'dos_goldeneye', 'web', 'bot']]]
preds = low_scores_all.idxmax(axis=1)
print(preds.value_counts())
print("\nMean scores across classes for low-scoring BOT flows:")
print(low_scores_all.mean())
