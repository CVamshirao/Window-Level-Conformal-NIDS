import json

path = r'C:\Users\vamshi rao\.gemini\antigravity\brain\d1c18248-75ad-4788-9f59-169a2b49fba6\.system_generated\logs\transcript.jsonl'
with open(path, 'r', encoding='utf-8') as f:
    for line in f:
        obj = json.loads(line)
        step = obj.get('step_index', 0)
        if step >= 1150:
            content = obj.get('content', '')
            if 'LGBM_Combined_Seed_2028' in content:
                print(f"Step {step}:")
                for l in content.split('\n'):
                    if 'LGBM_Combined_Seed_2028' in l or 'saved' in l or 'SHA256' in l or 'Time' in l or 'Duration' in l:
                        print("  ", l)
