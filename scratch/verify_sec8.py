import os

def check_file(path):
    print("=== Checking:", path)
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
        if "HASH_PLACEHOLDER" in text:
            print("  ERROR: Placeholder found in", path)
        else:
            print("  OK: No placeholders found.")
        idx = text.find("## 8. Audit Deliverables")
        if idx != -1:
            print(text[idx:idx+1500])

check_file("audit_workspace/phase4_final_audit/PHASE4_FINAL_CORRECTED_SCIENTIFIC_REPORT.md")
check_file("14_FINAL_AUDIT/PHASE4_FINAL_CORRECTED_SCIENTIFIC_REPORT.md")

print("\n=== Manifest PHASE4_FINAL_AUDIT_SHA256SUMS.txt ===")
with open("14_FINAL_AUDIT/PHASE4_FINAL_AUDIT_SHA256SUMS.txt", "r", encoding="utf-8") as f:
    print(f.read())

print("=== Manifest PHASE4_FINAL_DOCUMENTATION_SHA256SUMS.txt ===")
with open("14_FINAL_AUDIT/PHASE4_FINAL_DOCUMENTATION_SHA256SUMS.txt", "r", encoding="utf-8") as f:
    print(f.read())
