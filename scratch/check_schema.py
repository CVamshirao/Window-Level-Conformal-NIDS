import pandas as pd

df_schema = pd.read_csv('deliverables/phase_2/manifests/PHASE_2_FINAL_FEATURE_SCHEMA.csv')
print("Total features:", len(df_schema))
print("Is Source_Port present?", 'Source_Port' in df_schema['feature_name'].values)
print("Features list preview:", df_schema['feature_name'].head(10).tolist())

