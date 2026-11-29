import json

lines = open(r'C:\Users\vamshi rao\.gemini\antigravity\brain\062d6559-4d4f-4d4d-aa26-0535fcc25f3d\.system_generated\logs\transcript.jsonl', 'r', encoding='utf-8').readlines()
for line in reversed(lines):
    data = json.loads(line)
    if data.get('type') == 'USER_INPUT':
        print(f"User prompt step index: {data.get('step_index')}")
        print(data.get('content'))
        break

