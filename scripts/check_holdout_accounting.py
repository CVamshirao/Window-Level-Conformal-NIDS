import pandas as pd

df = pd.read_parquet('data/processed/holdout.parquet')
feat_cols = [c for c in df.columns if c not in ['norm_label', 'class_id', 'window_id', 'day']]

print(f"Total holdout rows: {len(df)}")
hulk_df = df[df['norm_label'] == 'DOS-HULK']
mon_df = df[df['norm_label'] != 'DOS-HULK']
print(f"Hulk rows: {len(hulk_df)}")
print(f"Monitored rows: {len(mon_df)}")
print("\nMonitored per-class counts:")
print(mon_df['norm_label'].value_counts())
print(f"Sum of per-class counts: {mon_df['norm_label'].value_counts().sum()}")
print(f"52,918 - 46,214 = {52918 - 46214}")

print("\n--- Duplicates across all 74 features ---")
print(f"Entire holdout feature duplicates (keep='first'): {df.duplicated(subset=feat_cols, keep='first').sum()}")
print(f"Hulk alone feature duplicates (keep='first'): {hulk_df.duplicated(subset=feat_cols, keep='first').sum()}")
print(f"Monitored alone feature duplicates (keep='first'): {mon_df.duplicated(subset=feat_cols, keep='first').sum()}")
print(f"Monitored alone feature duplicates (keep=False): {mon_df.duplicated(subset=feat_cols, keep=False).sum()}")

# Check per-class duplicates in monitored
print("\nPer-class feature duplicates in monitored:")
for cls_name, grp in mon_df.groupby('norm_label'):
    print(f"  {cls_name:18s}: total={len(grp)}, dups={grp.duplicated(subset=feat_cols, keep='first').sum()}")

# Check duplicate across classes
print("\nCross-class duplicate check in monitored:")
cross_dup = mon_df.duplicated(subset=feat_cols, keep=False)
print(f"Cross-class duplicate rows in monitored: {cross_dup.sum()}")
if cross_dup.sum() > 0:
    print(mon_df[cross_dup][['norm_label'] + feat_cols[:3]])

# Check if there are 39 rows anywhere
print("\nLet's check if 39 rows matches anything:")
print(f"6704 - 6665 = {6704 - 6665}")

