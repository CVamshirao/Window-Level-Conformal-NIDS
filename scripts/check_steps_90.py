import json

with open(r'C:\Users\vamshi rao\.gemini\antigravity\brain\d1c18248-75ad-4788-9f59-169a2b49fba6\.system_generated\logs\transcript_full.jsonl', 'r', encoding='utf-8') as f:
    lines = [json.loads(l) for l in f]

for i in range(90, len(lines)):
    d = lines[i]
    tc = d.get('tool_calls')
    if tc:
        print(f"Step {d.get('step_index')}: {tc[0].get('name')} | {tc[0].get('args')}")
    c = str(d.get('content', ''))
    if c and not tc:
        print(f"Step {d.get('step_index')}: Content snippet: {c[:150]}")

