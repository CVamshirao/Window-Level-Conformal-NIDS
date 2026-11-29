import os

for root, dirs, files in os.walk('.'):
    if any(p in root for p in ['.venv', '.git', '__pycache__', 'node_modules']):
        continue
    for f in files:
        if f.endswith('.py') or f.endswith('.ipynb'):
            p = os.path.join(root, f)
            try:
                content = open(p, 'r', encoding='utf-8', errors='ignore').read()
                if 'fig3_per_channel' in content:
                    print('Match:', p)
            except:
                pass
