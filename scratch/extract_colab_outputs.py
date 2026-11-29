import json

path = r'C:\Users\vamshi rao\.gemini\antigravity\brain\d1c18248-75ad-4788-9f59-169a2b49fba6\.system_generated\logs\transcript.jsonl'
with open(path, 'r', encoding='utf-8') as f:
    lines = [json.loads(line) for line in f]

print("Total lines:", len(lines))
for entry in lines:
    step = entry.get('step_index', 0)
    if step >= 3600 and step <= 3790:
        content = entry.get('content', '')
        if 'Cell 8' in content or 'Cell 9' in content or 'Cell 10' in content or 'MANIFEST' in content or 'METRICS' in content or 'SCORES' in content or 'Macro-F1' in content:
            print(f"=== Step {step} ===")
            print(content[:1500])
            print("...\n")

