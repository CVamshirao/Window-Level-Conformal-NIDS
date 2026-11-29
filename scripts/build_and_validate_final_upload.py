# -*- coding: utf-8 -*-
"""
build_and_validate_final_upload.py
Copies the 8 authoritative submission files to C:\\Users\\vamshi rao\\Downloads\\PHASE4_GLM_R3_FINAL_UPLOAD\\
Builds C:\\Users\\vamshi rao\\Downloads\\PHASE4_GLM_R3_FINAL_UPLOAD.zip
Validates the ZIP and all contents rigorously.
"""

import os
import shutil
import hashlib
import zipfile

def compute_sha256(filepath):
    h = hashlib.sha256()
    with open(filepath, 'rb') as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

dest_folder = r"C:\Users\vamshi rao\Downloads\PHASE4_GLM_R3_FINAL_UPLOAD"
dest_zip = r"C:\Users\vamshi rao\Downloads\PHASE4_GLM_R3_FINAL_UPLOAD.zip"

source_files = {
    'PHASE4_GLM_R3_SUBMISSION.zip': r"C:\Users\vamshi rao\Downloads\PHASE4_GLM_R3_SUBMISSION.zip",
    'PHASE4_SCORE_MATRICES.zip': r"13_FINAL_SUBMISSION_PACKAGE\PHASE4_SCORE_MATRICES.zip",
    'PHASE4_GLM_R3_SUBMISSION_CORRECTED.zip': r"13_FINAL_SUBMISSION_PACKAGE\PHASE4_GLM_R3_SUBMISSION_CORRECTED.zip",
    'PHASE4_FINAL_FOUR_ITEM_RECONCILIATION.md': r"14_FINAL_AUDIT\PHASE4_FINAL_FOUR_ITEM_RECONCILIATION.md",
    'PHASE4_GLM_R3_FINAL_TARGETED_RECONCILIATION.md': r"14_FINAL_AUDIT\PHASE4_GLM_R3_FINAL_TARGETED_RECONCILIATION.md",
    'PHASE4_FINAL_AUDIT_SHA256SUMS.txt': r"14_FINAL_AUDIT\PHASE4_FINAL_AUDIT_SHA256SUMS.txt",
    'PHASE4_FINAL_DOCUMENTATION_SHA256SUMS.txt': r"14_FINAL_AUDIT\PHASE4_FINAL_DOCUMENTATION_SHA256SUMS.txt",
    'PHASE4_PER_CHANNEL_RECALL_AUDIT.csv': r"14_FINAL_AUDIT\PHASE4_PER_CHANNEL_RECALL_AUDIT.csv"
}

expected_archives = {
    'PHASE4_GLM_R3_SUBMISSION.zip': ('7908a715ae0e940c658be0027bc6ed18e23122d87ce9a91fa066dbe95cb6b910', 380386951),
    'PHASE4_SCORE_MATRICES.zip': ('c7f8b5740828cbbb79cc72ab56d36254ec1fec99d099ffc84d777e02d44d39ca', 205372364),
    'PHASE4_GLM_R3_SUBMISSION_CORRECTED.zip': ('4da780385233a0dc493fb89aa6e9bbdedfd7e8166808cbb0fde30aa30dce54e1', 63285)
}

print("=== 1. VERIFYING SOURCE FILES BEFORE COPY ===")
src_hashes = {}
src_sizes = {}
for fname, fpath in source_files.items():
    if not os.path.exists(fpath):
        raise FileNotFoundError(f"Missing required source file: {fpath}")
    sz = os.path.getsize(fpath)
    sha = compute_sha256(fpath)
    src_sizes[fname] = sz
    src_hashes[fname] = sha
    print(f"Source: {fname} | Size: {sz:,} B | SHA: {sha}")
    if fname in expected_archives:
        exp_sha, exp_sz = expected_archives[fname]
        assert sz == exp_sz, f"Size mismatch for {fname}"
        assert sha == exp_sha, f"SHA-256 mismatch for {fname}"

print("\n=== 2. CREATING DESTINATION DIRECTORY AND COPYING FILES ===")
os.makedirs(dest_folder, exist_ok=True)

# Copy files directly into destination directory
for fname, fpath in source_files.items():
    target_path = os.path.join(dest_folder, fname)
    shutil.copy2(fpath, target_path)
    copied_sz = os.path.getsize(target_path)
    copied_sha = compute_sha256(target_path)
    assert copied_sz == src_sizes[fname], f"Copy size mismatch for {fname}"
    assert copied_sha == src_hashes[fname], f"Copy hash mismatch for {fname}"
    print(f"Copied {fname} -> {target_path} (Verified match)")

# Verify no extra files in destination directory
dest_entries = sorted(os.listdir(dest_folder))
print(f"\nFiles in {dest_folder} (Total: {len(dest_entries)}):")
for f in dest_entries:
    print(f"  {f}")
assert len(dest_entries) == 8, f"Expected exactly 8 files, found {len(dest_entries)}"
assert set(dest_entries) == set(source_files.keys()), "File list mismatch in destination directory"

print("\n=== 3. CREATING FINAL ZIP ARCHIVE ===")
if os.path.exists(dest_zip):
    os.remove(dest_zip)

# Using standard zipfile compression
with zipfile.ZipFile(dest_zip, 'w', compression=zipfile.ZIP_DEFLATED) as zf:
    for fname in sorted(source_files.keys()):
        file_to_pack = os.path.join(dest_folder, fname)
        zf.write(file_to_pack, arcname=fname)
        print(f"Packed {fname}")

final_zip_sz = os.path.getsize(dest_zip)
final_zip_sha = compute_sha256(dest_zip)
print(f"\nFinal ZIP created: {dest_zip}")
print(f"Size: {final_zip_sz:,} bytes")
print(f"SHA-256: {final_zip_sha}")

print("\n=== 4. RIGOROUS VALIDATION OF FINAL ZIP ===")
with zipfile.ZipFile(dest_zip, 'r') as zf:
    bad_file = zf.testzip()
    assert bad_file is None, f"ZIP testzip() failed on {bad_file}"
    zip_namelist = zf.namelist()
    print(f"ZIP opened successfully. File count in ZIP: {len(zip_namelist)}")
    assert len(zip_namelist) == 8, f"Expected 8 files in ZIP, found {len(zip_namelist)}"
    assert set(zip_namelist) == set(source_files.keys()), "ZIP namelist does not match expected 8 files"
    
    # Check inner files content without extracting
    for info in zf.infolist():
        content = zf.read(info.filename)
        content_sz = len(content)
        content_sha = hashlib.sha256(content).hexdigest()
        assert content_sz == src_sizes[info.filename], f"Internal size mismatch for {info.filename}"
        assert content_sha == src_hashes[info.filename], f"Internal hash mismatch for {info.filename}"
        print(f"Verified ZIP entry: {info.filename} | Size: {content_sz:,} B | SHA: {content_sha} | MATCH: 100%")

print("\n=== 5. CONFIRMING ORIGINAL SOURCE FILES UNMODIFIED ===")
for fname, fpath in source_files.items():
    sz = os.path.getsize(fpath)
    sha = compute_sha256(fpath)
    assert sz == src_sizes[fname], f"Source file {fname} size changed!"
    assert sha == src_hashes[fname], f"Source file {fname} hash changed!"
    print(f"Pristine check: {fname} unchanged.")

print("\n=== ALL VALIDATIONS PASSED PERFECTLY ===")
