import pyarrow.parquet as pq
import pandas as pd
import numpy as np

p17 = pq.read_table('data/processed/train_primary.parquet')
p18 = pq.read_table('data/processed/train_2018_primary.parquet')

# Exclude metadata columns
meta_cols = {'norm_label', 'class_id', 'day', 'dt', 'window_id', 'Destination Port', 'Source Port'}
feature_cols = [c for c in p17.column_names if c not in meta_cols]
print(f"Number of feature columns to compare: {len(feature_cols)}")

df17 = p17.select(feature_cols).to_pandas()
df18 = p18.select(feature_cols).to_pandas()

comparison_records = []

for col in feature_cols:
    dtype17 = str(df17[col].dtype)
    dtype18 = str(df18[col].dtype)
    
    nan17 = int(df17[col].isna().sum())
    nan18 = int(df18[col].isna().sum())
    
    inf17 = int(np.isinf(df17[col]).sum())
    inf18 = int(np.isinf(df18[col]).sum())
    
    mean17 = float(df17[col].mean())
    mean18 = float(df18[col].mean())
    
    std17 = float(df17[col].std())
    std18 = float(df18[col].std())
    
    min17 = float(df17[col].min())
    min18 = float(df18[col].min())
    
    max17 = float(df17[col].max())
    max18 = float(df18[col].max())
    
    comparison_records.append({
        'feature': col,
        'dtype17': dtype17,
        'dtype18': dtype18,
        'nan17': nan17,
        'nan18': nan18,
        'inf17': inf17,
        'inf18': inf18,
        'mean17': mean17,
        'mean18': mean18,
        'std17': std17,
        'std18': std18,
        'min17': min17,
        'min18': min18,
        'max17': max17,
        'max18': max18
    })

res_df = pd.DataFrame(comparison_records)
res_df.to_csv('scratch/feature_comparison_summary.csv', index=False)
print("Saved comparison summary to scratch/feature_comparison_summary.csv")

# Print check for dtypes, nans, infs
dtypes_match = (res_df['dtype17'] == res_df['dtype18']).all()
print(f"All data types match exactly: {dtypes_match}")
total_nans = res_df['nan17'].sum() + res_df['nan18'].sum()
total_infs = res_df['inf17'].sum() + res_df['inf18'].sum()
print(f"Total NaNs in both datasets: {total_nans}")
print(f"Total Infs in both datasets: {total_infs}")

# Check features with largest mean differences or notable distributions
res_df['abs_mean_diff'] = np.abs(res_df['mean17'] - res_df['mean18'])
res_df['rel_mean_diff'] = res_df['abs_mean_diff'] / (np.abs(res_df['mean17']) + np.abs(res_df['mean18']) + 1e-9)
print("\nTop 10 features by relative mean difference:")
top_diff = res_df.sort_values(by='rel_mean_diff', ascending=False).head(10)
for idx, r in top_diff.iterrows():
    print(f"- {r['feature']}: 2017 mean={r['mean17']:.4f}, 2018 mean={r['mean18']:.4f}, rel_diff={r['rel_mean_diff']:.4f}")

