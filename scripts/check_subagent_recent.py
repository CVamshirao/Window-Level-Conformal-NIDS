import json

with open(r'C:\Users\vamshi rao\.gemini\antigravity\brain\d1c18248-75ad-4788-9f59-169a2b49fba6\.system_generated\logs\transcript.jsonl', 'r', encoding='utf-8') as f:
    lines = [json.loads(l) for l in f]

for i in range(85, min(len(lines), 102)):
    d = lines[i]
    step = d.get('step_index')
    tc = d.get('tool_calls')
    if tc:
        print(f"Step {step}: Tool: {tc[0]['name']} | summary: {tc[0].get('args', {}).get('toolSummary')}")
    c = str(d.get('content', ''))
    if c and not tc:
        print(f"Step {step}: Content: {c[:100]}")

