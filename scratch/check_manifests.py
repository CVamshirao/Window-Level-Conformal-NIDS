import os, glob

def check_manifests():
    for f in glob.glob("**/*manifest*", recursive=True):
        if ".venv" in f: continue
        print(f"Manifest: {f} ({os.path.getsize(f)} B)")

    for f in glob.glob("**/*sha256*", recursive=True):
        if ".venv" in f: continue
        print(f"SHA file: {f} ({os.path.getsize(f)} B)")

if __name__ == "__main__":
    check_manifests()
