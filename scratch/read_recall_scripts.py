import os

p = "scripts/audit_recalls_exact.py"
if os.path.exists(p):
    print(f"=== {p} ===")
    with open(p) as f:
        print(f.read())

p2 = "scripts/run_stage4_m2_evaluation.py"
if os.path.exists(p2):
    print(f"\n=== {p2} ===")
    with open(p2) as f:
        print(f.read()[:2000])
