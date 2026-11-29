import os, glob

fnames = [
    'audit_workspace/phase4_final_audit/PHASE4_SCIENTIFIC_CONCLUSIONS_AUDIT.md',
    'audit_workspace/phase4_final_audit/PHASE4_T4_INPUT_PROVENANCE.md',
    'audit_workspace/phase4_final_audit/PHASE4_CALIBRATION_AUDIT.csv',
    'audit_workspace/phase4_final_audit/PHASE4_FINAL_CORRECTED_SCIENTIFIC_REPORT.md',
    'audit_workspace/phase4_final_audit/PHASE4_MODEL_TRAINING_AUDIT.csv'
]

for fname in fnames:
    print('===', fname)
    if os.path.exists(fname):
        with open(fname, 'r', encoding='utf-8') as f:
            content = f.read()
            for phrase in ['Paired Macro-Recall', 'invariance', 'invariant', '289,371', '287,690', 'clean benign', 'interpolation', '0.1428', '668767']:
                count = content.lower().count(phrase.lower())
                print(f'  phrase "{phrase}": {count} occurrences')
    else:
        print('  File not found!')
