import json
import numpy as np
import pandas as pd
from scipy import stats

print("--- Step 1: Loading Data and Canonical Features ---")

# Load model feature names
with open('deliverables/phase_B/models/xgboost_c2_seed_2026/model.json') as f:
    m = json.load(f)
canonical_features = m['learner']['feature_names']
print(f"Total canonical features: {len(canonical_features)}")
assert len(canonical_features) == 74
assert "Destination Port" not in canonical_features

# Load Holdout data
df_ho = pd.read_parquet('data/processed/holdout.parquet')
df_ho_scores = pd.read_parquet('deliverables/phase_B/scores/xgboost_c2_seed_2026_holdout_scores.parquet')

# Identify BOT flows in holdout
bot_mask = (df_ho['norm_label'] == 'BOT')
bot_indices = df_ho[bot_mask].index

# Detected vs Missed based on XGBoost D0 prediction / score > 0.5
detected_mask = (df_ho_scores.loc[bot_indices, 'score_bot'] > 0.5)
detected_indices = bot_indices[detected_mask]
missed_indices = bot_indices[~detected_mask]

print(f"Total BOT holdout flows: {len(bot_indices)}")
print(f"Detected BOT flows (score > 0.5): {len(detected_indices)}")
print(f"Missed BOT flows (score <= 0.5): {len(missed_indices)}")

# Load Benign training data
df_train = pd.read_parquet('data/processed/train_primary.parquet')
benign_train = df_train[df_train['norm_label'] == 'BENIGN'][canonical_features]
print(f"Total benign training flows: {len(benign_train)}")

# Sample representative benign training flows for computationally intensive tests (e.g. 50,000 flows)
np.random.seed(2026)
sample_size = min(50000, len(benign_train))
sample_indices = np.random.choice(len(benign_train), size=sample_size, replace=False)
benign_sample = benign_train.iloc[sample_indices]

df_bot_missed = df_ho.loc[missed_indices, canonical_features]
df_bot_detected = df_ho.loc[detected_indices, canonical_features]

print("\n--- Step 2: Computing Statistical Separability Across 74 Features ---")

rows = []
for feat in canonical_features:
    b_vals = benign_train[feat].values.astype(np.float64)
    b_samp = benign_sample[feat].values.astype(np.float64)
    m_vals = df_bot_missed[feat].values.astype(np.float64)
    d_vals = df_bot_detected[feat].values.astype(np.float64)
    
    # Summary stats
    b_mean, b_std = float(np.mean(b_vals)), float(np.std(b_vals, ddof=1))
    b_med = float(np.median(b_vals))
    b_q25, b_q75 = float(np.percentile(b_vals, 25)), float(np.percentile(b_vals, 75))
    
    m_mean, m_std = float(np.mean(m_vals)), float(np.std(m_vals, ddof=1))
    m_med = float(np.median(m_vals))
    m_q25, m_q75 = float(np.percentile(m_vals, 25)), float(np.percentile(m_vals, 75))
    
    d_mean, d_std = float(np.mean(d_vals)), float(np.std(d_vals, ddof=1))
    d_med = float(np.median(d_vals))
    
    # Cohen's d: missed BOT vs Benign
    # Pooled standard deviation
    n1, n2 = len(m_vals), len(b_vals)
    pooled_var = ((n1 - 1) * (m_std ** 2) + (n2 - 1) * (b_std ** 2)) / (n1 + n2 - 2)
    pooled_std = np.sqrt(pooled_var) if pooled_var > 1e-12 else 1e-12
    cohens_d_missed_vs_benign = float((m_mean - b_mean) / pooled_std)
    
    # Cohen's d: detected BOT vs Benign
    n_d = len(d_vals)
    pooled_var_d = ((n_d - 1) * (d_std ** 2) + (n2 - 1) * (b_std ** 2)) / (n_d + n2 - 2)
    pooled_std_d = np.sqrt(pooled_var_d) if pooled_var_d > 1e-12 else 1e-12
    cohens_d_detected_vs_benign = float((d_mean - b_mean) / pooled_std_d)
    
    # Two-sample Kolmogorov-Smirnov test (missed vs benign sample)
    ks_stat, ks_pval = stats.ks_2samp(m_vals, b_samp)
    
    # Wasserstein distance (Earth Mover's Distance)
    # Normalized by benign standard deviation if positive
    w_dist = stats.wasserstein_distance(m_vals, b_samp)
    norm_w_dist = float(w_dist / b_std) if b_std > 1e-9 else 0.0
    
    # Empirical Overlap Estimate: overlapping range fraction
    min_overlap = max(np.min(m_vals), np.min(b_vals))
    max_overlap = min(np.max(m_vals), np.max(b_vals))
    total_range = max(np.max(m_vals), np.max(b_vals)) - min(np.min(m_vals), np.min(b_vals))
    range_overlap = max(0.0, max_overlap - min_overlap) / total_range if total_range > 1e-12 else 1.0
    
    # Check if median of missed BOT falls within Benign IQR [Q25, Q75]
    within_benign_iqr = (m_med >= b_q25) and (m_med <= b_q75)
    
    # Separability category
    if abs(cohens_d_missed_vs_benign) < 0.2 and ks_stat < 0.2:
        sep_category = "NEGLIGIBLE_SEPARATION"
    elif abs(cohens_d_missed_vs_benign) < 0.5 and ks_stat < 0.4:
        sep_category = "WEAK_SEPARATION"
    elif abs(cohens_d_missed_vs_benign) < 0.8:
        sep_category = "MODERATE_SEPARATION"
    else:
        sep_category = "STRONG_SEPARATION"
        
    rows.append({
        "feature_name": feat,
        "benign_train_mean": b_mean,
        "benign_train_std": b_std,
        "benign_train_median": b_med,
        "benign_train_q25": b_q25,
        "benign_train_q75": b_q75,
        "missed_bot_mean": m_mean,
        "missed_bot_std": m_std,
        "missed_bot_median": m_med,
        "missed_bot_q25": m_q25,
        "missed_bot_q75": m_q75,
        "detected_bot_mean": d_mean,
        "detected_bot_std": d_std,
        "detected_bot_median": d_med,
        "cohens_d_missed_vs_benign": round(cohens_d_missed_vs_benign, 4),
        "cohens_d_detected_vs_benign": round(cohens_d_detected_vs_benign, 4),
        "ks_stat_missed_vs_benign": round(float(ks_stat), 4),
        "ks_pval_missed_vs_benign": float(ks_pval),
        "normalized_wasserstein_dist": round(norm_w_dist, 4),
        "median_within_benign_iqr": within_benign_iqr,
        "range_overlap_fraction": round(float(range_overlap), 4),
        "separability_assessment": sep_category
    })

df_res = pd.DataFrame(rows)
df_res = df_res.sort_values(by="ks_stat_missed_vs_benign", ascending=False)
df_res.to_csv("PHASE_1B_FEATURE_DISTRIBUTION_COMPARISON.csv", index=False)
df_res.to_csv("deliverables/phase_B/PHASE_1B_FEATURE_DISTRIBUTION_COMPARISON.csv", index=False)
print("Saved PHASE_1B_FEATURE_DISTRIBUTION_COMPARISON.csv successfully.")

print("\nSeparability category counts across 74 features:")
print(df_res['separability_assessment'].value_counts())

print("\nTop 10 features with highest KS statistic (missed BOT vs benign):")
print(df_res[['feature_name', 'cohens_d_missed_vs_benign', 'ks_stat_missed_vs_benign', 'normalized_wasserstein_dist', 'separability_assessment']].head(10).to_string())

print("\nFeatures with median within Benign IQR:")
print(f"{df_res['median_within_benign_iqr'].sum()} / {len(df_res)} features have median within benign IQR")

