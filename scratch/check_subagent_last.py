import json

path = r'C:\Users\vamshi rao\.gemini\antigravity\brain\d1c18248-75ad-4788-9f59-169a2b49fba6\.system_generated\logs\transcript.jsonl'
with open(path, 'r', encoding='utf-8') as f:
    lines = [json.loads(line) for line in f]

for entry in reversed(lines):
    if entry.get('thinking'):
        print(f"Step {entry.get('step_index')} thinking:")
        print(entry.get('thinking')[:500])
        break
