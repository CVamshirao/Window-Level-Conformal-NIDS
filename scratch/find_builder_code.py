import json

p = r'C:\Users\vamshi rao\.gemini\antigravity\brain\5e00b84b-4ebf-4db7-9aab-17fcb28146b7\.system_generated\logs\transcript.jsonl'
with open(p, 'r', encoding='utf-8') as f:
    for line_idx, line in enumerate(f):
        if 'test_2018_afternoon' in line and 'parquet' in line:
            obj = json.loads(line)
            tool_calls = obj.get('tool_calls', [])
            for tc in tool_calls:
                fn = tc.get('args', {}).get('function', '')
                if 'test_2018_afternoon' in fn:
                    print(f"Line {line_idx} tool call function length: {len(fn)}")
                    # write out function to inspect
                    with open('scratch/found_afternoon_builder.js', 'w', encoding='utf-8') as out:
                        out.write(fn)
                    break

