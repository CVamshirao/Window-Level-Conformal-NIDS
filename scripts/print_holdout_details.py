import re

fpath = "extracted_colab_outputs/cell_15_metrics.txt"
with open(fpath, "r", encoding="utf-8", errors="ignore") as fp:
    raw = fp.read()

# find all --- [HOLDOUT] sections
sections = re.findall(r'---\s*\[HOLDOUT\]\s*([^\n]+)[\s\S]*?(?=(?:---\s*\[HOLDOUT\]|\Z|\[Results Export\]))', raw)
for s in sections:
    print(f"\n=======================================================")
    print(f"HOLDOUT SECTION")
    print(f"=======================================================")
    print(s[:1500])

