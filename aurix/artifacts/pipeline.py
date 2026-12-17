"""AURIX Universal File and Artifact Pipeline.

Provides end-to-end artifact creation, structural integrity verification,
path traversal defense, format validation, and safe download token issuance.
"""

from __future__ import annotations

import hashlib
import json
import logging
import mimetypes
import os
import re
import secrets
import time
from typing import Any, Dict, List, Optional, Tuple

logger = logging.getLogger("aurix.artifacts.pipeline")

# Magic bytes for binary verification
MAGIC_BYTES: Dict[str, bytes] = {
    "pdf": b"%PDF",
    "zip": b"PK\x03\x04",
    "png": b"\x89PNG\r\n\x1a\n",
    "jpg": b"\xff\xd8\xff",
    "gif": b"GIF8",
    "wav": b"RIFF",
    "mp4": b"ftyp",  # Common within first 8 bytes
}


class ArtifactSecurityError(Exception):
    """Raised when an artifact violates security, bounds, or sandbox constraints."""
    pass


class UniversalArtifactPipeline:
    """Manages the creation, verification, containment, and serving of user artifacts."""

    def __init__(self, storage_root: Optional[str] = None) -> None:
        if storage_root:
            self.storage_root = os.path.abspath(storage_root)
        else:
            self.storage_root = os.path.abspath(os.path.join(os.getcwd(), "artifacts"))
        os.makedirs(self.storage_root, exist_ok=True)
        self._tokens: Dict[str, Dict[str, Any]] = {}

    def get_safe_path(self, filename: str) -> str:
        """Sanitizes filename and prevents directory traversal attacks."""
        if ".." in filename or "/" in filename or "\\" in filename:
            raise ArtifactSecurityError(f"Directory traversal detected: {filename}")
        base = os.path.basename(filename)
        # Strip suspicious characters
        clean = re.sub(r"[^\w\.\-_]", "_", base)
        if not clean:
            clean = f"artifact_{int(time.time())}.dat"
        target_path = os.path.abspath(os.path.join(self.storage_root, clean))
        # Ensure it stays within storage_root
        if not target_path.startswith(self.storage_root):
            raise ArtifactSecurityError(f"Directory traversal detected: {filename}")
        return target_path

    def create_text_artifact(
        self,
        filename: str,
        content: str,
        format_type: str = "text",
    ) -> Dict[str, Any]:
        """Creates and verifies a text/markdown/json/csv file on disk."""
        target_path = self.get_safe_path(filename)
        with open(target_path, "w", encoding="utf-8") as f:
            f.write(content)

        return self.verify_and_register(target_path, format_type=format_type)

    def create_binary_artifact(
        self,
        filename: str,
        data: bytes,
        format_type: str = "binary",
    ) -> Dict[str, Any]:
        """Creates and verifies a binary deliverable on disk."""
        target_path = self.get_safe_path(filename)
        with open(target_path, "wb") as f:
            f.write(data)

        return self.verify_and_register(target_path, format_type=format_type)

    def verify_and_register(
        self,
        filepath: str,
        format_type: str = "auto",
    ) -> Dict[str, Any]:
        """Verifies file existence, non-empty size, format integrity, and hashes."""
        abs_path = os.path.abspath(filepath)
        if not abs_path.startswith(self.storage_root):
            raise ArtifactSecurityError("Access denied: File outside artifact storage boundary.")

        if not os.path.exists(abs_path):
            return {
                "success": False,
                "error": f"File creation failed: {os.path.basename(abs_path)} does not exist.",
                "verified": False,
            }

        size = os.path.getsize(abs_path)
        if size == 0:
            return {
                "success": False,
                "error": "Verification failed: Created file is empty (0 bytes).",
                "verified": False,
            }

        # Calculate SHA-256
        h = hashlib.sha256()
        with open(abs_path, "rb") as f:
            chunk = f.read(65536)
            while chunk:
                h.update(chunk)
                chunk = f.read(65536)
        sha256 = h.hexdigest()

        # Format Magic Header check where applicable
        ext = os.path.splitext(abs_path)[1].lower().lstrip(".")
        format_valid = True
        header_note = "Valid"

        with open(abs_path, "rb") as f:
            header_sample = f.read(32)

        if ext == "pdf" and not header_sample.startswith(b"%PDF"):
            format_valid = False
            header_note = "Missing %PDF magic signature"
        elif ext == "zip" and not header_sample.startswith(b"PK\x03\x04"):
            format_valid = False
            header_note = "Missing ZIP header signature"
        elif ext == "json":
            try:
                with open(abs_path, "r", encoding="utf-8") as jf:
                    json.load(jf)
            except Exception as e:
                format_valid = False
                header_note = f"Invalid JSON syntax: {str(e)}"

        # Generate single-use or session download token
        token = f"art_{secrets.token_urlsafe(16)}"
        filename = os.path.basename(abs_path)
        mime, _ = mimetypes.guess_type(filename)
        mime = mime or "application/octet-stream"

        self._tokens[token] = {
            "path": abs_path,
            "filename": filename,
            "mime": mime,
            "sha256": sha256,
            "size": size,
            "created_at": time.time(),
        }

        download_url = f"/api/artifacts/download/{filename}?token={token}"

        return {
            "success": True,
            "verified": format_valid,
            "verification_note": header_note,
            "filename": filename,
            "size_bytes": size,
            "sha256": sha256,
            "mime_type": mime,
            "download_token": token,
            "download_url": download_url,
        }

    def resolve_token(self, token: str, filename: str) -> Optional[Tuple[str, str, str]]:
        """Resolves token to safe absolute path, checking filename matches."""
        entry = self._tokens.get(token)
        if not entry:
            return None
        if entry["filename"] != filename:
            return None
        return entry["path"], entry["mime"], entry["filename"]


global_artifact_pipeline = UniversalArtifactPipeline()
