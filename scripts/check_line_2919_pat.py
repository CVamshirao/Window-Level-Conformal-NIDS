import json

with open(r"C:\Users\vamshi rao\.gemini\antigravity\brain\062d6559-4d4f-4d4d-aa26-0535fcc25f3d\.system_generated\logs\transcript.jsonl", encoding="utf-8") as f:
    for idx, line in enumerate(f, 1):
        if idx == 2919:
            for pat in ["175,274", "175274", "8,209", "8209"]:
                if pat in line:
                    print(f"Matched pattern '{pat}' in line 2919")
                    # find where
                    p = line.find(pat)
                    print("Context:", line[max(0, p-200):min(len(line), p+200)])

