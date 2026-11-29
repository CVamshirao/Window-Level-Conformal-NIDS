import json

path = r'C:\Users\vamshi rao\.gemini\antigravity\brain\1009d6ea-d805-4b86-b689-95f4e79ad226\.system_generated\logs\transcript.jsonl'
with open(path, 'r', encoding='utf-8', errors='ignore') as f:
    lines = f.readlines()

d = json.loads(lines[-1])
print(d.get('content')[:1500])

