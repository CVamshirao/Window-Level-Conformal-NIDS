import json

with open(r"C:\Users\vamshi rao\.gemini\antigravity\brain\062d6559-4d4f-4d4d-aa26-0535fcc25f3d\.system_generated\logs\transcript.jsonl", encoding="utf-8") as f:
    for idx, line in enumerate(f, 1):
        if idx == 2919:
            d = json.loads(line)
            content = d.get("content", "")
            # search where 175,274 appears in content
            pos = content.find("175,274")
            if pos != -1:
                print("Context around 175,274:")
                print(content[max(0, pos-500):min(len(content), pos+500)])
            else:
                print("175,274 not found in content, checking other keys:")
                for k, v in d.items():
                    if "175,274" in str(v):
                        print(f"Found in key {k}")

