import json

transcript_path = r"C:\Users\vamshi rao\.gemini\antigravity\brain\844822c2-6fa7-4afa-a5c3-13c4ea495c8e\.system_generated\logs\transcript_full.jsonl"

outputs = []

with open(transcript_path, 'r', encoding='utf-8') as f:
    for line in f:
        d = json.loads(line)
        c = d.get('content', '')
        if 'Script ran on page and returned:' in c:
            idx = c.find('```json\n')
            if idx != -1:
                raw_json = c[idx+8:].rsplit('```', 1)[0].strip()
                try:
                    p = json.loads(raw_json)
                    # Check what keys are in p
                    if isinstance(p, dict):
                        outputs.append((d.get('step_index'), list(p.keys()), str(p)[:200]))
                    elif isinstance(p, str):
                        outputs.append((d.get('step_index'), 'string', p[:200]))
                except Exception:
                    pass

print(f"Total script outputs found: {len(outputs)}")
for step, keys, preview in outputs[-25:]:
    print(f"Step {step}: {keys} -> {preview[:100]}")

