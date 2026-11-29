import json

p = r'C:\Users\vamshi rao\.gemini\antigravity\brain\5e00b84b-4ebf-4db7-9aab-17fcb28146b7\.system_generated\logs\transcript.jsonl'
with open(p, 'r', encoding='utf-8') as f:
    for line_idx, line in enumerate(f):
        if 800 <= line_idx <= 1250:
            obj = json.loads(line)
            tool_calls = obj.get('tool_calls', [])
            content = obj.get('content', '')
            step_idx = obj.get('step_index')
            if tool_calls:
                for tc in tool_calls:
                    summary = tc.get('args', {}).get('toolSummary', '')
                    if 'materialize' in summary.lower() or 'afternoon' in summary.lower() or 'slice' in summary.lower() or 'cut' in summary.lower():
                        print(f"Step {step_idx}: {summary}")
            if content and '137,926' in content:
                print(f"Step {step_idx} Content Match 137,926!")

