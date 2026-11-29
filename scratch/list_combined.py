import os

base = "deliverables/phase_2_combined"
for root, dirs, files in os.walk(base):
    for f in files:
        path = os.path.join(root, f)
        print(f"{path} ({os.path.getsize(path):,} bytes)")

