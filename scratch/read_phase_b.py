import os

def read_phase_b():
    print("=== DELIVERABLES/PHASE_B ===")
    p = "deliverables/phase_B"
    if os.path.exists(p):
        for root, dirs, files in os.walk(p):
            for f in files:
                fp = os.path.join(root, f)
                print(f"{fp} ({os.path.getsize(fp)} bytes)")

if __name__ == "__main__":
    read_phase_b()
