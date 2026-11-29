import json

path = r'C:\Users\vamshi rao\.gemini\antigravity\brain\d1c18248-75ad-4788-9f59-169a2b49fba6\.system_generated\logs\transcript.jsonl'
with open(path, 'r', encoding='utf-8') as f:
    for line in f:
        obj = json.loads(line)
        content = obj.get('content', '')
        if 'RF_Combined_Seed_2026' in content and 'SHA' in content:
            print("Found RF 2026 SHA line:")
            print(content)
