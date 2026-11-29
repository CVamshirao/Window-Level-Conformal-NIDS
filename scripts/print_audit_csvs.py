import pandas as pd
df = pd.read_csv('reports/comprehensive_dissertation_audit/DATA_SPLIT_AND_LEAKAGE_AUDIT.csv')
for idx, row in df.iterrows():
    print(f"{row['partition_name']}: rows={row['row_count']}, c0={row['class_0_benign']}, c6={row['class_6_bot']}, open_world={row['open_world_excluded_flows']} ({row['open_world_classes_excluded']})")

