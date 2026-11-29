import os, shutil, zipfile, hashlib

src_dir = "audit_workspace/phase4_final_audit"
dst_dir = "14_FINAL_AUDIT"
os.makedirs(dst_dir, exist_ok=True)

for item in sorted(os.listdir(src_dir)):
    s = os.path.join(src_dir, item)
    d = os.path.join(dst_dir, item)
    if os.path.isfile(s):
        shutil.copy2(s, d)

print(f"Copied all files from {src_dir} to {dst_dir}: {len(os.listdir(dst_dir))} files.")

# Now repackage
corrected_zip_path = "13_FINAL_SUBMISSION_PACKAGE/PHASE4_GLM_R3_SUBMISSION_CORRECTED.zip"
def sha256_file(filepath):
    h = hashlib.sha256()
    with open(filepath, 'rb') as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

files_in_zip = []
with zipfile.ZipFile(corrected_zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
    for fname in sorted(os.listdir(dst_dir)):
        fpath = os.path.join(dst_dir, fname)
        if os.path.isfile(fpath):
            arcname = os.path.join("14_FINAL_AUDIT", fname)
            zipf.write(fpath, arcname=arcname)
            files_in_zip.append(arcname)

size = os.path.getsize(corrected_zip_path)
sha = sha256_file(corrected_zip_path)
print(f"Final Synchronized PHASE4_GLM_R3_SUBMISSION_CORRECTED.zip:")
print(f"  Files: {len(files_in_zip)}")
print(f"  Size: {size:,} bytes")
print(f"  SHA-256: {sha}")
