import json

p = r'C:\Users\vamshi rao\.gemini\antigravity\brain\5e00b84b-4ebf-4db7-9aab-17fcb28146b7\.system_generated\logs\transcript.jsonl'
with open(p, 'r', encoding='utf-8') as f:
    for line_idx, line in enumerate(f):
        if 505 <= line_idx <= 535:
            obj = json.loads(line)
            content = obj.get('content', '')
            step_idx = obj.get('step_index')
            if 'Script ran on page and returned' in content:
                print(f"Step {step_idx}:", content[:500])

