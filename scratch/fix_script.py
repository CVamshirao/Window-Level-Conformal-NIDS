with open('scratch/execute_c1_c9_corrections.py', 'r', encoding='utf-8') as f:
    text = f.read()

# Replace f"""# Final Corrected Scientific with standard multiline string
text = text.replace('final_corrected_report_text = f"""# Final Corrected Scientific', 'final_corrected_report_text = """# Final Corrected Scientific')

# Replace the {audit_manifest_dict.get(...)} placeholders with explicit markers
audit_12_files = [
    "PHASE4_COMPLETE_SCIENTIFIC_AUDIT_REPORT.md",
    "PHASE4_MODEL_TRAINING_AUDIT.csv",
    "PHASE4_DATASET_INTEGRITY_AUDIT.csv",
    "PHASE4_SCORE_MATRIX_AUDIT.csv",
    "PHASE4_CALIBRATION_AUDIT.csv",
    "PHASE4_T4_RECOMPUTATION_REPORT.md",
    "PHASE4_CONFIRMATORY_TEST_AUDIT.csv",
    "PHASE4_PIPELINE_SMOKE_TESTS.csv",
    "PHASE4_FIGURE_AND_TABLE_AUDIT.csv",
    "PHASE4_ARTIFACT_INTEGRITY_AUDIT.csv",
    "PHASE4_SCIENTIFIC_CONCLUSIONS_AUDIT.md",
    "calibration_window_reconciliation.csv"
]

for k in audit_12_files:
    target = "{audit_manifest_dict.get('" + k + "', 'N/A')}"
    placeholder = "HASH_PLACEHOLDER_" + k
    text = text.replace(target, placeholder)

replacement_code = """
for fname in audit_12_files:
    placeholder = "HASH_PLACEHOLDER_" + fname
    final_corrected_report_text = final_corrected_report_text.replace(placeholder, audit_manifest_dict.get(fname, "N/A"))
"""

anchor = 'for d in [AUDIT_DIR_1, AUDIT_DIR_2]:\n    with open(os.path.join(d, "PHASE4_FINAL_CORRECTED_SCIENTIFIC_REPORT.md")'
idx = text.find(anchor)
if idx != -1:
    text = text[:idx] + replacement_code + '\n' + text[idx:]

with open('scratch/execute_c1_c9_corrections.py', 'w', encoding='utf-8') as f:
    f.write(text)

print('Fixed execute_c1_c9_corrections.py successfully!')
