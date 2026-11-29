import os

def read_phase4_conf():
    print("=== PHASE4_CONFIRMATORY ===")
    p = "phase4_confirmatory"
    if os.path.exists(p):
        for root, dirs, files in os.walk(p):
            for f in files:
                fp = os.path.join(root, f)
                print(f"{fp} ({os.path.getsize(fp)} bytes)")

if __name__ == "__main__":
    read_phase4_conf()
