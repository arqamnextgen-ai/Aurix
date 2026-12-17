"""Unit tests for Aurix Verification Subsystem."""

import pytest
import tempfile
import hashlib
from aurix.sandbox.local_dir import LocalDirectorySandbox
from aurix.verification.file_verifier import FileVerifier
from aurix.verification.test_verifier import TestSuiteVerifier


def test_file_verifier():
    with tempfile.TemporaryDirectory() as tmp_dir:
        sandbox = LocalDirectorySandbox(directory_path=tmp_dir)
        verifier = FileVerifier(sandbox=sandbox)

        # Non-existent file
        v_missing = verifier.verify("nonexistent.txt")
        assert not v_missing.passed
        assert "File does not exist" in v_missing.failure_reason

        # Create valid file
        test_file = sandbox.resolve_path("verified.txt")
        content = "Aurix verified output."
        test_file.write_text(content, encoding="utf-8")
        expected_sha = hashlib.sha256(content.encode("utf-8")).hexdigest()

        # Success with hash and substring
        v_ok = verifier.verify(
            path="verified.txt",
            expected_substring="Aurix verified",
            expected_sha256=expected_sha,
        )
        assert v_ok.passed
        assert v_ok.details["bytes"] > 0


def test_test_suite_verifier():
    with tempfile.TemporaryDirectory() as tmp_dir:
        sandbox = LocalDirectorySandbox(directory_path=tmp_dir)
        verifier = TestSuiteVerifier(sandbox=sandbox)

        # Passing command
        res_pass = verifier.verify(test_command="python -c \"exit(0)\"")
        assert res_pass.passed

        # Failing command
        res_fail = verifier.verify(test_command="python -c \"exit(1)\"")
        assert not res_fail.passed
        assert "exited with code 1" in res_fail.failure_reason
