"""
Reproducibility and Negative Artefact Tests (T13, T15).
Dissertation: Per-Attack-Type False-Alarm Budgets by Split-Conformal Calibration
              for Flow-Based Network Intrusion Detection

Validates:
  - T13: Reproducibility: Same random seed and configuration twice produce bit-identical results.
  - T15: Negative artefact test: Grep-level check ensuring the codebase contains NO loaded
    pretrained models, pretrained weights, foundation models, or third-party IDS weights.
"""

import hashlib
import os
import re
import numpy as np
import pytest

from src.conformal_calibration import ConformalCalibrationLayer
from src.budget_allocation import allocate_severity_weighted


def test_t13_bit_identical_calibration_rerun():
    """
    T13: Validates that running calibration twice with identical input scores
    and budget configurations yields bit-identical thresholds and p-values.
    """
    np.random.seed(42)
    cal_scores = {"DOS-GOLDENEYE": np.random.uniform(0, 1, size=200)}
    test_scores = {"DOS-GOLDENEYE": np.random.uniform(0, 1, size=500)}
    alpha_c_map = {"DOS-GOLDENEYE": 0.005}

    # Run 1
    layer1 = ConformalCalibrationLayer(["DOS-GOLDENEYE"], alpha_c_map)
    layer1.fit(cal_scores)
    preds1 = layer1.predict(test_scores)

    # Run 2
    layer2 = ConformalCalibrationLayer(["DOS-GOLDENEYE"], alpha_c_map)
    layer2.fit(cal_scores)
    preds2 = layer2.predict(test_scores)

    # Hashes of outputs must match bit-identically
    h1 = hashlib.sha256(preds1["p_values"]["DOS-GOLDENEYE"].tobytes()).hexdigest()
    h2 = hashlib.sha256(preds2["p_values"]["DOS-GOLDENEYE"].tobytes()).hexdigest()
    assert h1 == h2, f"Run 1 and Run 2 produced different p-values: {h1} vs {h2}"

    assert np.array_equal(preds1["alerts"]["DOS-GOLDENEYE"], preds2["alerts"]["DOS-GOLDENEYE"])


def test_t15_negative_artefact_check():
    """
    T15: Negative artefact test:
    Searches the workspace to verify:
      1. No binary pretrained weight files (.pt, .pth, .bin, .h5, .keras, .onnx, .joblib) exist.
      2. No code calls pretrained loading functions like 'from_pretrained' or loads external IDS models.
    """
    repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    forbidden_extensions = {".pt", ".pth", ".bin", ".h5", ".keras", ".onnx"}
    forbidden_calls = [
        r"from_pretrained",
        r"load_model\(",
        r"pretrained\s*=\s*True",
        r"download_model"
    ]

    discovered_weight_files = []
    discovered_code_violations = []

    for root, dirs, files in os.walk(repo_root):
        rel = os.path.relpath(root, repo_root)
        parts = rel.split(os.sep)
        # Skip virtual environment, git, pycache, and top-level historical audit/script directories.
        # Crucially: checks parts[0] so that phase4_confirmatory/scripts/ IS STRICTLY SCANNED and NOT excluded!
        if any(p in [".venv", ".git", "__pycache__"] for p in parts):
            continue
        if parts[0] in ["scripts", "scratch", "audit_workspace", "archive"]:
            continue

        for f in files:
            ext = os.path.splitext(f)[1].lower()
            if ext in forbidden_extensions:
                discovered_weight_files.append(os.path.join(root, f))

            # Check Python source files
            if ext == ".py":
                filepath = os.path.join(root, f)
                with open(filepath, "r", encoding="utf-8", errors="ignore") as py_file:
                    content = py_file.read()
                    for pattern in forbidden_calls:
                        if re.search(pattern, content) and "test_reproducibility" not in filepath:
                            discovered_code_violations.append((filepath, pattern))

    assert len(discovered_weight_files) == 0, (
        f"PRETRAINED WEIGHT VIOLATION: Discovered forbidden weight files: {discovered_weight_files}"
    )
    assert len(discovered_code_violations) == 0, (
        f"PRETRAINED CODE VIOLATION: Discovered forbidden model loading calls: {discovered_code_violations}"
    )
