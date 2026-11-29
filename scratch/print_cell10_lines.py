with open('scratch/step_3776_output.txt', 'r', encoding='utf-8') as f:
    text = f.read()

import json
raw = text.split('```json\n')[1].split('\n```')[0]
data = json.loads(raw, strict=False)
out = data.get('output', '')

lines = out.split('\n')
print(f"Total lines in output: {len(lines)}")
for idx, line in enumerate(lines):
    if line.startswith('--- Evaluating') or line.startswith('  [Stress Test OK]') or line.startswith('>>>') or 'Saved' in line or line.startswith('  LGBM') or line.startswith('  XGB') or line.startswith('  RF'):
        print(f"L{idx:02d}: {line}")

