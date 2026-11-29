import zipfile, io
import numpy as np

zip_path = "C:/Users/vamshi rao/Downloads/PHASE4_GLM_R3_SUBMISSION.zip"

with zipfile.ZipFile(zip_path, 'r') as zf:
    for name in zf.namelist():
        if name.startswith("10_BOOTSTRAP_EVIDENCE") and name.endswith(".npz"):
            data = zf.read(name)
            npz = np.load(io.BytesIO(data))
            print(f"=== {name} ===")
            print("Files in npz:", npz.files)
            for k in npz.files:
                arr = npz[k]
                print(f"  {k}: shape={arr.shape}, dtype={arr.dtype}, min={arr.min()}, max={arr.max()}, mean={arr.mean()}")
