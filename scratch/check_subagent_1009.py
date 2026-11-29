import json

path = r'C:\Users\vamshi rao\.gemini\antigravity\brain\1009d6ea-d805-4b86-b689-95f4e79ad226\.system_generated\logs\transcript.jsonl'
with open(path, 'r', encoding='utf-8', errors='ignore') as f:
    lines = f.readlines()

print("Total lines in subagent 1009d6ea:", len(lines))
for l in lines[-10:]:
    d = json.loads(l)
    print(f"Step {d.get('step_index')}: {d.get('source')} | {d.get('type')}")
    if d.get('tool_calls'):
        print('  Tool calls:', [tc.get('name') for tc in d.get('tool_calls')])
    if d.get('content'):
        print('  Content:', str(d.get('content'))[:300].replace('\n', ' '))

