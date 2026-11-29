"""
Checkpoint and Experiment Manifest Manager.
Dissertation: Per-Attack-Type False-Alarm Budgets by Split-Conformal Calibration
              for Flow-Based Network Intrusion Detection

Authority:
  - Phase 1 Specification (Section 6A.D: Runtime disconnection and checkpoint protection)
  - Anti-fabrication rules: Never overwrite valid completed results; resume only from verified checkpoints.
"""

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import hashlib
import json
import logging
import os
import shutil
from typing import Any, Dict, List, Optional
import numpy as np

logger = logging.getLogger(__name__)


@dataclass
class ExperimentCheckpoint:
    cell_id: str
    dataset: str
    model: str
    decision_layer: str
    split_id: str
    status: str  # "PENDING", "RUNNING", "COMPLETED", "FAILED"
    random_seed: int
    started_utc: Optional[str]
    completed_utc: Optional[str]
    model_artifact_path: Optional[str]
    score_matrix_hash: Optional[str]
    results_path: Optional[str]
    error_message: Optional[str] = None


class CheckpointManager:
    def __init__(self, checkpoints_dir: str = "checkpoints", manifest_file: Optional[str] = None):
        self.checkpoints_dir = checkpoints_dir
        os.makedirs(self.checkpoints_dir, exist_ok=True)
        self.manifest_file = manifest_file or os.path.join(self.checkpoints_dir, "experiment_manifest.json")
        self.manifest: Dict[str, Any] = self._load_manifest()

    def _load_manifest(self) -> Dict[str, Any]:
        if os.path.exists(self.manifest_file):
            try:
                with open(self.manifest_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as e:
                logger.warning(f"Error loading checkpoint manifest: {e}. Starting fresh.")
        return {
            "version": "2.1",
            "last_updated_utc": datetime.now(timezone.utc).isoformat(),
            "experiments": {}
        }

    def _save_manifest(self) -> None:
        self.manifest["last_updated_utc"] = datetime.now(timezone.utc).isoformat()
        temp_file = self.manifest_file + ".tmp"
        with open(temp_file, "w", encoding="utf-8") as f:
            json.dump(self.manifest, f, indent=2)
        shutil.move(temp_file, self.manifest_file)

    def get_experiment_status(self, cell_id: str) -> str:
        exp = self.manifest["experiments"].get(cell_id)
        if exp is None:
            return "PENDING"
        return exp.get("status", "PENDING")

    def register_experiment_start(
        self,
        cell_id: str,
        dataset: str,
        model: str,
        decision_layer: str,
        split_id: str,
        random_seed: int = 42
    ) -> ExperimentCheckpoint:
        """Marks experiment as RUNNING and creates a checkpoint entry."""
        current_status = self.get_experiment_status(cell_id)
        if current_status == "COMPLETED":
            logger.info(f"Experiment {cell_id} already COMPLETED. Will not overwrite.")
            return ExperimentCheckpoint(**self.manifest["experiments"][cell_id])

        checkpoint = ExperimentCheckpoint(
            cell_id=cell_id,
            dataset=dataset,
            model=model,
            decision_layer=decision_layer,
            split_id=split_id,
            status="RUNNING",
            random_seed=random_seed,
            started_utc=datetime.now(timezone.utc).isoformat(),
            completed_utc=None,
            model_artifact_path=None,
            score_matrix_hash=None,
            results_path=None
        )
        self.manifest["experiments"][cell_id] = asdict(checkpoint)
        self._save_manifest()
        return checkpoint

    def register_experiment_completion(
        self,
        cell_id: str,
        model_artifact_path: str,
        score_matrix_hash: str,
        results_path: str
    ) -> None:
        """Marks experiment as COMPLETED with verified hashes."""
        if cell_id not in self.manifest["experiments"]:
            raise KeyError(f"Experiment {cell_id} was not started.")

        exp = self.manifest["experiments"][cell_id]
        exp["status"] = "COMPLETED"
        exp["completed_utc"] = datetime.now(timezone.utc).isoformat()
        exp["model_artifact_path"] = model_artifact_path
        exp["score_matrix_hash"] = score_matrix_hash
        exp["results_path"] = results_path
        self._save_manifest()
        logger.info(f"Experiment {cell_id} COMPLETED and checkpointed.")

    def register_experiment_failure(self, cell_id: str, error_msg: str) -> None:
        """Marks experiment as FAILED with error diagnostic."""
        if cell_id in self.manifest["experiments"]:
            exp = self.manifest["experiments"][cell_id]
            exp["status"] = "FAILED"
            exp["error_message"] = str(error_msg)
            self._save_manifest()
            logger.error(f"Experiment {cell_id} FAILED: {error_msg}")

    def list_experiments_by_status(self) -> Dict[str, List[str]]:
        summary: Dict[str, List[str]] = {"PENDING": [], "RUNNING": [], "COMPLETED": [], "FAILED": []}
        for cid, data in self.manifest["experiments"].items():
            st = data.get("status", "PENDING")
            summary.setdefault(st, []).append(cid)
        return summary
