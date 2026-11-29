import json
import re

for fname in ["cell_15_metrics.txt", "cell_16_cross_seed.txt", "cell_17_roc_pr.txt", "cell_18_importance.txt", "cell_20_summary.txt"]:
    fpath = f"extracted_colab_outputs/{fname}"
    with open(fpath, "r", encoding="utf-8", errors="ignore") as fp:
        raw = fp.read()
    # Find json content
    m = re.search(r'```json\s*"?(.*?)"?\s*```', raw, re.DOTALL)
    print(f"\n=======================================================")
    print(f"FILE: {fname}")
    print(f"=======================================================")
    if m:
        content = m.group(1).encode().decode('unicode_escape')
        print(content[:3000])
        if len(content) > 3000:
            print(f"\n... [Truncated: Total length {len(content)} chars]")
    else:
        print(raw[:2000])

