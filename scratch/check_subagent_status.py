import json
import os

path = r'C:\Users\vamshi rao\.gemini\antigravity\brain\d1c18248-75ad-4788-9f59-169a2b49fba6\.system_generated\logs\transcript.jsonl'
with open(path, 'r', encoding='utf-8') as f:
    lines = [json.loads(line) for line in f]

print("Total lines:", len(lines))
for entry in lines[-10:]:
    step = entry.get('step_index')
    src = entry.get('source')
    typ = entry.get('type')
    th = entry.get('thinking', '')
    if th:
        th = th[:150].replace('\n', ' ')
    tc = entry.get('tool_calls', [])
    tc_names = [t.get('name') for t in tc] if tc else []
    print(f"Step {step} | {src} | {typ} | Tools: {tc_names} | Th: {th}")

print("\n--- Latest Cell Output ---")
for entry in reversed(lines):
    content = entry.get('content', '')
    if content and '>>> Starting Training:' in content:
        print(content[-600:])
        break
