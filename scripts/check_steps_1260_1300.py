import json

transcript_path = r"C:\Users\vamshi rao\.gemini\antigravity\brain\844822c2-6fa7-4afa-a5c3-13c4ea495c8e\.system_generated\logs\transcript_full.jsonl"

with open(transcript_path, 'r', encoding='utf-8') as f:
    for line in f:
        d = json.loads(line)
        step = d.get('step_index')
        if 1259 <= step <= 1300:
            c = str(d.get('content', ''))
            if '[Model Verified]' in c or '[Score Verified]' in c or 'Manifest' in c or 'Model manifest' in c:
                print(f"Step {step}:")
                for l in c.splitlines():
                    if 'Verified' in l or 'bytes' in l or 'SHA' in l or 'Status' in l:
                        print(" ", l[:120])

