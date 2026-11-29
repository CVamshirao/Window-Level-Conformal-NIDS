# Let's check 183483 - 175274 = 8209
# Could it be 8209 = GoldenEye (5211) + Slowloris (2976) = 8187 + 22 ?
# Or could it be Hulk (8389) - something?
# What if someone computed 183,483 - (something)?
# Or what was computed in earlier scripts?

# Let's check all scripts for 175274 or 175,274
import os
import re

for root, dirs, files in os.walk("."):
    if ".venv" in root or ".git" in root:
        continue
    for f in files:
        if f.endswith((".py", ".json", ".md")):
            p = os.path.join(root, f)
            try:
                txt = open(p, encoding="utf-8", errors="ignore").read()
                if "175274" in txt or "175,274" in txt:
                    print(f"Found in {p}")
            except Exception:
                pass

