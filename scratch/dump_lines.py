import json

p = r'C:\Users\vamshi rao\.gemini\antigravity\brain\5e00b84b-4ebf-4db7-9aab-17fcb28146b7\.system_generated\logs\transcript.jsonl'
lines_to_check = [417, 528, 835, 899]
with open(p, 'r', encoding='utf-8') as f:
    for line_idx, line in enumerate(f):
        if line_idx in lines_to_check:
            obj = json.loads(line)
            tool_calls = obj.get('tool_calls', [])
            for tc in tool_calls:
                fn = tc.get('args', {}).get('function', '')
                print(f"=== Line {line_idx} ===")
                print(fn[:400])

