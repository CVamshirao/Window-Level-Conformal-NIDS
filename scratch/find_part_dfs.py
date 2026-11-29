import json

path = r'C:\Users\vamshi rao\.gemini\antigravity\brain\d1c18248-75ad-4788-9f59-169a2b49fba6\.system_generated\logs\transcript.jsonl'
with open(path, 'r', encoding='utf-8') as f:
    for idx, line in enumerate(f):
        if 'part_dfs' in line:
            obj = json.loads(line)
            content = obj.get('content', '')
            tc = obj.get('tool_calls', [])
            print(f"Line {idx}, step {obj.get('step_index')}:")
            if content:
                print("Content:\n", content[:500])
            for t in tc:
                args = t.get('args', {})
                print("Tool call args:\n", json.dumps(args)[:500])

