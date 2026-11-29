import zipfile

zip_path = "C:/Users/vamshi rao/Downloads/PHASE4_GLM_R3_SUBMISSION.zip"

with zipfile.ZipFile(zip_path, 'r') as zf:
    print("=== table3_calibration_thresholds.csv ===")
    print(zf.read("08_RESULT_TABLES/table3_calibration_thresholds.csv").decode('utf-8'))
    
    print("\n=== model_training_manifest.json ===")
    print(zf.read("04_MODEL_CHECKPOINTS/model_training_manifest.json").decode('utf-8'))

    print("\n=== table1_model_training_manifest.csv ===")
    print(zf.read("08_RESULT_TABLES/table1_model_training_manifest.csv").decode('utf-8'))
