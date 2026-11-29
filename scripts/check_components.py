import os

components = [
    "OverviewScreen.jsx",
    "ModelComparisonScreen.jsx",
    "ClassPerformanceScreen.jsx",
    "DatasetScreen.jsx",
    "FigureGalleryScreen.jsx",
    "AuditWarningsScreen.jsx"
]

for c in components:
    p = os.path.join("frontend/src/components", c)
    print(f"\n==========================================")
    print(f"COMPONENT: {c} ({os.path.getsize(p)} bytes)")
    print(f"==========================================")
    with open(p, "r", encoding="utf-8") as f:
        lines = f.readlines()
        for l in lines[:30]:
            print(l, end="")
        print(f"\n... [{len(lines)} total lines]")

