import zipfile

zip_path = "C:/Users/vamshi rao/Downloads/PHASE4_GLM_R3_SUBMISSION.zip"
with zipfile.ZipFile(zip_path, 'r') as zf:
    zf.extract("07_RESULT_FIGURES/fig3_per_channel_recall_comparison.png", "scratch/")
    zf.extract("07_RESULT_FIGURES/fig1_calibration_thresholds.png", "scratch/")
    zf.extract("07_RESULT_FIGURES/fig2_bootstrap_distributions_t1.png", "scratch/")
print("Extracted figures to scratch/")
