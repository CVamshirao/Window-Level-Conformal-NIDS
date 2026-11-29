import json

with open(r'C:\Users\vamshi rao\.gemini\antigravity\brain\062d6559-4d4f-4d4d-aa26-0535fcc25f3d\.system_generated\logs\transcript_full.jsonl', 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        if idx >= 9580:
            obj = json.loads(line)
            tc = obj.get('tool_calls', [])
            for t in tc:
                if t.get('name') == 'send_message':
                    print(f"Line {idx}, step {obj.get('step_index')}: send_message to {t.get('args', {}).get('Recipient')}:")
                    print(t.get('args', {}).get('Message')[:300])
                    print("---")
