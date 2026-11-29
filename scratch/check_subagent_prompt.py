import json

with open(r'C:\Users\vamshi rao\.gemini\antigravity\brain\062d6559-4d4f-4d4d-aa26-0535fcc25f3d\.system_generated\logs\transcript_full.jsonl', 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        if 'd1c18248-75ad-4788-9f59-169a2b49fba6' in line and ('invoke_subagent' in line or 'send_message' in line):
            obj = json.loads(line)
            print(f"Line {idx}, step {obj.get('step_index')}, source {obj.get('source')}:")
            tc = obj.get('tool_calls', [])
            for t in tc:
                print("Tool:", t.get('name'))
                print("Args:", json.dumps(t.get('args'))[:400])
