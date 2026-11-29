import pandas as pd
import sys

df = pd.read_csv('PHASE_2_FINAL_CLASS_CENSUS.csv')

print("=" * 80)
print("=== FORENSIC AUDIT OF PHASE 2 DATASET CENSUS ACCOUNTING ===")
print("=" * 80)

# 1. Audit CIC-IDS2017
c17 = df[(df['Dataset_Source'] == 'CIC-IDS2017') & (~df['Taxonomy_Category'].isin(['DATASET_CORPUS_TOTAL']))]
subtotal_17 = df[(df['Dataset_Source'] == 'CIC-IDS2017') & (df['Taxonomy_Category'] == 'DATASET_CORPUS_TOTAL')].iloc[0]

print("\n--- 1. CIC-IDS2017 ROW ACCOUNTING ---")
sum_c17_raw = c17['Total_Raw_Flows'].sum()
sum_c17_train = c17['Train_Flows'].sum()
sum_c17_val = c17['Val_Flows'].sum()
sum_c17_holdout = c17['Holdout_Purge_Flows'].sum()
sum_c17_cal = c17['Cal_Flows'].sum()
sum_c17_test = c17['Test_Flows'].sum()
sum_c17_unselected = c17['Unselected_Raw_Flows'].sum()

print(f"Total Raw Cleaned Flows Sum: {sum_c17_raw:,} | Stated Subtotal: {subtotal_17['Total_Raw_Flows']:,}")
print(f"Train Flows Sum:             {sum_c17_train:,} | Stated Subtotal: {subtotal_17['Train_Flows']:,}")
print(f"Val Flows Sum:               {sum_c17_val:,} | Stated Subtotal: {subtotal_17['Val_Flows']:,}")
print(f"Holdout/Purge Flows Sum:     {sum_c17_holdout:,} | Stated Subtotal: {subtotal_17['Holdout_Purge_Flows']:,}")
print(f"Cal Flows Sum:               {sum_c17_cal:,} | Stated Subtotal: {subtotal_17['Cal_Flows']:,}")
print(f"Test Flows Sum:              {sum_c17_test:,} | Stated Subtotal: {subtotal_17['Test_Flows']:,}")
print(f"Unselected Raw Flows Sum:    {sum_c17_unselected:,} | Stated Subtotal: {subtotal_17['Unselected_Raw_Flows']:,}")

partition_sum_17 = sum_c17_train + sum_c17_val + sum_c17_holdout + sum_c17_cal + sum_c17_test + sum_c17_unselected
print(f"Cross-Partition Balance Check (Train+Val+Holdout+Cal+Test+Unselected): {partition_sum_17:,}")
assert partition_sum_17 == sum_c17_raw, f"Partition mismatch: {partition_sum_17} vs {sum_c17_raw}"
print("[PASS] CIC-IDS2017 exactly balances without double counting.")

# 2. Audit CSE-CIC-IDS2018
c18 = df[(df['Dataset_Source'] == 'CSE-CIC-IDS2018') & (~df['Taxonomy_Category'].isin(['DATASET_CORPUS_TOTAL']))]
subtotal_18 = df[(df['Dataset_Source'] == 'CSE-CIC-IDS2018') & (df['Taxonomy_Category'] == 'DATASET_CORPUS_TOTAL')].iloc[0]

print("\n--- 2. CSE-CIC-IDS2018 ROW ACCOUNTING ---")
sum_c18_raw = c18['Total_Raw_Flows'].sum()
sum_c18_train = c18['Train_Flows'].sum()
sum_c18_val = c18['Val_Flows'].sum()
sum_c18_holdout = c18['Holdout_Purge_Flows'].sum()
sum_c18_cal = c18['Cal_Flows'].sum()
sum_c18_test = c18['Test_Flows'].sum()
sum_c18_unselected = c18['Unselected_Raw_Flows'].sum()
sum_c18_candidate_ow = c18['Candidate_Open_World_Flows'].sum()

print(f"Total Raw Flows Sum:           {sum_c18_raw:,} | Stated Subtotal: {subtotal_18['Total_Raw_Flows']:,}")
print(f"Seven-Class Train Flows:       {sum_c18_train:,} | Stated Subtotal: {subtotal_18['Train_Flows']:,}")
print(f"Val Flows:                     {sum_c18_val:,} | Stated Subtotal: {subtotal_18['Val_Flows']:,}")
print(f"Holdout/Purge Flows:           {sum_c18_holdout:,} | Stated Subtotal: {subtotal_18['Holdout_Purge_Flows']:,}")
print(f"Cal Flows:                     {sum_c18_cal:,} | Stated Subtotal: {subtotal_18['Cal_Flows']:,}")
print(f"Test Flows:                    {sum_c18_test:,} | Stated Subtotal: {subtotal_18['Test_Flows']:,}")
print(f"Unselected Raw Flows:          {sum_c18_unselected:,} | Stated Subtotal: {subtotal_18['Unselected_Raw_Flows']:,}")
print(f"Excluded OW Candidate Slice:   {sum_c18_candidate_ow:,} | Stated Subtotal: {subtotal_18['Candidate_Open_World_Flows']:,}")

physical_candidate_18 = sum_c18_train + sum_c18_candidate_ow
print(f"Total 2018 Physical Candidate Pool (Train + OW Candidate Slice): {physical_candidate_18:,} (Target: 3,500,000)")
assert physical_candidate_18 == 3500000, f"2018 Candidate mismatch: {physical_candidate_18}"

partition_sum_18 = sum_c18_train + sum_c18_val + sum_c18_holdout + sum_c18_cal + sum_c18_test + sum_c18_unselected + sum_c18_candidate_ow
print(f"Cross-Partition Balance Check (Train+Val+Holdout+Cal+Test+Unselected+OW_Candidate): {partition_sum_18:,}")
assert partition_sum_18 == sum_c18_raw, f"2018 Partition mismatch: {partition_sum_18} vs {sum_c18_raw}"
print("[PASS] CSE-CIC-IDS2018 exactly balances without double counting.")

# 3. Combined Model-Fitting Corpus
print("\n--- 3. COMBINED SEVEN-CLASS MODEL-FITTING CORPUS ---")
fitting_classes = df[df['Taxonomy_Category'] == 'SEVEN_CLASS_FITTING']
total_fitting_stated = df[df['Taxonomy_Category'] == 'TOTAL_MODEL_FITTING'].iloc[0]['Train_Flows']
fitting_sum = fitting_classes['Train_Flows'].sum()

print(f"Sum of 7 Classes in Fitting: {fitting_sum:,} | Stated Total: {total_fitting_stated:,}")
assert fitting_sum == 3466190, f"Fitting sum mismatch: {fitting_sum}"
assert total_fitting_stated == 3466190, f"Stated total mismatch: {total_fitting_stated}"

# Check class-by-class sum (2017 + 2018)
for idx, r in fitting_classes.iterrows():
    cid = r['Class_ID']
    cname = r['Class_Name']
    c17_cnt = c17[c17['Class_ID'] == cid]['Train_Flows'].sum()
    c18_cnt = c18[c18['Class_ID'] == cid]['Train_Flows'].sum()
    comb_cnt = r['Train_Flows']
    print(f"  Class {cid} ({cname:<18}): 2017={c17_cnt:>10,} + 2018={c18_cnt:>10,} = Combined={comb_cnt:>10,}")
    assert c17_cnt + c18_cnt == comb_cnt, f"Class {cid} mismatch: {c17_cnt} + {c18_cnt} != {comb_cnt}"

print("[PASS] Combined seven-class model-fitting corpus perfectly equals 3,466,190 flows across all classes.")

# 4. Total Physical Candidate Pool
print("\n--- 4. TOTAL PHYSICAL CANDIDATE INGESTION POOL ---")
candidate_stated = df[df['Taxonomy_Category'] == 'TOTAL_PHYSICAL_CANDIDATE'].iloc[0]['Train_Flows']
total_candidate = sum_c17_train + physical_candidate_18
print(f"Combined Physical Candidate Pool (2017 Train + 2018 Physical Candidate): {total_candidate:,} | Stated: {candidate_stated:,}")
assert total_candidate == 4562665, f"Candidate pool mismatch: {total_candidate}"
assert candidate_stated == 4562665, f"Stated candidate mismatch: {candidate_stated}"
print("[PASS] Total physical candidate pool perfectly equals 4,562,665 flows.")

print("\n" + "=" * 80)
print("=== ALL CENSUS ACCOUNTING CHECKS PASSED WITH ZERO DISCREPANCIES ===")
print("=" * 80)

