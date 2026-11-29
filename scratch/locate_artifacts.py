import os
import glob
import json

def scan():
    print("=== SEARCHING FOR KEY FILES ===")
    patterns = [
        "*calibration_thresholds*",
        "*model_training_manifest*",
        "*.ipynb",
        "*score_matri*",
        "*score*",
        "*freeze*",
        "*methodology*",
        "*errata*",
        "*erratum*",
        "*.zip"
    ]
    
    found = {}
    for root, dirs, files in os.walk("."):
        if any(skip in root for skip in [".venv", ".git", ".pytest_cache", ".vscode"]):
            continue
        for f in files:
            fl = f.lower()
            for p in patterns:
                p_clean = p.replace("*", "").lower()
                if p_clean in fl:
                    if p not in found:
                        found[p] = []
                    found[p].append(os.path.join(root, f))
    
    for p, paths in found.items():
        print(f"\n--- Pattern: {p} ({len(paths)} matches) ---")
        for path in sorted(paths)[:15]:
            sz = os.path.getsize(path)
            print(f"  {path} ({sz} bytes)")
        if len(paths) > 15:
            print(f"  ... and {len(paths) - 15} more")

if __name__ == "__main__":
    scan()
