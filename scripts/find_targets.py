import os

def find_mentions():
    targets = ["139,342", "139342", "446,128", "446128"]
    search_dirs = ["reports", "deliverables", "configs", "colab", "results"]
    for sdir in search_dirs:
        for root, dirs, files in os.walk(sdir):
            for f in files:
                ext = os.path.splitext(f)[1].lower()
                if ext in [".md", ".json", ".csv", ".txt", ".py"]:
                    p = os.path.join(root, f)
                    try:
                        with open(p, "r", encoding="utf-8", errors="ignore") as fp:
                            txt = fp.read()
                            for t in targets:
                                if t in txt:
                                    print(f"Target '{t}' found in {p}")
                    except:
                        pass

if __name__ == "__main__":
    find_mentions()

