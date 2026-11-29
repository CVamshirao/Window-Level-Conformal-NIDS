import os
import re

patterns = ["246560", "246,560", "831529", "831,529", "831323", "831,323", "91af0863427bd0e6"]

results = []

for root, dirs, files in os.walk("."):
    if ".venv" in root or ".git" in root:
        continue
    for file in files:
        if file.endswith(('.json', '.md', '.csv', '.py', '.txt')):
            p = os.path.join(root, file)
            try:
                with open(p, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                    for pat in patterns:
                        if pat in content:
                            results.append((p, pat))
            except Exception:
                pass

print(f"Total occurrences found: {len(results)}")
for p, pat in results:
    print(f"File: {p} | Pattern: {pat}")

