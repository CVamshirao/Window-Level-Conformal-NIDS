import os, glob

# Check the 84 files described in PHASE4_FINAL_SUBMISSION_CONSISTENCY_CHECK.md:
# 00_PREFLIGHT_AND_CONFIG/ (4 files)
# 01_VERIFIED_DATASETS/ (6 files)
# 02_SOURCE_CODE_SNAPSHOT/ (5 files)
# 03_EXECUTED_NOTEBOOKS/ (1 file)
# 04_MODEL_CHECKPOINTS/ (13 files)
# 05_SCORE_MATRICES/ (35 files: 34 parquet + 1 manifest)
# 06_CALIBRATION_OUTPUTS/ (3 files)
# 07_RESULT_FIGURES/ (3 files)
# 08_RESULT_TABLES/ (6 files)
# 09_LOGS_AND_STREAM_OUTPUTS/ (3 files)
# 10_BOOTSTRAP_EVIDENCE/ (3 files)
# 11_CONFIRMATORY_TEST_RESULTS/ (1 file)
# 12_REPRODUCIBILITY_PROVENANCE/ (1 file)
# 13_FINAL_SUBMISSION_PACKAGE/ (1 file)

# Let's search where these files exist in the repo
print('Searching for candidate directories/files in repo...')

subdirs = [
    'deliverables/phase_B/scores',
    'deliverables/phase_B/models',
    'deliverables/phase_B',
    'phase4_confirmatory',
    'configs',
    'reports'
]

for sd in subdirs:
    if os.path.exists(sd):
        print(f'{sd}: {len(os.listdir(sd))} items')
