import json

path = r'C:\Users\vamshi rao\.gemini\antigravity\brain\1009d6ea-d805-4b86-b689-95f4e79ad226\.system_generated\logs\transcript.jsonl'
with open(path, 'r', encoding='utf-8', errors='ignore') as f:
    lines = f.readlines()

print(f"Total steps: {len(lines)}")
for i in range(max(0, len(lines)-15), len(lines)):
    d = json.loads(lines[i])
    s = d.get('source')
    t = d.get('type')
    tc = [x.get('name') for x in d.get('tool_calls', [])]
    c = str(d.get('content', ''))[:150].replace('\n', ' ')
    idx = d.get('step_index')
    print(f"Step {idx}: {s} | {t} | tc={tc} | {c}")
