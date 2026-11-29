with open('audit_workspace/phase4_final_audit/PHASE4_MODEL_TRAINING_AUDIT.csv', 'r', encoding='utf-8') as f:
    print('=== PHASE4_MODEL_TRAINING_AUDIT.csv ===')
    print(f.read())

with open('audit_workspace/phase4_final_audit/PHASE4_SCIENTIFIC_CONCLUSIONS_AUDIT.md', 'r', encoding='utf-8') as f:
    print('\n=== PHASE4_SCIENTIFIC_CONCLUSIONS_AUDIT.md ===')
    print(f.read())

with open('audit_workspace/phase4_final_audit/PHASE4_T4_INPUT_PROVENANCE.md', 'r', encoding='utf-8') as f:
    print('\n=== PHASE4_T4_INPUT_PROVENANCE.md (First 100 lines) ===')
    lines = f.readlines()
    print(''.join(lines[:100]))
    if len(lines) > 100:
        print(f'... ({len(lines)-100} more lines)')
