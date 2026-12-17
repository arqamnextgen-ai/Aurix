"""Empirical Test Suite Verifier (Pytest / Unit Testing)."""

import subprocess
import time
from pathlib import Path
from typing import Any, Optional
from aurix.verification.base import BaseVerifier, VerificationResult
from aurix.sandbox.base import BaseSandbox


class TestSuiteVerifier(BaseVerifier):
    """Executes a test suite command inside the sandbox and checks exit code and results."""
    __test__ = False
    name = "test_suite_verifier"

    def __init__(self, sandbox: Optional[BaseSandbox] = None) -> None:
        self.sandbox = sandbox

    def verify(
        self,
        test_command: str = "pytest",
        timeout_sec: int = 60,
        **kwargs: Any
    ) -> VerificationResult:
        cwd = str(self.sandbox.root_path) if self.sandbox else None
        start_t = time.perf_counter()

        try:
            res = subprocess.run(
                test_command,
                shell=True,
                cwd=cwd,
                capture_output=True,
                text=True,
                timeout=timeout_sec,
            )
            passed = (res.returncode == 0)
            return VerificationResult(
                verifier_name=self.name,
                passed=passed,
                details={
                    "command": test_command,
                    "returncode": res.returncode,
                    "stdout": res.stdout[-2000:],  # last 2000 chars
                    "stderr": res.stderr[-2000:],
                    "duration_sec": time.perf_counter() - start_t,
                },
                failure_reason=None if passed else f"Test command exited with code {res.returncode}",
            )
        except subprocess.TimeoutExpired:
            return VerificationResult(
                verifier_name=self.name,
                passed=False,
                failure_reason=f"Test run timed out after {timeout_sec} seconds.",
            )
        except Exception as e:
            return VerificationResult(
                verifier_name=self.name,
                passed=False,
                failure_reason=str(e),
            )
