#!/usr/bin/env python3
import os

phrases = [
    "10-class multiclass",
    "supervised 10-class tree ensembles",
    "class_count=10",
    "10-class",
    "74 features",
    "74 input features",
    "source port plus 73",
    "74-feature",
    "source port (column 0)",
    "verified_results_table"
]

print("=== Scanning active files for C2 & C3 phrases ===")
for root, dirs, files in os.walk("."):
    if any(p in root for p in [".git", "__pycache__", ".pytest_cache", "venv", ".venv", "archive"]):
        continue
    for f in files:
        if f.endswith((".md", ".csv", ".json", ".yaml", ".py", ".ipynb")):
            p = os.path.normpath(os.path.join(root, f))
            try:
                with open(p, "r", encoding="utf-8", errors="ignore") as fp:
                    content = fp.read()
                    matches = []
                    for ph in phrases:
                        if ph in content.lower():
                            matches.append(ph)
                    if matches:
                        print(f"{p}: {matches}")
            except Exception:
                pass
