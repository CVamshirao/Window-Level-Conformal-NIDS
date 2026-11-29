import os

files_to_read = [
    "deliverables/phase_2/PHASE_2_FINAL_M2_CONFIGURATION.md",
    "deliverables/phase_2/PHASE_2_M1_M2_EXACT_IMPLEMENTATION_SPEC.md",
    "deliverables/phase_2/PHASE_2_FINAL_RANK_AND_BUDGET_CORRECTION.md",
    "deliverables/phase_2/PHASE_2_GOVERNING_METHODOLOGY_COMPLIANCE.md"
]

for fp in files_to_read:
    if os.path.exists(fp):
        print(f"\n==========================================")
        print(f"FILE: {fp} ({os.path.getsize(fp):,} bytes)")
        print(f"==========================================")
        with open(fp, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()
            for l in lines[:60]:
                print(l, end="")
            if len(lines) > 60:
                print(f"\n... [Truncated: {len(lines)-60} more lines]")

