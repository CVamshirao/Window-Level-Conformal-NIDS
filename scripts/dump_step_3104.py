import json

with open(r"C:\Users\vamshi rao\.gemini\antigravity\brain\062d6559-4d4f-4d4d-aa26-0535fcc25f3d\.system_generated\logs\transcript.jsonl", encoding="utf-8") as f:
    for line in f:
        d = json.loads(line)
        if d.get("step_index") == 3104:
            content = d.get("content", "")
            # save to a file to read easily
            with open("step_3104_report.md", "w", encoding="utf-8") as out:
                out.write(content)
            print(f"Wrote step 3104 report, length = {len(content)}")

