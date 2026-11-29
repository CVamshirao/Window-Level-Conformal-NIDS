import os

output_dir = "extracted_colab_outputs"
for f in sorted(os.listdir(output_dir)):
    fpath = os.path.join(output_dir, f)
    size = os.path.getsize(fpath)
    print(f"\n==========================================")
    print(f"File: {f} ({size:,} bytes)")
    print(f"==========================================")
    with open(fpath, "r", encoding="utf-8", errors="ignore") as fp:
        lines = fp.readlines()
        print("--- FIRST 20 LINES ---")
        for line in lines[:20]:
            print(line, end="")
        if len(lines) > 40:
            print(f"\n--- LAST 20 LINES (out of {len(lines)}) ---")
            for line in lines[-20:]:
                print(line, end="")
        elif len(lines) > 20:
            print("\n--- REMAINING LINES ---")
            for line in lines[20:]:
                print(line, end="")

