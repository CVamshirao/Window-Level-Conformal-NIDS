import json

p = r'C:\Users\vamshi rao\.gemini\antigravity\brain\5e00b84b-4ebf-4db7-9aab-17fcb28146b7\.system_generated\logs\transcript.jsonl'
with open(p, 'r', encoding='utf-8') as f:
    for line_idx, line in enumerate(f):
        if 'precision_recall_fscore_support' in line or 'classification_report' in line:
            obj = json.loads(line)
            step_idx = obj.get('step_index')
            print(f"Line {line_idx}, step {step_idx}")
            tool_calls = obj.get('tool_calls', [])
            for tc in tool_calls:
                fn = tc.get('args', {}).get('function', '')
                if fn:
                    with open(f'scratch/metric_code_{step_idx}.txt', 'w', encoding='utf-8') as out:
                        out.write(fn)
                    print(f"Wrote scratch/metric_code_{step_idx}.txt, len={len(fn)}")

