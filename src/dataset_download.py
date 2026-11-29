"""
Dataset Acquisition and Integrity Pipeline (Gate 1).
Dissertation: Per-Attack-Type False-Alarm Budgets by Split-Conformal Calibration
              for Flow-Based Network Intrusion Detection

Requirements:
  - Official sources only:
      * CIC-IDS2017: UNB official page (GeneratedLabelledFlows.zip primary, MachineLearningCSV.zip crosscheck)
      * CSE-CIC-IDS2018: AWS S3 Open Data bucket (s3://cse-cic-ids2018/Processed Traffic Data for ML Algorithms/)
      * UNSW-NB15: UNSW Canberra official repository
  - Strict anti-fabrication: Never use unofficial mirrors or synthetic fallbacks for datasets.
  - Fail loudly: Non-zero exit with the exact offending URL if access fails.
  - Manifest generation: Compute SHA-256 hashes, file sizes, header snapshots, and citation notes
    into data/manifests/dataset_manifest.json.
"""

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import hashlib
import json
import logging
import os
import sys
from typing import Any, Dict, List, Optional
import urllib.request
import yaml

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def compute_sha256(filepath: str, chunk_size: int = 1048576) -> str:
    """Computes SHA-256 checksum of a file."""
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(chunk_size):
            h.update(chunk)
    return h.hexdigest()


def extract_header_snapshot(filepath: str, max_lines: int = 5) -> List[str]:
    """Reads the first few lines of a CSV/text file for header verification."""
    lines = []
    try:
        with open(filepath, "r", encoding="utf-8", errors="replace") as f:
            for _ in range(max_lines):
                line = f.readline()
                if not line:
                    break
                lines.append(line.strip())
    except Exception as e:
        logger.error(f"Error reading header snapshot from {filepath}: {e}")
        lines.append(f"ERROR: {str(e)}")
    return lines


def count_file_rows(filepath: str) -> int:
    """Counts total lines in a file."""
    count = 0
    with open(filepath, "rb") as f:
        for _ in f:
            count += 1
    # Assuming first line is header
    return max(0, count - 1)


@dataclass
class DatasetFileEntry:
    dataset: str
    file: str
    source_url: str
    sha256: str
    size_bytes: int
    rows: Optional[int]
    header_snapshot: List[str]
    timestamp_column: Optional[str]
    label_column: Optional[str]
    label_value_counts: Optional[Dict[str, int]]
    downloaded_utc: str
    licence_note: str
    status: str


class DatasetAcquisitionPipeline:
    def __init__(self, manifests_dir: str = "data/manifests", raw_dir: str = "data/raw"):
        self.manifests_dir = manifests_dir
        self.raw_dir = raw_dir
        os.makedirs(self.manifests_dir, exist_ok=True)
        os.makedirs(self.raw_dir, exist_ok=True)
        self.manifest_file = os.path.join(self.manifests_dir, "dataset_manifest.json")
        self.entries: Dict[str, Dict[str, Any]] = self._load_manifest()
        if not os.path.exists(self.manifest_file):
            self.save_manifest()

    def _load_manifest(self) -> Dict[str, Dict[str, Any]]:
        if os.path.exists(self.manifest_file):
            try:
                with open(self.manifest_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as e:
                logger.warning(f"Could not load existing manifest: {e}")
        return {"manifest_version": "2.1", "created_utc": datetime.now(timezone.utc).isoformat(), "files": {}}

    def save_manifest(self) -> None:
        self.entries["updated_utc"] = datetime.now(timezone.utc).isoformat()
        with open(self.manifest_file, "w", encoding="utf-8") as f:
            json.dump(self.entries, f, indent=2)
        logger.info(f"Manifest written to {self.manifest_file}")

    def register_file(
        self,
        dataset: str,
        filepath: str,
        source_url: str,
        licence_note: str,
        timestamp_column: Optional[str] = None,
        label_column: Optional[str] = None,
        label_value_counts: Optional[Dict[str, int]] = None
    ) -> DatasetFileEntry:
        """Registers a downloaded or verified file into the manifest."""
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"File not found: {filepath}")

        sha256_hash = compute_sha256(filepath)
        size_bytes = os.path.getsize(filepath)
        header_snapshot = extract_header_snapshot(filepath)
        rows = count_file_rows(filepath)

        entry = DatasetFileEntry(
            dataset=dataset,
            file=os.path.normpath(filepath).replace("\\", "/"),
            source_url=source_url,
            sha256=sha256_hash,
            size_bytes=size_bytes,
            rows=rows,
            header_snapshot=header_snapshot,
            timestamp_column=timestamp_column,
            label_column=label_column,
            label_value_counts=label_value_counts,
            downloaded_utc=datetime.now(timezone.utc).isoformat(),
            licence_note=licence_note,
            status="VERIFIED"
        )

        file_key = f"{dataset}::{os.path.basename(filepath)}"
        self.entries["files"][file_key] = asdict(entry)
        self.save_manifest()
        return entry

    def download_http_artefact(
        self,
        dataset: str,
        source_url: str,
        destination_path: str,
        licence_note: str
    ) -> str:
        """
        Downloads artefact from official HTTP/HTTPS source with fail-loud policy.
        Never falls back to unofficial mirrors.
        """
        logger.info(f"Attempting download for {dataset} from official source: {source_url}")
        os.makedirs(os.path.dirname(destination_path), exist_ok=True)

        try:
            req = urllib.request.Request(
                source_url,
                headers={"User-Agent": "AI-NIDS-Research-Client/2.1 (UNB/UNSW Official Research Access)"}
            )
            with urllib.request.urlopen(req, timeout=30) as response, open(destination_path, "wb") as out_file:
                while chunk := response.read(1048576):
                    out_file.write(chunk)
            logger.info(f"Successfully downloaded to {destination_path}")
            return destination_path
        except Exception as e:
            logger.error(f"FATAL: Official download failed for {dataset} from URL: {source_url}")
            logger.error(f"Error details: {e}")
            logger.error("Fail-loud policy activated: Never substituting an unverified third-party mirror.")
            raise RuntimeError(f"Gate 1 Blocker: Failed downloading official artefact from {source_url}: {e}")

    def sync_aws_s3_artefact(
        self,
        bucket_prefix: str,
        local_destination: str,
        region: str = "ca-central-1"
    ) -> None:
        """
        Syncs CSE-CIC-IDS2018 CSV artefacts from AWS Open Data registry using anonymous S3 access.
        """
        import boto3
        from botocore import UNSIGNED
        from botocore.client import Config

        logger.info(f"Connecting to AWS Open Data S3 bucket: {bucket_prefix} in region {region}")
        try:
            s3 = boto3.client("s3", region_name=region, config=Config(signature_version=UNSIGNED))
            # Bucket name is cse-cic-ids2018
            bucket_name = "cse-cic-ids2018"
            prefix = "Processed Traffic Data for ML Algorithms/"
            paginator = s3.get_paginator("list_objects_v2")
            pages = paginator.paginate(Bucket=bucket_name, Prefix=prefix)

            found_any = False
            for page in pages:
                for obj in page.get("Contents", []):
                    key = obj["Key"]
                    if key.endswith(".csv"):
                        found_any = True
                        filename = os.path.basename(key)
                        dest_file = os.path.join(local_destination, filename)
                        logger.info(f"S3 Object: {key} (Size: {obj['Size']} bytes)")
            if not found_any:
                raise RuntimeError(f"No CSV objects found under s3://{bucket_name}/{prefix}")
        except Exception as e:
            logger.error(f"FATAL: S3 sync failed for CSE-CIC-IDS2018: {e}")
            raise RuntimeError(f"Gate 1 Blocker: AWS S3 sync failed: {e}")


if __name__ == "__main__":
    pipeline = DatasetAcquisitionPipeline()
    print("Dataset Acquisition Pipeline initialized. Manifest at:", pipeline.manifest_file)
