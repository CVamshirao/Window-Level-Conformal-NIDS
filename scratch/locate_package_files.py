import os, glob

def find_files_by_pattern(pattern):
    return glob.glob(pattern, recursive=True)

print("--- 01_VERIFIED_DATASETS ---")
for p in glob.glob("**/*.parquet", recursive=True):
    if not ".venv" in p:
        print("Parquet:", p, os.path.getsize(p))

print("\n--- 02_SOURCE_CODE_SNAPSHOT / phase4_code_snapshot.zip ---")
for p in glob.glob("**/*snapshot*", recursive=True):
    print("Snapshot:", p, os.path.getsize(p))

print("\n--- 03_EXECUTED_NOTEBOOKS ---")
for p in glob.glob("**/*.ipynb", recursive=True):
    if not ".venv" in p:
        print("Notebook:", p, os.path.getsize(p))

print("\n--- 04_MODEL_CHECKPOINTS ---")
for p in glob.glob("deliverables/phase_B/models/**/*", recursive=True):
    if os.path.isfile(p):
        print("Model file:", p, os.path.getsize(p))

print("\n--- 07_RESULT_FIGURES ---")
for p in glob.glob("**/*.png", recursive=True):
    if not any(x in p for x in [".venv", "node_modules", "frontend"]):
        print("Figure:", p, os.path.getsize(p))

print("\n--- 10_BOOTSTRAP_EVIDENCE ---")
for p in glob.glob("**/*.npz", recursive=True):
    if not ".venv" in p:
        print("Bootstrap:", p, os.path.getsize(p))
