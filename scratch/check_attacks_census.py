import pandas as pd

df = pd.read_csv('PHASE_2_FINAL_CLASS_CENSUS.csv')
c18 = df[df['Dataset_Source'] == 'CSE-CIC-IDS2018']
print(c18[['Class_Name', 'Total_Raw_Flows', 'Train_Flows', 'Val_Flows', 'Holdout_Purge_Flows', 'Test_Flows']])
print("\nSum of Test_Flows for 2018 Attacks:")
attacks_test = c18[c18['Class_Name'] != 'BENIGN']['Test_Flows'].sum()
print("Total Attacks Test_Flows in Census:", attacks_test)

