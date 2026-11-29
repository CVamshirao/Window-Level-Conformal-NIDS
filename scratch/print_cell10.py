import json

path = r'C:\Users\vamshi rao\.gemini\antigravity\brain\d1c18248-75ad-4788-9f59-169a2b49fba6\.system_generated\logs\transcript.jsonl'
with open(path, 'r', encoding='utf-8') as f:
    for line in f:
        obj = json.loads(line)
        if obj.get('step_index') == 3614:
            content = obj.get('content', '')
            raw = content.split('```json\n')[1].split('\n```')[0]
            data = json.loads(raw, strict=False)
            print("=== Full Cell 10 Code ===")
            print(data.get('cell10', ''))

