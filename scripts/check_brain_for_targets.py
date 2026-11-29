import os

brain_dir = r"C:\Users\vamshi rao\.gemini\antigravity\brain\062d6559-4d4f-4d4d-aa26-0535fcc25f3d"
for root, dirs, files in os.walk(brain_dir):
    for f in files:
        if f.endswith((".md", ".json", ".jsonl", ".txt")):
            p = os.path.join(root, f)
            try:
                with open(p, "r", encoding="utf-8", errors="ignore") as fp:
                    content = fp.read()
                    if "446,128" in content or "446128" in content:
                        print(f"Found 446,128 in brain file: {p}")
                    if "139,342" in content or "139342" in content:
                        print(f"Found 139,342 in brain file: {p}")
            except:
                pass

