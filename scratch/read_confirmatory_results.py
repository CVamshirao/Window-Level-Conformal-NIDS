import zipfile, json

zip_path = "C:/Users/vamshi rao/Downloads/PHASE4_GLM_R3_SUBMISSION.zip"

with zipfile.ZipFile(zip_path, 'r') as zf:
    print("=== confirmatory_hypothesis_results.json ===")
    print(zf.read("11_CONFIRMATORY_TEST_RESULTS/confirmatory_hypothesis_results.json").decode('utf-8'))

    print("\n=== All files in 08_RESULT_TABLES ===")
    for name in zf.namelist():
        if name.startswith("08_RESULT_TABLES"):
            print(name)
            if name.endswith(".csv"):
                print("--- Content of", name, "---")
                print(zf.read(name).decode('utf-8'))

    print("\n=== Checking 07_RESULT_FIGURES ===")
    for name in zf.namelist():
        if name.startswith("07_RESULT_FIGURES"):
            print(name, zf.getinfo(name).file_size)
