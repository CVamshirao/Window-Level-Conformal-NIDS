import os

p2 = r"deliverables\phase_B\models\lightgbm_c1_seed_2028\model.txt"
if os.path.exists(p2):
    with open(p2, "r", encoding="utf-8", errors="ignore") as fp:
        lines = fp.readlines()
        for i, line in enumerate(lines):
            if "446128" in line:
                print(f"Line {i}: {line.strip()}")
                for j in range(max(0, i-5), min(len(lines), i+6)):
                    print(f"  [{j}] {lines[j].strip()}")

