import os, zipfile, hashlib

AUDIT_DIR = "14_FINAL_AUDIT"
SUBMISSION_DIR = "13_FINAL_SUBMISSION_PACKAGE"
corrected_zip_path = os.path.join(SUBMISSION_DIR, "PHASE4_GLM_R3_SUBMISSION_CORRECTED.zip")

def sha256_file(filepath):
    h = hashlib.sha256()
    with open(filepath, 'rb') as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

files_in_zip = []
with zipfile.ZipFile(corrected_zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
    for fname in sorted(os.listdir(AUDIT_DIR)):
        fpath = os.path.join(AUDIT_DIR, fname)
        if os.path.isfile(fpath):
            arcname = os.path.join("14_FINAL_AUDIT", fname)
            zipf.write(fpath, arcname=arcname)
            files_in_zip.append(arcname)

size = os.path.getsize(corrected_zip_path)
sha = sha256_file(corrected_zip_path)
print(f"Final PHASE4_GLM_R3_SUBMISSION_CORRECTED.zip:")
print(f"  Files: {len(files_in_zip)}")
print(f"  Size: {size:,} bytes")
print(f"  SHA-256: {sha}")
