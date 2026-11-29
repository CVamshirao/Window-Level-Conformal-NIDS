import json

path = r'C:\Users\vamshi rao\.gemini\antigravity\brain\d1c18248-75ad-4788-9f59-169a2b49fba6\.system_generated\logs\transcript.jsonl'
with open(path, 'r', encoding='utf-8') as f:
    for line in f:
        if 'f378bc4f' in line:
            obj = json.loads(line)
            content = obj.get('content', '')
            if content:
                for l in content.split('\n'):
                    if 'f378bc4f' in l:
                        print(l)
            tc = obj.get('tool_calls', [])
            for t in tc:
                arg_str = json.dumps(t.get('args', {}))
                if 'f378bc4f' in arg_str:
                    print(arg_str[:300])
