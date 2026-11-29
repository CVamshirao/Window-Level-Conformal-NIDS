import json

path = r'C:\Users\vamshi rao\.gemini\antigravity\brain\d1c18248-75ad-4788-9f59-169a2b49fba6\.system_generated\logs\transcript.jsonl'
with open(path, 'r', encoding='utf-8') as f:
    lines = [json.loads(line) for line in f]

for entry in reversed(lines):
    content = entry.get('content', '')
    if 'RF_Combined_Seed_2026' in content:
        for line in content.split('\n'):
            if any(k in line for k in ['done', 'elapsed', 'SUCCESS', 'Time', 'saved', 'RAM', 'tree']):
                print(line)
        break
