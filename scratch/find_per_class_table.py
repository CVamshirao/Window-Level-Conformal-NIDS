import json

p = r'C:\Users\vamshi rao\.gemini\antigravity\brain\5e00b84b-4ebf-4db7-9aab-17fcb28146b7\.system_generated\logs\transcript.jsonl'
with open(p, 'r', encoding='utf-8') as f:
    for line_idx, line in enumerate(f):
        if 'AFTERNOON_TEST_PER_CLASS_METRICS' in line:
            obj = json.loads(line)
            step_idx = obj.get('step_index')
            print(f"Line {line_idx}, step {step_idx}")
            tool_calls = obj.get('tool_calls', [])
            for tc in tool_calls:
                fn = tc.get('args', {}).get('function', '')
                if fn:
                    with open(f'scratch/per_class_code_{step_idx}.txt', 'w', encoding='utf-8') as out:
                        out.write(fn)
                    print(f"Wrote scratch/per_class_code_{step_idx}.txt, len={len(fn)}")
            content = obj.get('content', '')
            if content and 'class' in content.lower():
                print("Content preview:", content[:500])

