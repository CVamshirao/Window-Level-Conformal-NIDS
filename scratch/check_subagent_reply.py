import json

path = r'C:\Users\vamshi rao\.gemini\antigravity\brain\d1c18248-75ad-4788-9f59-169a2b49fba6\.system_generated\logs\transcript.jsonl'
with open(path, 'r', encoding='utf-8') as f:
    lines = [json.loads(line) for line in f]

print("Total lines now:", len(lines))
for entry in lines[3792:]:
    step = entry.get('step_index')
    th = entry.get('thinking', '')
    tc = entry.get('tool_calls', [])
    content = entry.get('content', '')
    tc_names = [t.get('name') for t in tc] if tc else []
    print(f"Step {step}: Tools: {tc_names}")
    if th:
        print("  Th:", th[:150].replace('\n', ' '))
    if content and len(content) < 400:
        print("  Content:", content.replace('\n', ' '))
