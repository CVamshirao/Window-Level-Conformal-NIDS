"""
Hardware and CUDA Environment Audit for Google Colab.
Dissertation: Per-Attack-Type False-Alarm Budgets by Split-Conformal Calibration
              for Flow-Based Network Intrusion Detection

Authority:
  - Phase 1 Specification (Section 6A.A.4, 6A.A.5: Environment & GPU verification)
"""

from dataclasses import dataclass, asdict
import json
import logging
import os
import platform
import subprocess
import sys
from typing import Any, Dict, List, Optional
import psutil

logger = logging.getLogger(__name__)


@dataclass
class GPUHardwareReport:
    gpu_available: bool
    gpu_count: int
    gpu_models: List[str]
    vram_total_mb: List[float]
    vram_free_mb: List[float]
    cuda_driver_version: Optional[str]
    xgboost_gpu_supported: bool
    lightgbm_gpu_supported: bool
    diagnostics: List[str]


@dataclass
class SystemHardwareReport:
    platform_system: str
    platform_release: str
    cpu_model: str
    cpu_physical_cores: int
    cpu_logical_cores: int
    system_ram_total_gb: float
    system_ram_available_gb: float
    python_version: str
    packages: Dict[str, str]
    gpu_report: GPUHardwareReport


def audit_colab_environment(output_json_path: Optional[str] = "logs/colab_env_report.json") -> SystemHardwareReport:
    """
    Performs comprehensive audit of cloud GPU, CPU, RAM, CUDA, and machine learning libraries.
    Verifies actual GPU accessibility before model training can proceed.
    """
    diagnostics = []

    # 1. CPU and RAM Audit
    cpu_phys = psutil.cpu_count(logical=False) or 1
    cpu_log = psutil.cpu_count(logical=True) or 1
    mem = psutil.virtual_memory()
    ram_total_gb = mem.total / (1024**3)
    ram_avail_gb = mem.available / (1024**3)

    cpu_model = platform.processor() or "Unknown CPU"

    # 2. Package Versions
    pkgs = {}
    for mod_name in ["numpy", "pandas", "scipy", "sklearn", "lightgbm", "xgboost", "torch"]:
        try:
            m = __import__(mod_name)
            pkgs[mod_name] = getattr(m, "__version__", "installed")
        except ImportError:
            pkgs[mod_name] = "NOT_INSTALLED"

    # 3. GPU and CUDA Audit
    gpu_available = False
    gpu_count = 0
    gpu_models = []
    vram_total = []
    vram_free = []
    cuda_driver_version = None

    # Check via torch if available
    try:
        import torch
        if torch.cuda.is_available():
            gpu_available = True
            gpu_count = torch.cuda.device_count()
            for i in range(gpu_count):
                props = torch.cuda.get_device_properties(i)
                gpu_models.append(props.name)
                vram_total.append(round(props.total_memory / (1024**2), 2))
                # Note: mem_get_info returns (free, total)
                free_bytes, _ = torch.cuda.mem_get_info(i)
                vram_free.append(round(free_bytes / (1024**2), 2))
            cuda_driver_version = str(torch.version.cuda)
            diagnostics.append(f"PyTorch CUDA active: {gpu_count} device(s) detected: {gpu_models}")
        else:
            diagnostics.append("PyTorch reports torch.cuda.is_available() == False.")
    except Exception as e:
        diagnostics.append(f"Torch GPU probe exception: {e}")

    # Fallback to nvidia-smi if torch check not definitive
    if not gpu_available:
        try:
            smi_out = subprocess.check_output(
                ["nvidia-smi", "--query-gpu=name,memory.total,memory.free", "--format=csv,noheader"],
                encoding="utf-8"
            )
            lines = [line.strip() for line in smi_out.strip().split("\n") if line.strip()]
            if lines:
                gpu_available = True
                gpu_count = len(lines)
                for line in lines:
                    parts = [p.strip() for p in line.split(",")]
                    gpu_models.append(parts[0])
                    vram_total.append(float(parts[1].split()[0]))
                    vram_free.append(float(parts[2].split()[0]))
                diagnostics.append(f"nvidia-smi detected {gpu_count} device(s): {gpu_models}")
        except Exception as e:
            diagnostics.append(f"nvidia-smi unavailable or failed: {e}")

    # 4. Model Library GPU Compatibility Checks
    xgb_gpu_ok = False
    try:
        import xgboost as xgb
        # Check XGBoost CUDA compatibility with a tiny test tensor
        if gpu_available:
            X_dummy = np.random.randn(10, 2)
            y_dummy = np.array([0, 1] * 5)
            # hist tree method with cuda
            dtrain = xgb.DMatrix(X_dummy, label=y_dummy)
            params = {"tree_method": "hist", "device": "cuda", "max_depth": 2}
            bst = xgb.train(params, dtrain, num_boost_round=1)
            xgb_gpu_ok = True
            diagnostics.append("XGBoost CUDA GPU acceleration verified working.")
        else:
            diagnostics.append("XGBoost GPU check skipped: No GPU detected.")
    except Exception as e:
        diagnostics.append(f"XGBoost CUDA check failed: {e}")

    lgb_gpu_ok = False
    try:
        import lightgbm as lgb
        # LightGBM GPU support requires OpenCL / CUDA build
        if gpu_available:
            try:
                ds = lgb.Dataset(np.random.randn(10, 2), label=[0, 1] * 5)
                # Try device='cuda' or device='gpu'
                params = {"device": "cuda", "verbose": -1}
                gbm = lgb.train(params, ds, num_boost_round=1)
                lgb_gpu_ok = True
                diagnostics.append("LightGBM CUDA build verified working.")
            except Exception as e_lgb:
                diagnostics.append(
                    f"LightGBM GPU build not available ({e_lgb}). Falling back to multi-threaded CPU."
                )
    except Exception as e:
        diagnostics.append(f"LightGBM check exception: {e}")

    gpu_rep = GPUHardwareReport(
        gpu_available=gpu_available,
        gpu_count=gpu_count,
        gpu_models=gpu_models,
        vram_total_mb=vram_total,
        vram_free_mb=vram_free,
        cuda_driver_version=cuda_driver_version,
        xgboost_gpu_supported=xgb_gpu_ok,
        lightgbm_gpu_supported=lgb_gpu_ok,
        diagnostics=diagnostics
    )

    sys_rep = SystemHardwareReport(
        platform_system=platform.system(),
        platform_release=platform.release(),
        cpu_model=cpu_model,
        cpu_physical_cores=cpu_phys,
        cpu_logical_cores=cpu_log,
        system_ram_total_gb=round(ram_total_gb, 2),
        system_ram_available_gb=round(ram_avail_gb, 2),
        python_version=platform.python_version(),
        packages=pkgs,
        gpu_report=gpu_rep
    )

    if output_json_path:
        os.makedirs(os.path.dirname(output_json_path), exist_ok=True)
        with open(output_json_path, "w", encoding="utf-8") as f:
            json.dump(asdict(sys_rep), f, indent=2)
        logger.info(f"Colab environment audit written to {output_json_path}")

    return sys_rep


if __name__ == "__main__":
    report = audit_colab_environment()
    print("Environment Audit Complete:")
    print(f"  OS: {report.platform_system} {report.platform_release}")
    print(f"  CPU Logical Cores: {report.cpu_logical_cores}, RAM: {report.system_ram_total_gb:.1f} GB")
    print(f"  GPU Available: {report.gpu_report.gpu_available}")
    if report.gpu_report.gpu_available:
        print(f"  GPU Models: {report.gpu_report.gpu_models}")
        print(f"  XGBoost CUDA: {report.gpu_report.xgboost_gpu_supported}")
        print(f"  LightGBM GPU: {report.gpu_report.lightgbm_gpu_supported}")
    else:
        print("  NOTICE: Running on CPU runtime (Local Machine). Google Colab GPU runtime required for Phase 2 training.")
