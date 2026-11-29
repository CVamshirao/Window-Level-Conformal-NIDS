"""
Google Colab Setup and Environment Integration Script.
Dissertation: Per-Attack-Type False-Alarm Budgets by Split-Conformal Calibration
              for Flow-Based Network Intrusion Detection

Authority:
  - Phase 1 Specification (Section 6A.A: Google Colab integration)
  - Persistent Drive mounting, local NVMe fast caching, directory setup.
"""

import logging
import os
import shutil
import sys
from typing import Optional

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def setup_colab_environment(
    drive_mount_point: str = "/content/drive",
    drive_project_subpath: str = "My Drive/AI_NIDS_Dissertation",
    local_scratch_dir: str = "/content/nids_local"
) -> dict:
    """
    Initializes Google Colab environment:
      1. Detects whether running inside Colab.
      2. Mounts Google Drive for persistent artifact storage.
      3. Sets up local fast SSD scratch directory for high-speed I/O.
      4. Ensures python sys.path includes the project root.
    """
    is_colab = "google.colab" in sys.modules
    logger.info(f"Colab Environment Detected: {is_colab}")

    persistent_dir = os.path.abspath(".")
    local_dir = os.path.abspath(local_scratch_dir)

    if is_colab:
        try:
            from google.colab import drive
            logger.info("Mounting Google Drive...")
            drive.mount(drive_mount_point, force_remount=False)
            persistent_dir = os.path.join(drive_mount_point, drive_project_subpath)
            os.makedirs(persistent_dir, exist_ok=True)
            logger.info(f"Persistent Drive path ready: {persistent_dir}")
        except Exception as e:
            logger.error(f"Failed to mount Google Drive: {e}")
            raise RuntimeError(f"Colab Drive Mount Failure: {e}")

        # Create local scratch storage on fast local instance SSD
        os.makedirs(local_dir, exist_ok=True)
        logger.info(f"Local fast NVMe scratch directory ready: {local_dir}")

    # Add project root to sys.path
    project_root = os.path.abspath(".")
    if project_root not in sys.path:
        sys.path.insert(0, project_root)

    return {
        "is_colab": is_colab,
        "persistent_dir": persistent_dir,
        "local_scratch_dir": local_dir,
        "project_root": project_root
    }


def cache_dataset_to_local_scratch(
    dataset_name: str,
    source_persistent_path: str,
    local_scratch_dir: str = "/content/nids_local"
) -> str:
    """
    Copies large dataset files from persistent Google Drive storage to
    local Colab instance storage (/content/) to eliminate Drive FUSE I/O latency.
    """
    if not os.path.exists(source_persistent_path):
        raise FileNotFoundError(f"Source dataset not found at {source_persistent_path}")

    filename = os.path.basename(source_persistent_path)
    dest_path = os.path.join(local_scratch_dir, filename)

    if os.path.exists(dest_path) and os.path.getsize(dest_path) == os.path.getsize(source_persistent_path):
        logger.info(f"Dataset already cached locally at {dest_path}")
        return dest_path

    logger.info(f"Caching {filename} from Drive to local fast scratch {dest_path}...")
    shutil.copy2(source_persistent_path, dest_path)
    logger.info("Cache copy complete.")
    return dest_path


if __name__ == "__main__":
    env = setup_colab_environment()
    print("Colab setup status:", env)
