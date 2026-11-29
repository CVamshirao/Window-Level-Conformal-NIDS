import os
import glob
import re

def search_numbers():
    targets = ["139,342", "139342", "446,128", "446128", "287,695", "287695", "6,704", "6704"]
    print("Searching for partition row count numbers across text files...")
    
    matches = []
    for root, dirs, files in os.walk("."):
        if ".venv" in root or ".git" in root or "frontend/node_modules" in root:
            continue
        for f in files:
            ext = os.path.splitext(f)[1].lower()
            if ext in [".md", ".json", ".csv", ".txt", ".py", ".ipynb", ".yaml", ".yml"]:
                fpath = os.path.join(root, f)
                try:
                    with open(fpath, "r", encoding="utf-8", errors="ignore") as fp:
                        content = fp.read()
                        for t in targets:
                            if t in content:
                                count = content.count(t)
                                matches.append((t, fpath, count))
                except Exception as e:
                    pass
                    
    print(f"Found {len(matches)} occurrences.")
    for t, p, c in sorted(matches, key=lambda x: (x[0], x[1])):
        print(f"[{t}] {p} ({c} times)")

if __name__ == "__main__":
    search_numbers()

