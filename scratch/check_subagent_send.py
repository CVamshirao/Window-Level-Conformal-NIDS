import json

path = r'C:\Users\vamshi rao\.gemini\antigravity\brain\1009d6ea-d805-4b86-b689-95f4e79ad226\.system_generated\logs\transcript.jsonl'
with open(path, 'r', encoding='utf-8', errors='ignore') as f:
    lines = f.readlines()

print(f"Total steps: {len(lines)}")
for i, l in enumerate(lines):
    d = json.loads(l)
    tc = [x.get('name') for x in d.get('tool_calls', [])]
    if 'send_message' in tc:
        print(f"FOUND send_message at step {d.get('step_index')}:")
        for call in d.get('tool_calls'):
            if call.get('name') == 'send_message':
                print(call.get('args', {}).get('Message')[:2000])

last = json.loads(lines[-1])
print(f"Latest step: {last.get('step_index')} {last.get('source')} {last.get('type')}")

