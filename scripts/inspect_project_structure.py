import os
import glob
import json

def inspect():
    print("=== INSPECTING DIRECTORIES ===")
    for p in ["deliverables/phase_2", "deliverables/phase_B", "data/processed", "reports/comprehensive_dissertation_audit"]:
        print(f"\n--- Directory: {p} ---")
        if os.path.exists(p):
            items = os.listdir(p)
            for it in items[:30]:
                full = os.path.join(p, it)
                if os.path.isdir(full):
                    print(f" [DIR]  {it} ({len(os.listdir(full))} items)")
                else:
                    print(f" [FILE] {it} ({os.path.getsize(full):,} bytes)")
            if len(items) > 30:
                print(f" ... and {len(items)-30} more items")
        else:
            print(" DOES NOT EXIST")

if __name__ == "__main__":
    inspect()

