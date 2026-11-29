import os

# Check if test_2018_afternoon exists in data/processed or anywhere locally
for root, dirs, files in os.walk("data"):
    for f in files:
        if "afternoon" in f or "2018" in f or "test" in f:
            print(os.path.join(root, f))

