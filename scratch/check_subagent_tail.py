import json

path = r'C:\Users\vamshi rao\.gemini\antigravity\brain\9c2a7929-0b0e-4776-9e78-85db8b527827\.system_generated\logs\transcript.jsonl'
with open(path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

print("Subagent transcript lines:", len(lines))
for l in lines[-10:]:
    d = json.loads(l)
    print(f"Step {d.get('step_index')}: {d.get('source')} | {d.get('type')}")
    tool_calls = d.get('tool_calls', [])
    if tool_calls:
        print("  Tool calls:", [tc.get('name') for tc in tool_calls])
    if d.get('content'):
        print("  Content preview:", str(d.get('content'))[:200].replace('\n', ' '))
