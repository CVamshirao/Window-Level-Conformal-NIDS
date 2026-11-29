import os
import json

manifest_dir = "deliverables/phase_2/manifests"
for f in sorted(os.listdir(manifest_dir)):
    fpath = os.path.join(manifest_dir, f)
    print(f"\n==========================================")
    print(f"File: {f} ({os.path.getsize(fpath)} bytes)")
    print(f"==========================================")
    with open(fpath, "r", encoding="utf-8") as fp:
        lines = fp.readlines()
        for line in lines[:40]:
            print(line, end="")
        if len(lines) > 40:
            print(f"\n... [{len(lines)-40} more lines]")

