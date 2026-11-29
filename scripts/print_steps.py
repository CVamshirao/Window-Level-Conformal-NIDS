import json

transcript_path = r"C:\Users\vamshi rao\.gemini\antigravity\brain\844822c2-6fa7-4afa-a5c3-13c4ea495c8e\.system_generated\logs\transcript_full.jsonl"

with open(transcript_path, 'r', encoding='utf-8') as f:
    for line in f:
        d = json.loads(line)
        step = d.get('step_index')
        if step in [1481, 1523, 1532, 1535, 1544, 1547, 1550, 1553, 1555]:
            print("="*60)
            print(f"STEP {step}:")
            print(d.get('content'))

