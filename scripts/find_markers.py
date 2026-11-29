import json

transcript_path = r"C:\Users\vamshi rao\.gemini\antigravity\brain\844822c2-6fa7-4afa-a5c3-13c4ea495c8e\.system_generated\logs\transcript_full.jsonl"

markers = ["CHUNKED SCORE MATRIX", "MANIFEST GENERATOR", "MODEL LOADING", "PREFLIGHT", "INGESTION"]

with open(transcript_path, 'r', encoding='utf-8') as f:
    for line in f:
        d = json.loads(line)
        c = d.get('content', '')
        if isinstance(c, str):
            for m in markers:
                if m in c:
                    print(f"Marker '{m}' found in step {d.get('step_index')}, len={len(c)}")
                    # print snippet
                    idx = c.find(m)
                    print(f"  Snippet: {repr(c[idx:idx+120])}")

