import json

path = r'C:\Users\vamshi rao\.gemini\antigravity\brain\d1c18248-75ad-4788-9f59-169a2b49fba6\.system_generated\logs\transcript.jsonl'
with open(path, 'r', encoding='utf-8') as f:
    lines = [json.loads(line) for line in f]

for entry in reversed(lines):
    content = entry.get('content', '')
    if 'Parallel(n_jobs=2)' in content or 'elapsed:' in content or 'done' in content:
        print("Progress output from step:", entry.get('step_index'))
        lines_out = [l for l in content.split('\n') if any(k in l for k in ['Parallel', 'elapsed', 'done', 'tree', 'RAM', 'SUCCESS'])]
        print('\n'.join(lines_out[-10:]))
        break
