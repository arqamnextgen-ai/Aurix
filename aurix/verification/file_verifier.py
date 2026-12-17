"""Empirical File and Hash Verifier."""

import hashlib
from pathlib import Path
from typing import Any, Optional
from aurix.verification.base import BaseVerifier, VerificationResult
from aurix.sandbox.base import BaseSandbox


class FileVerifier(BaseVerifier):
    """Empirically validates that an expected file exists, is non-empty, and optionally matches content/hash."""
    name = "file_verifier"

    def __init__(self, sandbox: Optional[BaseSandbox] = None) -> None:
        self.sandbox = sandbox

    def verify(
        self,
        path: str,
        expected_substring: Optional[str] = None,
        expected_sha256: Optional[str] = None,
        min_bytes: int = 1,
        **kwargs: Any
    ) -> VerificationResult:
        try:
            target_path = self.sandbox.resolve_path(path) if self.sandbox else Path(path).resolve()
            
            if not target_path.exists():
                return VerificationResult(
                    verifier_name=self.name,
                    passed=False,
                    failure_reason=f"File does not exist: '{path}'",
                )

            size = target_path.stat().st_size
            if size < min_bytes:
                return VerificationResult(
                    verifier_name=self.name,
                    passed=False,
                    failure_reason=f"File is smaller than minimum required bytes ({size} < {min_bytes})",
                )

            content = target_path.read_text(encoding="utf-8")
            if expected_substring and expected_substring not in content:
                return VerificationResult(
                    verifier_name=self.name,
                    passed=False,
                    failure_reason=f"Expected substring was not found in '{path}'",
                )

            if expected_sha256:
                content_hash = hashlib.sha256(target_path.read_bytes()).hexdigest()
                if content_hash != expected_sha256:
                    return VerificationResult(
                        verifier_name=self.name,
                        passed=False,
                        failure_reason=f"SHA-256 mismatch (got {content_hash}, expected {expected_sha256})",
                    )

            return VerificationResult(
                verifier_name=self.name,
                passed=True,
                details={"path": str(target_path), "bytes": size},
            )
        except Exception as e:
            return VerificationResult(
                verifier_name=self.name,
                passed=False,
                failure_reason=str(e),
            )
