import json

path = r'C:\Users\vamshi rao\.gemini\antigravity\brain\d1c18248-75ad-4788-9f59-169a2b49fba6\.system_generated\logs\transcript.jsonl'
with open(path, 'r', encoding='utf-8') as f:
    lines = [json.loads(line) for line in f]

for entry in reversed(lines):
    if entry.get('source') == 'MODEL' and entry.get('type') == 'GENERIC':
        print(f"Generic content from step {entry.get('step_index')}:")
        print(entry.get('content'))
        break
