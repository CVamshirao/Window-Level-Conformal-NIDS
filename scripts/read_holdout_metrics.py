import os

fpath = "extracted_colab_outputs/cell_15_metrics.txt"
with open(fpath, "r", encoding="utf-8", errors="ignore") as fp:
    lines = fp.readlines()

print(f"Total lines: {len(lines)}")
for i, l in enumerate(lines):
    if "HOLDOUT" in l or "Holdout" in l:
        print(f"Line {i}: {l.strip()[:100]}")
        for j in range(max(0, i-2), min(len(lines), i+15)):
            print(f"  [{j}] {lines[j].strip()}")
        print("-" * 50)

