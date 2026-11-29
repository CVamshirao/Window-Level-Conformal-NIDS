import json

with open(r'C:\Users\vamshi rao\.gemini\antigravity\brain\d1c18248-75ad-4788-9f59-169a2b49fba6\.system_generated\logs\transcript.jsonl', 'r', encoding='utf-8') as f:
    lines = [json.loads(l) for l in f]

content = lines[48]['content']
s = content.split('```json\n')[1].rsplit('```', 1)[0]
data = json.loads(s, strict=False)

for x in data:
    print(f"Cell {x['idx']:2d} | len: {x.get('outLen', 0):5d} | {repr(x.get('snippet', ''))[:80]}")

