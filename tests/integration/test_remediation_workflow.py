"""End-to-End Integration Tests for Autonomous Bug Remediation Workflow."""

import shutil
import tempfile
import subprocess
from pathlib import Path
from aurix.core.engine import AurixEngine
from aurix.core.remediation_workflow import AutonomousRemediationWorkflow
from aurix.models.providers.mock import MockModelProvider
from aurix.models.base import ToolCallRequest, ModelRequest, ModelResponse
from aurix.agents.bug_hunter import BugStatus


def test_autonomous_remediation_workflow_success():
    demo_src = Path("demo_projects/buggy_python_app").resolve()

    with tempfile.TemporaryDirectory() as tmp_dir:
        # Clone / copy demo project into test sandbox
        target_dir = Path(tmp_dir) / "app"
        shutil.copytree(demo_src, target_dir)

        # Setup AurixEngine
        audit_file = Path(tmp_dir) / "remediation_audit.jsonl"
        engine = AurixEngine(workspace_root=str(target_dir), audit_log_path=str(audit_file))

        # Reproduction test code demonstrating 4th request off-by-one bug
        reproduction_code = (
            "from rate_limiter import RateLimiter\n\n"
            "def test_rate_limiter_boundary():\n"
            "    limiter = RateLimiter(max_requests=3, window_seconds=60)\n"
            "    # Make 3 allowed requests\n"
            "    for _ in range(3):\n"
            "        limiter.record_request('client_1')\n"
            "    # 4th request must be blocked!\n"
            "    assert not limiter.is_allowed('client_1'), 'Off-by-one error: 4th request was allowed!'\n"
        )

        # Fixed code
        fixed_code = (
            '"""Sliding Window Rate Limiter Service - Fixed."""\n'
            "import time\n"
            "from typing import Dict, List, Optional\n\n"
            "class RateLimiter:\n"
            "    def __init__(self, max_requests: int = 3, window_seconds: float = 60.0) -> None:\n"
            "        self.max_requests = max_requests\n"
            "        self.window_seconds = window_seconds\n"
            "        self.requests: Dict[str, List[float]] = {}\n\n"
            "    def record_request(self, client_id: str, timestamp: Optional[float] = None) -> None:\n"
            "        now = timestamp if timestamp is not None else time.time()\n"
            "        if client_id not in self.requests:\n"
            "            self.requests[client_id] = []\n"
            "        self.requests[client_id].append(now)\n\n"
            "    def is_allowed(self, client_id: str, timestamp: Optional[float] = None) -> bool:\n"
            "        now = timestamp if timestamp is not None else time.time()\n"
            "        if client_id not in self.requests:\n"
            "            return True\n"
            "        cutoff = now - self.window_seconds\n"
            "        valid_requests = [t for t in self.requests[client_id] if t > cutoff]\n"
            "        self.requests[client_id] = valid_requests\n"
            "        # FIXED: Changed > to >=\n"
            "        if len(valid_requests) >= self.max_requests:\n"
            "            return False\n"
            "        return True\n"
        )

        def mock_llm_handler(req: ModelRequest) -> ModelResponse:
            prompt = req.prompt.lower()
            if "analyze defect context" in prompt:
                # BugHunter inspection response
                return ModelResponse(
                    content="Off-by-one boundary defect in RateLimiter.is_allowed. Comparison operator should be >= instead of >.",
                    model_name="aurix-mock",
                )
            elif "apply fix" in prompt:
                # CodeAgent fix tool call
                return ModelResponse(
                    content="Applied surgical fix in rate_limiter.py (changed > to >=).",
                    tool_calls=[
                        ToolCallRequest(
                            tool_name="write_file",
                            parameters={"path": "rate_limiter.py", "content": fixed_code, "overwrite": True}
                        )
                    ],
                    model_name="aurix-mock",
                )
            return ModelResponse(content="Acknowledged.", model_name="aurix-mock")

        mock_provider = MockModelProvider(custom_handler=mock_llm_handler)
        engine.model_router.register_provider("mock", mock_provider)

        # Hook bug hunter reproduction code for this test
        workflow = AutonomousRemediationWorkflow(engine=engine)
        
        # Patch bug_hunter.investigate to include the reproduction code
        orig_investigate = workflow.engine.agent_factory.create_agent
        
        def patched_factory(spec):
            agent = orig_investigate(spec)
            if spec.role_name == "BugHunterAgent":
                real_investigate = agent.investigate
                def custom_investigate(desc):
                    rep = real_investigate(desc)
                    rep.reproduction_code = reproduction_code
                    return rep
                agent.investigate = custom_investigate
            return agent
        workflow.engine.agent_factory.create_agent = patched_factory

        # Execute the workflow!
        result = workflow.execute_remediation(
            goal="Find and fix the off-by-one rate limiter defect in the authorized codebase."
        )

        # Verify outcome
        assert result["status"] == "READY_FOR_HUMAN_REVIEW"
        assert result["dag_finished"] is True
        assert result["audit_chain_valid"] is True

        report = result["report"]
        assert report.bug_report.status == BugStatus.VERIFIED_FIX
        assert report.verification_proof["passed"] is True
        assert "aurix/fix-" in report.branch_name

        # Verify the fix actually exists on disk in the sandbox
        rate_limiter_file = engine.sandbox.resolve_path("rate_limiter.py")
        assert "len(valid_requests) >= self.max_requests" in rate_limiter_file.read_text(encoding="utf-8")


def test_remediation_workflow_fails_safely_on_broken_fix():
    demo_src = Path("demo_projects/buggy_python_app").resolve()

    with tempfile.TemporaryDirectory() as tmp_dir:
        target_dir = Path(tmp_dir) / "app"
        shutil.copytree(demo_src, target_dir)

        engine = AurixEngine(workspace_root=str(target_dir))

        reproduction_code = (
            "from rate_limiter import RateLimiter\n\n"
            "def test_rate_limiter_boundary():\n"
            "    limiter = RateLimiter(max_requests=3, window_seconds=60)\n"
            "    for _ in range(3):\n"
            "        limiter.record_request('client_1')\n"
            "    assert not limiter.is_allowed('client_1')\n"
        )

        broken_fix = "syntax error !!! invalid python code"

        def mock_llm_handler(req: ModelRequest) -> ModelResponse:
            prompt = req.prompt.lower()
            if "analyze defect context" in prompt:
                return ModelResponse(content="Diagnosed defect.", model_name="aurix-mock")
            elif "apply fix" in prompt:
                return ModelResponse(
                    content="Writing invalid fix.",
                    tool_calls=[
                        ToolCallRequest(
                            tool_name="write_file",
                            parameters={"path": "rate_limiter.py", "content": broken_fix, "overwrite": True}
                        )
                    ],
                    model_name="aurix-mock",
                )
            return ModelResponse(content="OK", model_name="aurix-mock")

        mock_provider = MockModelProvider(custom_handler=mock_llm_handler)
        engine.model_router.register_provider("mock", mock_provider)

        workflow = AutonomousRemediationWorkflow(engine=engine, max_fix_retries=2)
        
        orig_factory = workflow.engine.agent_factory.create_agent
        def patched_factory(spec):
            agent = orig_factory(spec)
            if spec.role_name == "BugHunterAgent":
                real_investigate = agent.investigate
                def custom_investigate(desc):
                    rep = real_investigate(desc)
                    rep.reproduction_code = reproduction_code
                    return rep
                agent.investigate = custom_investigate
            return agent
        workflow.engine.agent_factory.create_agent = patched_factory

        # Execute
        result = workflow.execute_remediation(goal="Fix bug with invalid syntax")

        # Must NOT declare success!
        assert result["status"] == "FAILED_VERIFICATION"
        assert result["attempts"] == 2
        assert "Test command exited" in result["error"] or "Verification failed" in result["error"]
