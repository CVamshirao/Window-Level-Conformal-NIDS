import pandas as pd
df_schema = pd.read_csv('deliverables/phase_2/manifests/PHASE_2_FINAL_FEATURE_SCHEMA.csv')
print("Total rows:", len(df_schema))
print("Is Source_Port present?", 'Source_Port' in df_schema['canonical_feature_name'].values)
print("Top 10 features:\n", df_schema[['feature_index', 'canonical_feature_name', 'cic_ids2017_column_name']].head(10))
