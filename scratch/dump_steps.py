import json

path = r'C:\Users\vamshi rao\.gemini\antigravity\brain\d1c18248-75ad-4788-9f59-169a2b49fba6\.system_generated\logs\transcript.jsonl'
with open(path, 'r', encoding='utf-8') as f:
    lines = [json.loads(line) for line in f]

for step_idx in [3776, 3779, 3782, 3785]:
    for entry in lines:
        if entry.get('step_index') == step_idx:
            content = entry.get('content', '')
            with open(f'scratch/step_{step_idx}_output.txt', 'w', encoding='utf-8') as out:
                out.write(content)
            print(f"Dumped step {step_idx}: length {len(content)}")

