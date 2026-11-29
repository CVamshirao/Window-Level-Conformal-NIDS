# -*- coding: utf-8 -*-
"""
rebuild_and_validate_final_upload_package.py
Updates C:\\Users\\vamshi rao\\Downloads\\PHASE4_GLM_R3_FINAL_UPLOAD\\ with all updated files.
Rebuilds C:\\Users\\vamshi rao\\Downloads\\PHASE4_GLM_R3_FINAL_UPLOAD.zip containing all 8 files.
Validates the ZIP and all internal files rigorously.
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
}

print("=== 1. VERIFYING SOURCE FILES BEFORE COPY ===")
src_sizes = {}
src_hashes = {}
for fname, fpath in source_files.items():
    assert os.path.exists(fpath), f"Missing file: {fpath}"
    sz = os.path.getsize(fpath)
    sha = compute_sha256(fpath)
    src_sizes[fname] = sz
    src_hashes[fname] = sha
    print(f"{fname:<45} | Size: {sz:>11,} B | SHA: {sha}")
    if fname in expected_archives:
        exp_sha, exp_sz = expected_archives[fname]
        assert sz == exp_sz, f"Size mismatch for {fname}"
        assert sha == exp_sha, f"SHA mismatch for {fname}"

print("\n=== 2. COPYING FILES TO DESTINATION FOLDER ===")
os.makedirs(dest_folder, exist_ok=True)
for fname, fpath in source_files.items():
    target = os.path.join(dest_folder, fname)
    shutil.copy2(fpath, target)
    assert os.path.getsize(target) == src_sizes[fname]
    assert compute_sha256(target) == src_hashes[fname]
    print(f"Copied & verified: {fname}")

dest_entries = sorted(os.listdir(dest_folder))
assert len(dest_entries) == 8, f"Expected 8 files in {dest_folder}, got {len(dest_entries)}"

print("\n=== 3. REBUILDING FINAL UPLOAD ZIP ===")
if os.path.exists(dest_zip):
    os.remove(dest_zip)

with zipfile.ZipFile(dest_zip, 'w', compression=zipfile.ZIP_DEFLATED) as zf:
    for fname in sorted(source_files.keys()):
        file_to_pack = os.path.join(dest_folder, fname)
        zf.write(file_to_pack, arcname=fname)
        print(f"Packed into final ZIP: {fname}")

final_zip_sz = os.path.getsize(dest_zip)
final_zip_sha = compute_sha256(dest_zip)
print(f"\nFINAL UPLOAD ZIP: {dest_zip}")
print(f"Size: {final_zip_sz:,} bytes | SHA-256: {final_zip_sha}")

print("\n=== 4. RIGOROUS VALIDATION OF FINAL ZIP ===")
with zipfile.ZipFile(dest_zip, 'r') as zf:
    bad = zf.testzip()
    assert bad is None, f"Corrupted file in ZIP: {bad}"
    namelist = zf.namelist()
    assert len(namelist) == 8, f"Expected 8 files, found {len(namelist)}"
    for info in zf.infolist():
        content = zf.read(info.filename)
        assert len(content) == src_sizes[info.filename]
        assert hashlib.sha256(content).hexdigest() == src_hashes[info.filename]
        print(f"Verified ZIP entry 100%: {info.filename}")

print("\n=== 5. CONFIRMING ORIGINAL SOURCE ARCHIVES UNTOUCHED ===")
assert os.path.getsize(source_files['PHASE4_GLM_R3_SUBMISSION.zip']) == 380386951
assert compute_sha256(source_files['PHASE4_GLM_R3_SUBMISSION.zip']) == '7908a715ae0e940c658be0027bc6ed18e23122d87ce9a91fa066dbe95cb6b910'
assert os.path.getsize(source_files['PHASE4_SCORE_MATRICES.zip']) == 205372364
assert compute_sha256(source_files['PHASE4_SCORE_MATRICES.zip']) == 'c7f8b5740828cbbb79cc72ab56d36254ec1fec99d099ffc84d777e02d44d39ca'
print("Historical original archive and score matrices archive verified 100% UNTOUCHED.")

print("\n=== ALL REBUILD & VALIDATION CHECKS PASSED ===")
