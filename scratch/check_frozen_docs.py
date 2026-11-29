import os, hashlib

def hash_file(path):
    if not os.path.exists(path):
        return None
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

frozen_docs = [
    'audit_workspace/staging/GLM_R1_R2_Submission_Package/R1_PHASE4_FEASIBILITY_AND_FREEZE/02_FROZEN_METHODOLOGY_DOCUMENTS/NIDS_Methodology_Final_v3.2.3.pdf',
    'audit_workspace/staging/GLM_R1_R2_Submission_Package/R1_PHASE4_FEASIBILITY_AND_FREEZE/02_FROZEN_METHODOLOGY_DOCUMENTS/NIDS_v3.2.3_Final_Clarification_Erratum.pdf',
    'audit_workspace/staging/GLM_R1_R2_Submission_Package/R1_PHASE4_FEASIBILITY_AND_FREEZE/01_APPROVAL_AND_REPORTS/PHASE4_FREEZE_EXECUTION_REPORT.md',
    'audit_workspace/staging/GLM_R1_R2_Submission_Package/R1_PHASE4_FEASIBILITY_AND_FREEZE/03_FREEZE_SPECIFICATIONS/freeze_file_template.yaml',
    'phase4_confirmatory/freeze_file_template.yaml'
]

print('=== Frozen Documents Checksums ===')
for doc in frozen_docs:
    print(f'{doc} ({os.path.getsize(doc) if os.path.exists(doc) else 0} B): {hash_file(doc)}')

print('\n=== PHASE4_CONFIRMATORY_TEST_AUDIT.csv ===')
with open('audit_workspace/phase4_final_audit/PHASE4_CONFIRMATORY_TEST_AUDIT.csv', 'r', encoding='utf-8') as f:
    print(f.read())
