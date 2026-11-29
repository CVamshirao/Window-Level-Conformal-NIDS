import pandas as pd

df = pd.read_csv('PHASE_2_FINAL_CLASS_CENSUS.csv')
c18 = df[df['Dataset_Source'] == 'CSE-CIC-IDS2018']

print("=== CSE-CIC-IDS2018 CENSUS AUDIT ===")
for idx, r in c18.iterrows():
    name = r['Class_Name']
    cat = r['Taxonomy_Category']
    raw = r['Total_Raw_Flows']
    tr = r['Train_Flows']
    val = r['Val_Flows']
    purge = r['Holdout_Purge_Flows']
    cal = r['Cal_Flows']
    test = r['Test_Flows']
    unsel = r['Unselected_Raw_Flows']
    cand = r['Candidate_Open_World_Flows']
    accounted = tr + val + purge + cal + test + unsel + cand
    diff = raw - accounted
    print(f"{name:<20} ({cat:<18}) | Raw: {raw:>9} | Tr: {tr:>8} | Val: {val:>6} | Purge: {purge:>6} | Cal: {cal:>6} | Test: {test:>8} | Acc: {accounted:>9} | Diff: {diff:>6}")

