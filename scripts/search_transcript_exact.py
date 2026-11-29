import json

with open(r"C:\Users\vamshi rao\.gemini\antigravity\brain\062d6559-4d4f-4d4d-aa26-0535fcc25f3d\.system_generated\logs\transcript.jsonl", encoding="utf-8") as f:
    for line_num, line in enumerate(f, 1):
        if "175,274" in line or "175274" in line or "8,209" in line or "8209" in line:
            data = json.loads(line)
            print(f"Line {line_num}, step {data.get('step_index')}, source {data.get('source')}, type {data.get('type')}")

