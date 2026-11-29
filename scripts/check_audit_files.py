import os

audit_dir = "reports/comprehensive_dissertation_audit"
for f in os.listdir(audit_dir):
    fpath = os.path.join(audit_dir, f)
    if os.path.isfile(fpath):
        with open(fpath, "r", encoding="utf-8", errors="ignore") as fp:
            content = fp.read()
            found = []
            for t in ["139,342", "139342", "446,128", "446128", "287,695", "287695", "6,704", "6704", "52,918", "77,429"]:
                if t in content:
                    found.append(t)
            if found:
                print(f"File {f}: found {found}")

