with open('scratch/step_3776_output.txt', 'r', encoding='utf-8') as f:
    text = f.read()

import json
raw = text.split('```json\n')[1].split('\n```')[0]
data = json.loads(raw, strict=False)
out = data.get('output', '')
print("Total length of output:", len(out))
print("\n--- First 3000 chars ---\n", out[:3000])
print("\n--- Last 3000 chars ---\n", out[-3000:])

