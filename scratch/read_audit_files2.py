with open('audit_workspace/phase4_final_audit/PHASE4_T4_INPUT_PROVENANCE.md', 'r', encoding='utf-8') as f:
    lines = f.readlines()
    print('=== PHASE4_T4_INPUT_PROVENANCE.md (Lines 100 to end) ===')
    print(''.join(lines[100:]))

with open('audit_workspace/phase4_final_audit/PHASE4_FINAL_CORRECTED_SCIENTIFIC_REPORT.md', 'r', encoding='utf-8') as f:
    text = f.read()
    print('\n=== Section 8 of PHASE4_FINAL_CORRECTED_SCIENTIFIC_REPORT.md ===')
    idx = text.find('## 8.')
    if idx != -1:
        print(text[idx:idx+2500])
    else:
        print('Section 8 not found directly, searching "SHA-256":')
        idx2 = text.find('SHA-256')
        print(text[idx2:idx2+1500])
