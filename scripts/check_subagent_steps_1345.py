import json

transcript_path = r"C:\Users\vamshi rao\.gemini\antigravity\brain\844822c2-6fa7-4afa-a5c3-13c4ea495c8e\.system_generated\logs\transcript_full.jsonl"

with open(transcript_path, 'r', encoding='utf-8') as f:
    for line in f:
        d = json.loads(line)
        step = d.get('step_index')
        if 1345 <= step <= 1390:
            tc = d.get('tool_calls')
            if tc and 'evaluate_script' in tc[0].get('name', ''):
                summ = tc[0].get('args', {}).get('toolSummary', '')
                print(f"Step {step}: {summ}")
            c = str(d.get('content', ''))
            if 'Manifest' in c or 'Model Verified' in c or 'Score Verified' in c or 'FINALIZING' in c:
                for l in c.splitlines():
                    if 'Verified' in l or 'bytes' in l or 'SHA' in l or 'Status' in l:
                        print(f"  {l[:100]}")

