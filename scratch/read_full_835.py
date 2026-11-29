import json

p = r'C:\Users\vamshi rao\.gemini\antigravity\brain\5e00b84b-4ebf-4db7-9aab-17fcb28146b7\.system_generated\logs\transcript_full.jsonl'
with open(p, 'r', encoding='utf-8') as f:
    for line_idx, line in enumerate(f):
        if line_idx == 835:
            obj = json.loads(line)
            fn = obj['tool_calls'][0]['args']['function']
            with open('scratch/full_untruncated_835.py', 'w', encoding='utf-8') as out:
                out.write(fn.replace("\\n", "\n").replace('\\"', '"'))
            print("Extracted untruncated 835, size:", len(fn))
            break

