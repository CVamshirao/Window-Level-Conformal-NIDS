import pandas as pd

df = pd.read_csv('PHASE_2_FINAL_CLASS_CENSUS.csv')
c18 = df[df['Dataset_Source'] == 'CSE-CIC-IDS2018']
print("CSE-CIC-IDS2018 Rows in Census:")
for idx, r in c18.iterrows():
    print(f"{r['Taxonomy_Category']} | {r['Class_Name']} | Total: {r['Total_Raw_Flows']} | Train: {r['Train_Flows']} | Val: {r['Val_Flows']} | Holdout: {r['Holdout_Purge_Flows']} | Cal: {r['Cal_Flows']} | Test: {r['Test_Flows']}")

print("\nSum of 2018 in Census:")
print(f"Total_Raw_Flows: {c18['Total_Raw_Flows'].sum()}")
print(f"Train_Flows: {c18['Train_Flows'].sum()}")
print(f"Val_Flows: {c18['Val_Flows'].sum()}")
print(f"Holdout_Purge_Flows: {c18['Holdout_Purge_Flows'].sum()}")
print(f"Cal_Flows: {c18['Cal_Flows'].sum()}")
print(f"Test_Flows: {c18['Test_Flows'].sum()}")

# Check Open-World in 2018
open_world = c18[c18['Taxonomy_Category'] == 'OPEN_WORLD']
print("\nOpen-World Rows in 2018 Census:")
for idx, r in open_world.iterrows():
    print(f"{r['Class_Name']}: Total={r['Total_Raw_Flows']}, Train={r['Train_Flows']}, Test={r['Test_Flows']}")
print("Total Open-World Raw:", open_world['Total_Raw_Flows'].sum())
print("Total Open-World Train:", open_world['Train_Flows'].sum())
print("Total Open-World Test:", open_world['Test_Flows'].sum())

