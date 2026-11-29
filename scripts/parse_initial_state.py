import re
import json

with open("scripts/mendeley_html.html", "r", encoding="utf-8") as f:
    html = f.read()

m = re.search(r'window\.INITIAL_STATE\s*=\s*(\{.*?\});\s*</script>', html, re.DOTALL)
if m:
    raw_json = m.group(1)
    state = json.loads(raw_json)
    print("INITIAL_STATE keys:", list(state.keys()))
    with open("scripts/mendeley_initial_state.json", "w", encoding="utf-8") as out:
        json.dump(state, out, indent=2)
    print("Saved to scripts/mendeley_initial_state.json")
    
    # Check dataset data
    dataset = state.get("dataset", {}).get("data", {})
    print("Dataset keys:", list(dataset.keys()))
    print("Name:", dataset.get("name"))
    print("Version:", dataset.get("version"))
    print("Files in dataset:", len(dataset.get("files", [])))
    for f in dataset.get("files", [])[:10]:
        print(" ", f.get("name"), "| size:", f.get("size"), "| id:", f.get("id"))
else:
    print("Could not match INITIAL_STATE")

