import os

for root, dirs, files in os.walk('deliverables/phase_2'):
    for f in files:
        p = os.path.join(root, f)
        print(p, os.path.getsize(p))

