import json

with open(r'C:\Users\vamshi rao\.gemini\antigravity\brain\d1c18248-75ad-4788-9f59-169a2b49fba6\.system_generated\logs\transcript.jsonl', 'r', encoding='utf-8') as f:
    lines = [json.loads(l) for l in f]

for i in range(80, len(lines)):
    d = lines[i]
    tc = d.get('tool_calls')
    if tc:
        fn = tc[0].get('args', {}).get('function', '')
        if 'setValue' in fn or 'setText' in fn or 'import' in fn or 'os.path' in fn:
            print(f"Step {d.get('step_index')}: {fn[:200]}")

