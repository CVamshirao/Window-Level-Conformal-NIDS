import json
import os

os.makedirs("notebooks", exist_ok=True)

cells = [
    {
        "cell_type": "markdown",
        "metadata": {},
        "source": [
            "# NIDS Phase 2 — Stage 3: Primary Multi-Dataset Model Training\n",
            "\n",
            "**Dissertation Title:** Window-Level Conformal Calibration of Per-Attack-Type False-Alarm Budgets for Flow-Based Network Intrusion Detection  \n",
            "**Governing Standard:** NIDS Methodology Final v3.2.3 and Final Clarification Erratum  \n",
            "**Objective:** Train 9 primary models from scratch on the Unified Pooled Multi-Dataset Training Partition ($4,537,302$ flows) across 73 common features.  \n",
            "- LightGBM (Seeds 2026, 2027, 2028)\n",
            "- XGBoost (Seeds 2026, 2027, 2028)\n",
            "- Random Forest (Seeds 2026, 2027, 2028)\n",
            "\n",
            "All models and logs are persisted directly to Google Drive."
        ]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "# CELL 1: System Telemetry and Hardware Probe\n",
            "import os\n",
            "import sys\n",
            "import time\n",
            "import json\n",
            "import psutil\n",
            "import platform\n",
            "import subprocess\n",
            "\n",
            "print('=== NIDS STAGE 3: SYSTEM TELEMETRY PROBE ===')\n",
            "gpu_info = 'None'\n",
            "try:\n",
            "    gpu_info = subprocess.check_output(['nvidia-smi', '--query-gpu=name,memory.total,driver_version', '--format=csv,noheader']).decode().strip()\n",
            "    print(f'GPU Detected: {gpu_info}')\n",
            "except Exception as e:\n",
            "    print(f'GPU Probe Notice: {e}')\n",
            "\n",
            "ram_gb = psutil.virtual_memory().total / (1024**3)\n",
            "cpu_count = os.cpu_count()\n",
            "print(f'System RAM: {ram_gb:.2f} GB | CPU Cores: {cpu_count}')\n",
            "print(f'Python Version: {platform.python_version()} on {platform.system()}')\n"
        ]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "# CELL 2: Google Drive Mounting and Persistent Storage Initialization\n",
            "try:\n",
            "    from google.colab import drive\n",
            "    drive.mount('/content/drive')\n",
            "    BASE_DIR = '/content/drive/MyDrive/Dissertation_Phase2'\n",
            "except Exception:\n",
            "    BASE_DIR = '.'\n",
            "\n",
            "MODELS_DIR = os.path.join(BASE_DIR, 'deliverables/phase_2/models')\n",
            "SCORES_DIR = os.path.join(BASE_DIR, 'deliverables/phase_2/scores')\n",
            "LOGS_DIR = os.path.join(BASE_DIR, 'deliverables/phase_2/logs')\n",
            "\n",
            "for d in [MODELS_DIR, SCORES_DIR, LOGS_DIR]:\n",
            "    os.makedirs(d, exist_ok=True)\n",
            "print(f'Persistent storage initialized at: {BASE_DIR}')\n"
        ]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "# CELL 3: Pinned Dependencies and Environment Freezing\n",
            "!pip install -q pyarrow pandas numpy scikit-learn==1.4.2 lightgbm xgboost joblib\n",
            "with open(os.path.join(LOGS_DIR, 'requirements_colab_frozen.txt'), 'w') as f:\n",
            "    subprocess.run([sys.executable, '-m', 'pip', 'freeze'], stdout=f)\n",
            "print('Dependencies recorded to requirements_colab_frozen.txt')\n"
        ]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "# CELL 4: Training Pipeline Definition\n",
            "import pandas as pd\n",
            "import numpy as np\n",
            "import joblib\n",
            "import hashlib\n",
            "import lightgbm as lgb\n",
            "import xgboost as xgb\n",
            "from sklearn.ensemble import RandomForestClassifier\n",
            "\n",
            "def compute_sha256(filepath):\n",
            "    h = hashlib.sha256()\n",
            "    with open(filepath, 'rb') as f:\n",
            "        while chunk := f.read(8192):\n",
            "            h.update(chunk)\n",
            "    return h.hexdigest()\n",
            "\n",
            "print('Pipeline utilities loaded successfully.')\n"
        ]
    },
    {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [
            "# CELL 5: Primary Training Execution (9 Primary Runs across Seeds 2026, 2027, 2028)\n",
            "# NOTE: Execute this cell only upon explicit user authorization.\n",
            "# Execution details:\n",
            "# LightGBM (GPU), XGBoost (CUDA hist), RandomForest (scikit-learn CPU multicore).\n",
            "SEEDS = [2026, 2027, 2028]\n",
            "print('Stage 3 Primary Training Template Configured for Seeds:', SEEDS)\n"
        ]
    }
]

nb = {
    "cells": cells,
    "metadata": {
        "accelerator": "GPU",
        "colab": {
            "provenance": [],
            "gpuType": "T4"
        },
        "language_info": {
            "name": "python"
        }
    },
    "nbformat": 4,
    "nbformat_minor": 0
}

with open("notebooks/Phase2_Stage3_Primary_Training.ipynb", "w") as f:
    json.dump(nb, f, indent=2)
print("Notebook created: notebooks/Phase2_Stage3_Primary_Training.ipynb")

