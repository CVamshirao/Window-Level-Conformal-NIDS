import pyarrow.parquet as pq
import pandas as pd

p17 = pq.read_table('data/processed/train_primary.parquet', columns=['norm_label']).to_pandas()
p18 = pq.read_table('data/processed/train_2018_primary.parquet', columns=['norm_label']).to_pandas()

print("--- 2017 Primary Train ---")
print(p17['norm_label'].value_counts())
print("Total 2017 Train:", len(p17))
b17 = (p17['norm_label'] == 'BENIGN').sum()
a17 = (p17['norm_label'] != 'BENIGN').sum()
print(f"Benign: {b17:,}, Attacks: {a17:,}, Ratio (Benign:All_Attacks): {b17/a17:.2f}:1")
print(f"WEB count: {(p17['norm_label'] == 'WEB').sum()}, Ratio (Benign:WEB): {b17/(p17['norm_label'] == 'WEB').sum():.2f}:1")

print("\n--- 2018 Primary Train ---")
print(p18['norm_label'].value_counts())
print("Total 2018 Train:", len(p18))
b18 = (p18['norm_label'] == 'BENIGN').sum()
a18 = (p18['norm_label'] != 'BENIGN').sum()
print(f"Benign: {b18:,}, Attacks: {a18:,}, Ratio (Benign:All_Attacks): {b18/a18:.2f}:1")
print(f"WEB count: {(p18['norm_label'] == 'WEB').sum()}, Ratio (Benign:WEB): {b18/(p18['norm_label'] == 'WEB').sum():.2f}:1")

print("\n--- COMBINED (2017 + 2018 Primary) ---")
tot_b = b17 + b18
tot_a = a17 + a18
print(f"Total Rows: {len(p17) + len(p18):,}")
print(f"Total Benign: {tot_b:,}")
print(f"Total Attacks: {tot_a:,}")
print(f"Overall Ratio (Benign:All_Attacks): {tot_b / tot_a:.2f}:1")
tot_web = (p17['norm_label'] == 'WEB').sum() + (p18['norm_label'] == 'WEB').sum()
print(f"Total WEB: {tot_web:,}")
print(f"Ratio (Benign:WEB): {tot_b / tot_web:.2f}:1")

