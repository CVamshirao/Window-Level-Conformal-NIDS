import json

nb_path = 'notebooks/Phase2_Stage3_Primary_Training.ipynb'
with open(nb_path, 'r', encoding='utf-8') as f:
    nb = json.load(f)

new_cell3_source = [
    "# CELL 3: Persistent Storage Mount & Directory Initialization (NO SILENT LOCAL FALLBACK)\n",
    "import os\n",
    "import sys\n",
    "\n",
    "print('=' * 75)\n",
    "print('=== PERSISTENT STORAGE INITIALIZATION AND RECOVERY PROTOCOL ===')\n",
    "print('=' * 75)\n",
    "\n",
    "IS_COLAB = 'google.colab' in sys.modules or os.path.exists('/content')\n",
    "\n",
    "if IS_COLAB:\n",
    "    print('[Storage] Detected Google Colab environment. Mounting Google Drive...')\n",
    "    try:\n",
    "        from google.colab import drive\n",
    "        drive.mount('/content/drive')\n",
    "        STORAGE_ROOT = '/content/drive/MyDrive/Dissertation_Phase2'\n",
    "        os.makedirs(STORAGE_ROOT, exist_ok=True)\n",
    "        print(f'[Storage] SUCCESS: Persistent root mounted at: {STORAGE_ROOT}')\n",
    "    except Exception as e:\n",
    "        raise RuntimeError(\n",
    "            f'FATAL: Google Drive mounting failed in Colab environment ({e}). '\n",
    "            'Silent fallback to ephemeral /content storage is strictly prohibited to prevent artifact loss.'\n",
    "        )\n",
    "else:\n",
    "    STORAGE_ROOT = '.'\n",
    "    print(f'[Storage] Running in local/development environment. Root: {os.path.abspath(STORAGE_ROOT)}')\n",
    "\n",
    "MODELS_DIR = os.path.join(STORAGE_ROOT, 'deliverables/phase_2/models')\n",
    "SCORES_DIR = os.path.join(STORAGE_ROOT, 'deliverables/phase_2/scores')\n",
    "LOGS_DIR = os.path.join(STORAGE_ROOT, 'deliverables/phase_2/logs')\n",
    "MANIFESTS_DIR = os.path.join(STORAGE_ROOT, 'deliverables/phase_2/manifests')\n",
    "DATA_DIR = os.path.join(STORAGE_ROOT, 'data/processed') if IS_COLAB else os.path.abspath('data/processed')\n",
    "\n",
    "for d in [MODELS_DIR, SCORES_DIR, LOGS_DIR, MANIFESTS_DIR, DATA_DIR]:\n",
    "    os.makedirs(d, exist_ok=True)\n",
    "\n",
    "# Recovery & Restart State Check\n",
    "existing_models = [f for f in os.listdir(MODELS_DIR) if f.endswith(('.joblib', '.txt', '.json'))]\n",
    "print(f'[Recovery Check] Existing model checkpoints detected: {len(existing_models)}')\n",
    "if existing_models:\n",
    "    for m in existing_models:\n",
    "        print(f'  - Found checkpoint: {m}')\n",
    "\n",
    "# Dataset Directory & File Verification\n",
    "REQUIRED_DATA_FILES = ['train_primary.parquet', 'train_2018_primary.parquet', 'val.parquet']\n",
    "OPTIONAL_SPLIT_FILES = ['cal.parquet', 'holdout.parquet', 'test.parquet', 'train_a7h.parquet', 'partition_metadata.json']\n",
    "\n",
    "print(f'[Storage] Dataset target directory initialized: {DATA_DIR}')\n",
    "present_files = os.listdir(DATA_DIR) if os.path.exists(DATA_DIR) else []\n",
    "missing_required = [f for f in REQUIRED_DATA_FILES if f not in present_files]\n",
    "missing_optional = [f for f in OPTIONAL_SPLIT_FILES if f not in present_files]\n",
    "\n",
    "if missing_required:\n",
    "    print(f'[Storage Warning] Missing required training dataset files in {DATA_DIR}:')\n",
    "    for mf in missing_required:\n",
    "        print(f'  - MISSING: {mf}')\n",
    "    print('  --> Please upload or synchronize these files into this folder before running Cell 5.')\n",
    "else:\n",
    "    print(f'[Storage] All primary training dataset files are present in {DATA_DIR}!')\n",
    "\n",
    "print('[Storage] Directory hierarchy initialized successfully.')\n"
]

nb['cells'][3]['source'] = new_cell3_source

with open(nb_path, 'w', encoding='utf-8') as f:
    json.dump(nb, f, indent=1)

print('Updated Cell 3 in notebooks/Phase2_Stage3_Primary_Training.ipynb')

