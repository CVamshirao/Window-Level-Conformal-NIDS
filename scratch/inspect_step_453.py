import json

p = r'C:\Users\vamshi rao\.gemini\antigravity\brain\5e00b84b-4ebf-4db7-9aab-17fcb28146b7\.system_generated\logs\transcript.jsonl'
with open(p, 'r', encoding='utf-8') as f:
    for line_idx, line in enumerate(f):
        if 415 <= line_idx <= 465:
            obj = json.loads(line)
            tool_calls = obj.get('tool_calls', [])
            content = obj.get('content', '')
            step_idx = obj.get('step_index')
            if tool_calls:
                for tc in tool_calls:
                    print(f"Step {step_idx} Call: {tc.get('name')} | {tc.get('args', {}).get('toolSummary', '')}")
                    fn = tc.get('args', {}).get('function', '')
                    if fn:
                        print("Function:", fn[:200])
            if content and len(content) > 20:
                print(f"Step {step_idx} Content:", content[:300])

