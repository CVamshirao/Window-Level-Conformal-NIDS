import json

with open(r'C:\Users\vamshi rao\.gemini\antigravity\brain\062d6559-4d4f-4d4d-aa26-0535fcc25f3d\.system_generated\logs\transcript_full.jsonl', 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        if idx >= 9625 and idx <= 9645:
            obj = json.loads(line)
            src = obj.get('source')
            typ = obj.get('type')
            tc = obj.get('tool_calls', [])
            tc_names = [t.get('name') for t in tc] if tc else []
            content = obj.get('content', '')
            if content:
                content = content[:150].replace('\n', ' ')
            print(f"Line {idx}, step {obj.get('step_index')}, {src}, {typ}, {tc_names}, {content}")
