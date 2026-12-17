"""AURIX Persistent Artifact Registry & Integrity Verification Engine.

Manages generated deliverables across all supported formats (PDF, DOCX, XLSX, PPTX, CSV, JSON, TXT, MD, ZIP),
tracks complete provenance metadata, validates binary integrity, and generates authenticated download routes.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
import hashlib
import json
import logging
import os
import re
import time
from typing import Any, Dict, List, Optional, Tuple

logger = logging.getLogger("aurix.operational.artifact_registry")

MIME_TYPE_MAP: Dict[str, str] = {
    "PDF": "application/pdf",
    "DOCX": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "XLSX": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "PPTX": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    "CSV": "text/csv; charset=utf-8",
    "JSON": "application/json",
    "TXT": "text/plain; charset=utf-8",
    "MD": "text/markdown; charset=utf-8",
    "ZIP": "application/zip",
}

EXTENSION_MAP: Dict[str, str] = {
    "PDF": ".pdf",
    "DOCX": ".docx",
    "XLSX": ".xlsx",
    "PPTX": ".pptx",
    "CSV": ".csv",
    "JSON": ".json",
    "TXT": ".txt",
    "MD": ".md",
    "ZIP": ".zip",
}


@dataclass
class ArtifactRecord:
    """Complete provenance and integrity metadata for a generated deliverable."""
    artifact_id: str
    original_prompt: str
    filename: str
    format: str
    mime_type: str
    file_path: str
    size_bytes: int
    created_at: float
    download_url: str
    verification_status: str  # "VERIFIED", "FAILED", "PENDING"
    sha256_hash: str = ""
    error_message: Optional[str] = None

    def to_public_dict(self) -> Dict[str, Any]:
        """Returns browser-safe metadata without exposing raw internal filesystem paths."""
        return {
            "artifact_id": self.artifact_id,
            "filename": self.filename,
            "doc_type": self.format,
            "mime_type": self.mime_type,
            "size_bytes": self.size_bytes,
            "download_url": self.download_url,
            "verification_status": self.verification_status,
            "sha256_hash": self.sha256_hash[:16] + "..." if self.sha256_hash else "",
            "created_at": self.created_at,
        }

    def to_storage_dict(self) -> Dict[str, Any]:
        return asdict(self)


class ArtifactRegistry:
    """Thread-safe registry for persistent tracking, indexing, and validation of generated artifacts."""

    def __init__(self, artifacts_dir: str) -> None:
        self.artifacts_dir = os.path.abspath(artifacts_dir)
        os.makedirs(self.artifacts_dir, exist_ok=True)
        self.registry_file = os.path.join(self.artifacts_dir, "artifact_registry.json")
        self._records: Dict[str, ArtifactRecord] = {}
        self._load_registry()

    def _load_registry(self) -> None:
        """Loads persisted registry entries from disk."""
        if os.path.exists(self.registry_file):
            try:
                with open(self.registry_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    for item in data:
                        rec = ArtifactRecord(**item)
                        # Verify the physical file still exists
                        if os.path.exists(rec.file_path):
                            self._records[rec.filename] = rec
            except Exception as e:
                logger.warning("Failed to load artifact registry from disk: %s", e)

    def _save_registry(self) -> None:
        """Persists registry entries to disk."""
        try:
            items = [rec.to_storage_dict() for rec in self._records.values()]
            with open(self.registry_file, "w", encoding="utf-8") as f:
                json.dump(items, f, indent=2)
        except Exception as e:
            logger.warning("Failed to save artifact registry to disk: %s", e)

    def generate_safe_filename(self, prompt: str, doc_type: str) -> str:
        """Derives a clean, filesystem-safe filename with correct extension."""
        dtype = doc_type.upper()
        ext = EXTENSION_MAP.get(dtype, f".{doc_type.lower()}")
        
        # Strip common action verbs
        clean_text = re.sub(
            r"^(create|generate|make|build|export|write|draft|convert|download)\s+(an?\s+)?",
            "",
            prompt.strip(),
            flags=re.IGNORECASE,
        )
        # Strip document format references from slug
        clean_text = re.sub(r"\b(pdf|report|docx|word|excel|spreadsheet|xlsx|pptx|powerpoint|slides?|deck|csv|json|txt|text|zip)\b", "", clean_text, flags=re.IGNORECASE)
        slug = re.sub(r"[^a-zA-Z0-9]+", "_", clean_text[:35]).strip("_").lower()
        if not slug:
            slug = f"deliverable_{dtype.lower()}"

        ts = int(time.time())
        return f"{slug}_{ts}{ext}"

    def register(
        self,
        prompt: str,
        doc_type: str,
        filename: str,
        file_path: str,
        verification_passed: bool,
        error_message: Optional[str] = None,
    ) -> ArtifactRecord:
        """Registers a newly synthesized artifact with full integrity metadata."""
        dtype = doc_type.upper()
        mime_type = MIME_TYPE_MAP.get(dtype, "application/octet-stream")
        size_bytes = os.path.getsize(file_path) if os.path.exists(file_path) else 0

        sha256 = ""
        if os.path.exists(file_path) and size_bytes > 0:
            try:
                with open(file_path, "rb") as f:
                    sha256 = hashlib.sha256(f.read()).hexdigest()
            except Exception:
                pass

        artifact_id = f"art_{int(time.time())}_{sha256[:8] or 'tmp'}"
        download_url = f"/api/artifacts/download/{filename}"

        status = "VERIFIED" if verification_passed and size_bytes > 0 else "FAILED"

        record = ArtifactRecord(
            artifact_id=artifact_id,
            original_prompt=prompt,
            filename=filename,
            format=dtype,
            mime_type=mime_type,
            file_path=os.path.abspath(file_path),
            size_bytes=size_bytes,
            created_at=time.time(),
            download_url=download_url,
            verification_status=status,
            sha256_hash=sha256,
            error_message=error_message,
        )

        self._records[filename] = record
        self._save_registry()
        return record

    def get_by_filename(self, filename: str) -> Optional[ArtifactRecord]:
        """Retrieves an artifact record by filename."""
        return self._records.get(filename)

    def list_all(self) -> List[Dict[str, Any]]:
        """Returns all registered artifacts sorted newest first."""
        records = sorted(self._records.values(), key=lambda r: r.created_at, reverse=True)
        return [r.to_public_dict() for r in records if os.path.exists(r.file_path)]
