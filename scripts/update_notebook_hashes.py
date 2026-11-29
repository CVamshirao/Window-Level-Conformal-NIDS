import json

with open("notebooks/Phase2_Stage3_Primary_Training.ipynb", "r", encoding="utf-8") as f:
    nb = json.load(f)

c5_src = nb["cells"][5]["source"]
new_c5 = []
for l in c5_src:
    if "TRUSTED_SHA256_2018 = " in l:
        new_c5.append('TRUSTED_SHA256_2018 = "c90842eb68429437a60b671a6ba77787ce7437d0caa971c40c56f6f659f90d33"\n')
    elif "[Source Hash 2018] Recorded for formal manifest establishment" in l:
        new_c5.append('    assert sha256_18 == TRUSTED_SHA256_2018, f"FATAL: 2018 training file hash mismatch: {sha256_18} != {TRUSTED_SHA256_2018}"\n')
        new_c5.append(l)
    else:
        new_c5.append(l)

nb["cells"][5]["source"] = new_c5
with open("notebooks/Phase2_Stage3_Primary_Training.ipynb", "w", encoding="utf-8") as f:
    json.dump(nb, f, indent=1)
print("Phase2_Stage3_Primary_Training.ipynb Cell 5 updated!")

