"""End-to-End Integration test for Aurix Core Engine."""

import pytest
import tempfile
from pathlib import Path
from aurix.core.engine import AurixEngine
from aurix.models.providers.mock import MockModelProvider
from aurix.models.base import ToolCallRequest


def test_aurix_engine_end_to_end_workflow():
    with tempfile.TemporaryDirectory() as tmp_dir:
        audit_file = Path(tmp_dir) / "audit.jsonl"
        engine = AurixEngine(workspace_root=tmp_dir, audit_log_path=str(audit_file))

        # Program mock model provider to create a module and a unit test
        code_call = ToolCallRequest(
            tool_name="write_file",
            parameters={
                "path": "calc.py",
                "content": "def add(a: int, b: int) -> int:\n    return a + b\n"
            }
        )
        test_call = ToolCallRequest(
            tool_name="write_file",
            parameters={
                "path": "test_calc.py",
                "content": "from calc import add\n\ndef test_add():\n    assert add(2, 3) == 5\n"
            }
        )
        
        mock_provider = MockModelProvider(
            default_response="Implemented calc.py and test_calc.py",
            tool_call_sequence=[[code_call, test_call]],
        )
        engine.model_router.register_provider("mock", mock_provider)

        # 1. Execute goal
        session = engine.create_session(user_id="founder")
        result = engine.execute_goal(
            goal="Create an add function with passing unit test",
            role_name="CodeAgent",
            session=session
        )

        assert result["status"] == "COMPLETED"

        # 2. Verify files exist on disk in sandbox
        calc_path = engine.sandbox.resolve_path("calc.py")
        test_path = engine.sandbox.resolve_path("test_calc.py")
        assert calc_path.exists()
        assert test_path.exists()

        # 3. Empirical Verification: Run pytest inside the sandbox
        v_res = engine.test_verifier.verify(test_command=f"python -m pytest {test_path}")
        assert v_res.passed, f"Pytest verification failed: {v_res.failure_reason}"

        # 4. Check cryptographic audit log integrity
        assert audit_file.exists()
        assert engine.audit_logger.verify_chain_integrity(), "Audit log hash chain integrity check failed!"
        
        entries = engine.audit_logger.get_recent_entries()
        assert len(entries) >= 3  # Session create, Agent start, Agent complete
