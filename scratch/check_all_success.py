import json

path = r'C:\Users\vamshi rao\.gemini\antigravity\brain\d1c18248-75ad-4788-9f59-169a2b49fba6\.system_generated\logs\transcript.jsonl'
with open(path, 'r', encoding='utf-8') as f:
    lines = [json.loads(line) for line in f]

print("Total lines:", len(lines))
for entry in reversed(lines):
    content = entry.get('content', '')
    if content and 'SUCCESS' in content:
        print("Found SUCCESS entry at step:", entry.get('step_index'))
        print(content)
        break
