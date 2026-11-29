import os

keywords = ["SEVERITY_WEIGHTED", "UNIFORM", "calibration_thresholds.json", "0.142769", "0.142739", "0.249847", "0.199859", "0.142721", "0.249871"]

for root, dirs, files in os.walk('.'):
    if any(p in root for p in ['.venv', '.git', '__pycache__', 'node_modules']):
        continue
    for f in files:
        if f.endswith(('.json', '.yaml', '.yml', '.py', '.csv', '.md', '.txt')):
            p = os.path.join(root, f)
            try:
                with open(p, 'r', encoding='utf-8', errors='ignore') as fp:
                    content = fp.read()
                    for kw in keywords:
                        if kw in content:
                            print(f"Match [{kw}] in {p}")
            except:
                pass
