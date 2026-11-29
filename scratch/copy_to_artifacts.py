import shutil
import os

art_dir = r'C:\Users\vamshi rao\.gemini\antigravity\brain\062d6559-4d4f-4d4d-aa26-0535fcc25f3d'
art_fig_dir = os.path.join(art_dir, 'figures')
os.makedirs(art_fig_dir, exist_ok=True)

src_fig_dir = 'results/figures/combined/lightgbm_diagnostics'
for f in os.listdir(src_fig_dir):
    src = os.path.join(src_fig_dir, f)
    dst = os.path.join(art_fig_dir, f)
    shutil.copy2(src, dst)
    print(f"Copied {f} to {dst}")

