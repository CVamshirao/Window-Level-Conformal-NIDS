import json

transcript_path = r"C:\Users\vamshi rao\.gemini\antigravity\brain\844822c2-6fa7-4afa-a5c3-13c4ea495c8e\.system_generated\logs\transcript_full.jsonl"

with open(transcript_path, 'r', encoding='utf-8') as f:
    for line in f:
        d = json.loads(line)
        if d.get('step_index') == 1259:
            print("STEP 1259:")
            print(d.get('content')[:2000])
            print("...")
            print(d.get('content')[-1500:])
            break

