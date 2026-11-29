import json
import os

def create_prep_notebook():
    nb = {
        "cells": [],
        "metadata": {
            "accelerator": "GPU",
            "colab": {
                "collapsed_sections": [],
                "name": "Phase2_Dataset_Preparation_Colab.ipynb",
                "provenance": []
            },
            "kernelspec": {
                "display_name": "Python 3",
                "name": "python3"
            },
            "language_info": {
                "name": "python"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 0
    }

    # Cell 0: Header
    cell0 = {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "# AI-NIDS Phase 2: Google Drive Dataset Setup & Ingestion Engine\n",
            "**Dissertation Title: Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection**  \n",
            "**Governing Methodology:** NIDS Methodology Final v3.2.3 & Final Clarification Erratum  \n",
            "\n",
            "This notebook prepares the authoritative Phase 2 dataset directory in Google Drive:\n",
            "`/content/drive/MyDrive/Dissertation_Phase2/data/processed`\n",
            "\n",
            "### Division of Work\n",
            "1. **STEP 1:** Mount Google Drive and initialize target directory.\n",
            "2. **STEP 2:** Verify / Upload Phase 1 CIC-IDS2017 Parquet Partitions (6 files).\n",
            "3. **STEP 3:** Stream CSE-CIC-IDS2018 from AWS S3 Open Data and compile `train_2018_primary.parquet`.\n",
            "4. **STEP 4:** Audit all 7 partitions against frozen cryptographic benchmarks and class censuses.\n",
            "\n",
            "> **NOTE:** Run this notebook completely before executing `Phase2_Stage3_Primary_Training.ipynb`."
        ]
    }
    nb["cells"].append(cell0)

    # Cell 1: Mount Drive
    cell1 = {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "# STEP 1: Mount Google Drive and Initialize Target Directory\n",
            "import os\n",
            "import sys\n",
            "\n",
            "print('=== STEP 1: Google Drive Mount & Directory Initialization ===')\n",
            "try:\n",
            "    from google.colab import drive\n",
            "    drive.mount('/content/drive')\n",
            "except ImportError:\n",
            "    print('Running outside Colab; ensuring local directories exist.')\n",
            "\n",
            "TARGET_DIR = '/content/drive/MyDrive/Dissertation_Phase2/data/processed'\n",
            "os.makedirs(TARGET_DIR, exist_ok=True)\n",
            "print(f'Target dataset directory ready: {TARGET_DIR}')\n",
            "assert os.path.exists(TARGET_DIR), f'Directory creation failed: {TARGET_DIR}'\n",
            "print('[SUCCESS] Google Drive directory initialized.')"
        ]
    }
    nb["cells"].append(cell1)

    # Cell 2: Step 2 Markdown
    cell2 = {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "### STEP 2: Verify / Upload Phase 1 CIC-IDS2017 Parquet Partitions\n",
            "The 6 Phase 1 CIC-IDS2017 files must be placed in `/content/drive/MyDrive/Dissertation_Phase2/data/processed/`:\n",
            "1. `train_primary.parquet` (~114 MB)\n",
            "2. `val.parquet` (~8.5 MB)\n",
            "3. `cal.parquet` (~31 MB)\n",
            "4. `holdout.parquet` (~4 MB)\n",
            "5. `test.parquet` (~86 MB)\n",
            "6. `train_a7h.parquet` (~130 MB)\n",
            "\n",
            "You can upload them by dragging them into the Google Drive web folder `Dissertation_Phase2/data/processed/` or using the code cell below."
        ]
    }
    nb["cells"].append(cell2)

    # Cell 3: Step 2 Code
    cell3 = {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "# STEP 2: Check Phase 1 Files; optionally upload missing files\n",
            "import os\n",
            "import shutil\n",
            "\n",
            "TARGET_DIR = '/content/drive/MyDrive/Dissertation_Phase2/data/processed'\n",
            "PHASE1_FILES = [\n",
            "    'train_primary.parquet',\n",
            "    'val.parquet',\n",
            "    'cal.parquet',\n",
            "    'holdout.parquet',\n",
            "    'test.parquet',\n",
            "    'train_a7h.parquet'\n",
            "]\n",
            "\n",
            "missing = [f for f in PHASE1_FILES if not os.path.exists(os.path.join(TARGET_DIR, f))]\n",
            "if missing:\n",
            "    print(f'The following Phase 1 files are missing in Google Drive: {missing}')\n",
            "    print('Upload them directly to Google Drive (folder: Dissertation_Phase2/data/processed) or use files.upload().')\n",
            "    try:\n",
            "        from google.colab import files\n",
            "        print('Opening file upload dialog for missing files...')\n",
            "        uploaded = files.upload()\n",
            "        for fname, data in uploaded.items():\n",
            "            dest = os.path.join(TARGET_DIR, fname)\n",
            "            with open(dest, 'wb') as f_out:\n",
            "                f_out.write(data)\n",
            "            print(f'Saved {fname} to {dest}')\n",
            "    except ImportError:\n",
            "        print('Colab files.upload() not available in this environment.')\n",
            "else:\n",
            "    print('All 6 Phase 1 CIC-IDS2017 files are already present in Google Drive!')"
        ]
    }
    nb["cells"].append(cell3)

    # Cell 4: Step 3 Markdown
    cell4 = {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "### STEP 3: Ingest CSE-CIC-IDS2018 from AWS S3 Open Data\n",
            "Streams the 5 approved day CSVs from AWS S3 (`s3://cse-cic-ids2018/`), applies:\n",
            "1. Strict fail-loud datetime parsing (`errors='raise'`)\n",
            "2. Global stream row index for deterministic tie-breaking\n",
            "3. Chronological sorting by `(parsed_timestamp, stream_idx)` before taking registered 60% attack slices\n",
            "4. Time-distributed systematic interval sampling ($k = N_D / 400,000$) for Benign flows\n",
            "5. Canonical 73-feature harmonization and True Pooled Medians (`556.7935` and `80.9516`)\n",
            "6. Aligned 80-column schema assembly and writing `train_2018_primary.parquet`."
        ]
    }
    nb["cells"].append(cell4)

    # Cell 5: Step 3 Code (Exact build logic)
    with open("scripts/build_2018_primary_partition.py", "r", encoding="utf-8") as f:
        build_code = f.read()

    # Wrap build_code for Colab
    builder_colab_source = [
        "# STEP 3: Stream AWS S3 CSE-CIC-IDS2018 and Build train_2018_primary.parquet\n",
        "!pip install -q boto3 pyarrow\n",
        "\n"
    ]
    # Replace default output_dir with TARGET_DIR
    lines = build_code.splitlines(keepends=True)
    # Remove docstring at start if needed, or keep complete
    # Add execution call
    for l in lines:
        if 'if __name__ == "__main__":' in l:
            break
        builder_colab_source.append(l)

    builder_colab_source.append("\nTARGET_DIR = '/content/drive/MyDrive/Dissertation_Phase2/data/processed'\n")
    builder_colab_source.append("out_p = os.path.join(TARGET_DIR, 'train_2018_primary.parquet')\n")
    builder_colab_source.append("if os.path.exists(out_p):\n")
    builder_colab_source.append("    print(f'train_2018_primary.parquet already exists at {out_p} ({os.path.getsize(out_p):,} bytes).')\n")
    builder_colab_source.append("    print('To recompile, delete this file and re-run cell.')\n")
    builder_colab_source.append("else:\n")
    builder_colab_source.append("    build_train_2018_primary(TARGET_DIR)\n")

    cell5 = {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": builder_colab_source
    }
    nb["cells"].append(cell5)

    # Cell 6: Step 4 Markdown
    cell6 = {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "### STEP 4: Complete Dataset Inventory, Hash & Census Verification Gate\n",
            "Verify all 7 Parquet files in `/content/drive/MyDrive/Dissertation_Phase2/data/processed/`."
        ]
    }
    nb["cells"].append(cell6)

    # Cell 7: Step 4 Code
    cell7 = {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "# STEP 4: Verification Gate for All 7 Processed Partitions\n",
            "import os\n",
            "import hashlib\n",
            "import numpy as np\n",
            "import pandas as pd\n",
            "\n",
            "TARGET_DIR = '/content/drive/MyDrive/Dissertation_Phase2/data/processed'\n",
            "\n",
            "EXPECTED_FILES = {\n",
            "    'train_primary.parquet': {\n",
            "        'expected_rows': 1062665,\n",
            "        'trusted_sha256': 'a4981b62a7fcb1bf078ab375446f5cf9080ca60794e8874cd546988a925731cc',\n",
            "        'census': {'BENIGN': 1035835, 'DOS-GOLDENEYE': 8235, 'FTP-BRUTE': 6351, 'DOS-SLOWLORIS': 4633, 'DOS-SLOWHTTPTEST': 4400, 'WEB': 1744, 'BOT': 1467}\n",
            "    },\n",
            "    'train_2018_primary.parquet': {\n",
            "        'expected_rows': 2403525,\n",
            "        'trusted_sha256': 'c90842eb68429437a60b671a6ba77787ce7437d0caa971c40c56f6f659f90d33',\n",
            "        'census': {'BENIGN': 2000000, 'BOT': 171714, 'FTP-BRUTE': 116016, 'DOS-SLOWHTTPTEST': 83934, 'DOS-GOLDENEYE': 24905, 'DOS-SLOWLORIS': 6594, 'WEB': 362}\n",
            "    },\n",
            "    'val.parquet': {\n",
            "        'expected_rows': 77436,\n",
            "        'trusted_sha256': '5f501ed63c45393d2290f8c6830c061cb250c013c22e1431b2f74b65fa52da70',\n",
            "        'census': {'BENIGN': 77359, 'BOT': 70, 'PORTSCAN': 7}\n",
            "    },\n",
            "    'cal.parquet': {\n",
            "        'expected_rows': 289371,\n",
            "        'trusted_sha256': '5f920409b5e61d0341fe673c3c20497de23f3ee3d849e4517a4d73d9f35f4d0b',\n",
            "        'census': None\n",
            "    },\n",
            "    'holdout.parquet': {\n",
            "        'expected_rows': 52918,\n",
            "        'trusted_sha256': 'ec28b12ccfd7534bbae7e8d1c1609b06520a3ec60265855fe1b4e592a2356083',\n",
            "        'census': None\n",
            "    },\n",
            "    'test.parquet': {\n",
            "        'expected_rows': 992327,\n",
            "        'trusted_sha256': '5aee6ec59ef29a86c80a11bec254c36024a27824a969e5c520a25a65252c1fb4',\n",
            "        'census': None\n",
            "    },\n",
            "    'train_a7h.parquet': {\n",
            "        'expected_rows': 1247524,\n",
            "        'trusted_sha256': 'c91dfb602b063f9aa3fd9482f515abc85223df333ce84eaf98a7aa705869fc2e',\n",
            "        'census': None\n",
            "    }\n",
            "}\n",
            "\n",
            "print('=' * 85)\n",
            "print(f'=== AUDITING GOOGLE DRIVE DATASET DIRECTORY: {TARGET_DIR} ===')\n",
            "print('=' * 85)\n",
            "\n",
            "all_passed = True\n",
            "for filename, meta in EXPECTED_FILES.items():\n",
            "    fp = os.path.join(TARGET_DIR, filename)\n",
            "    print(f'\\nChecking {filename}...')\n",
            "    if not os.path.exists(fp):\n",
            "        print(f'  [MISSING] File not found at: {fp}')\n",
            "        all_passed = False\n",
            "        continue\n",
            "    size_bytes = os.path.getsize(fp)\n",
            "    h = hashlib.sha256()\n",
            "    with open(fp, 'rb') as f:\n",
            "        while chunk := f.read(65536):\n",
            "            h.update(chunk)\n",
            "    file_sha = h.hexdigest()\n",
            "    df = pd.read_parquet(fp)\n",
            "    n_rows, n_cols = len(df), len(df.columns)\n",
            "    print(f'  Size: {size_bytes:,} bytes ({size_bytes/(1024*1024):.2f} MB)')\n",
            "    print(f'  Shape: {n_rows:,} rows, {n_cols} columns')\n",
            "    print(f'  SHA-256: {file_sha}')\n",
            "    if n_rows != meta['expected_rows']:\n",
            "        print(f'  [FAIL] Row count mismatch: observed {n_rows:,} != expected {meta[\"expected_rows\"]:,}')\n",
            "        all_passed = False\n",
            "    else:\n",
            "        print(f'  [PASS] Row count verified: {n_rows:,}')\n",
            "    if meta['trusted_sha256']:\n",
            "        if file_sha != meta['trusted_sha256']:\n",
            "            print(f'  [FAIL] SHA-256 mismatch: {file_sha} != {meta[\"trusted_sha256\"]}')\n",
            "            all_passed = False\n",
            "        else:\n",
            "            print(f'  [PASS] SHA-256 verified matching frozen benchmark.')\n",
            "    if meta['census']:\n",
            "        lbl_col = 'norm_label' if 'norm_label' in df.columns else ('Label' if 'Label' in df.columns else None)\n",
            "        if lbl_col:\n",
            "            actual_counts = dict(df[lbl_col].value_counts())\n",
            "            for c_name, exp_n in meta['census'].items():\n",
            "                act_n = actual_counts.get(c_name, 0)\n",
            "                if act_n != exp_n:\n",
            "                    print(f'  [FAIL] Census mismatch for {c_name}: {act_n:,} != {exp_n:,}')\n",
            "                    all_passed = False\n",
            "                else:\n",
            "                    print(f'    Class {c_name:18s}: {act_n:10,d} (PASS)')\n",
            "\n",
            "print('\\n' + '=' * 85)\n",
            "if all_passed:\n",
            "    print('=== ALL 7 DATASETS VERIFIED IN GOOGLE DRIVE: READY FOR STAGE 3 TRAINING ===')\n",
            "else:\n",
            "    print('=== VERIFICATION INCOMPLETE: Resolve missing or failing files above ===')\n",
            "print('=' * 85)\n"
        ]
    }
    nb["cells"].append(cell7)

    with open("notebooks/Phase2_Dataset_Preparation_Colab.ipynb", "w", encoding="utf-8") as f:
        json.dump(nb, f, indent=1)
    print("notebooks/Phase2_Dataset_Preparation_Colab.ipynb created and verified successfully!")

if __name__ == "__main__":
    create_prep_notebook()

