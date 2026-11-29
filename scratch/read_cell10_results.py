with open('scratch/step_3776_output.txt', 'r', encoding='utf-8') as f:
    text = f.read()

import json
try:
    raw = text.split('```json\n')[1].split('\n```')[0]
    data = json.loads(raw, strict=False)
    out = data.get('output', '')
    print("=== Output from Cell 10 ===")
    for line in out.split('\n'):
        if any(k in line for k in ['Evaluating', 'LGBM', 'XGB', 'RF', 'Stress', 'Saved', 'COMPLETE']):
            print(line)
except Exception as e:
    print("Error:", e)

