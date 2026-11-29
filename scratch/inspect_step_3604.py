import json

path = r'C:\Users\vamshi rao\.gemini\antigravity\brain\d1c18248-75ad-4788-9f59-169a2b49fba6\.system_generated\logs\transcript.jsonl'
with open(path, 'r', encoding='utf-8') as f:
    for line in f:
        obj = json.loads(line)
        if obj.get('step_index') == 3604:
            print("=== Step 3604 ===")
            content = obj.get('content', '')
            try:
                # Content has markdown ```json ... ```
                raw = content.split('```json\n')[1].split('\n```')[0]
                data = json.loads(raw)
                print("Text snippet:\n", data.get('textSnippet'))
            except Exception as e:
                print("Parse error:", e)
                print(content)

