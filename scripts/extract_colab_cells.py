import json
import os

transcript_path = r"C:\Users\vamshi rao\.gemini\antigravity\brain\844822c2-6fa7-4afa-a5c3-13c4ea495c8e\.system_generated\logs\transcript_full.jsonl"

cell_outputs = {}

with open(transcript_path, 'r', encoding='utf-8') as f:
    for line in f:
        d = json.loads(line)
        c = d.get('content', '')
        if not isinstance(c, str):
            continue
            
        # Check evaluate_script return values containing JSON output
        if 'output' in c and ('Cell' in c or 'Run' in c or 'Matrix' in c or 'Manifest' in c or 'Figure' in c):
            if 'outputTail' in c or '"output":' in c:
                # Extract snippet
                idx = c.find('```json')
                if idx != -1:
                    raw_json = c[idx+7:].rsplit('```', 1)[0].strip()
                    try:
                        parsed = json.loads(raw_json)
                        if isinstance(parsed, dict) and 'output' in parsed:
                            out_text = parsed['output']
                            for key in ['Cell 5', 'Cell 6', 'Cell 7', 'Cell 8', 'Cell 9', 'Cell 10', 'Cell 11', 'Cell 12', 'Cell 13', 'Cell 14', 'Cell 15', 'FIGURE_CATALOG']:
                                if key in out_text:
                                    cell_outputs[key] = out_text
                    except Exception:
                        pass

print(f"Extracted cell outputs for: {list(cell_outputs.keys())}")
with open("extracted_cell_outputs.json", "w", encoding="utf-8") as out:
    json.dump(cell_outputs, out, indent=2)
print("Saved extracted_cell_outputs.json")

