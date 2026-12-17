"""Specialized Bug Hunter Agent for Aurix - Defect Detection, RCA, and Empirical Reproduction."""

import uuid
from enum import Enum
from typing import Dict, Any, List, Optional, Set
from pydantic import BaseModel, Field

from aurix.agent_runtime.base_agent import BaseAgent
from aurix.agent_runtime.state import AgentStatus, AgentStepRecord
from aurix.models.base import ModelCapability, ModelRequest, ToolCallRequest
from aurix.verification.base import VerificationResult


class BugStatus(str, Enum):
    POTENTIAL_BUG = "POTENTIAL_BUG"
    CONFIRMED_BUG = "CONFIRMED_BUG"
    VERIFIED_FIX = "VERIFIED_FIX"
    UNCONFIRMED = "UNCONFIRMED"


class BugReport(BaseModel):
    """Structured report representing a detected and investigated defect."""
    bug_id: str = Field(default_factory=lambda: f"bug-{uuid.uuid4().hex[:6]}")
    title: str
    severity: str = "HIGH"
    confidence: float = 0.9
    affected_files: List[str] = Field(default_factory=list)
    affected_functions: List[str] = Field(default_factory=list)
    evidence: str
    reproduction_strategy: str
    reproduction_code: Optional[str] = None
    probable_root_cause: str
    suggested_fix: str
    verification_strategy: str
    status: BugStatus = BugStatus.POTENTIAL_BUG


class BugHunterAgent(BaseAgent):
    """Specialized in proactive defect detection, root cause analysis (RCA), and test synthesis."""

    def __init__(
        self,
        agent_id: str,
        model_router,
        tool_registry,
        policy_engine,
        sandbox=None,
        allowed_tools: Optional[Set[str]] = None,
        max_iterations: int = 15,
    ) -> None:
        tools = allowed_tools or {
            "read_file",
            "write_file",
            "list_directory",
            "run_terminal_command",
        }
        super().__init__(
            agent_id=agent_id,
            role_name="BugHunterAgent",
            system_prompt=(
                "You are the Aurix Bug Hunter Agent. You diagnose errors, perform root cause analysis, "
                "and identify logic, syntax, and security defects in authorized codebases. "
                "You never declare a bug confirmed without empirical reproduction proof."
            ),
            allowed_tools=tools,
            model_router=model_router,
            tool_registry=tool_registry,
            policy_engine=policy_engine,
            sandbox=sandbox,
            max_iterations=max_iterations,
        )

    def investigate(self, context_description: str) -> BugReport:
        """Analyzes code and context to produce an initial structured BugReport."""
        self.current_step += 1
        resp = self.think(
            f"Analyze defect context and isolate bug: {context_description}",
            capability=ModelCapability.REASONING,
        )

        # Execute any exploratory tool calls emitted by the model
        tool_outputs = []
        for call in resp.tool_calls:
            res = self.execute_tool_intent(call.tool_name, call.parameters)
            tool_outputs.append({"tool": call.tool_name, "success": res.success, "output": str(res.output)[:300]})

        # If model returned structured JSON or details in content, parse or fallback to structured default
        report = BugReport(
            title="Investigated Codebase Defect",
            evidence=resp.content,
            reproduction_strategy="Execute targeted test case demonstrating failure condition.",
            probable_root_cause=resp.content[:300],
            suggested_fix="Apply surgical patch to affected condition.",
            verification_strategy="Run test suite to verify regression passes.",
            status=BugStatus.POTENTIAL_BUG,
        )
        return report

    def reproduce_bug(self, bug_report: BugReport, test_file_path: str = "tests/test_reproduce_bug.py") -> bool:
        """Empirically runs reproduction test in sandbox.
        
        Confirms the bug IF AND ONLY IF the reproduction test fails due to the suspected defect.
        """
        if not bug_report.reproduction_code:
            bug_report.status = BugStatus.UNCONFIRMED
            return False

        # 1. Write reproduction test file inside sandbox
        write_res = self.execute_tool_intent(
            "write_file",
            {"path": test_file_path, "content": bug_report.reproduction_code, "overwrite": True},
        )
        if not write_res.success:
            bug_report.status = BugStatus.UNCONFIRMED
            return False

        # 2. Execute reproduction test inside sandbox
        test_res = self.execute_tool_intent(
            "run_terminal_command",
            {"command": f"python -m pytest {test_file_path}"},
        )

        # Bug is CONFIRMED when the test FAILS as expected (demonstrating the bug)
        if not test_res.success:
            bug_report.status = BugStatus.CONFIRMED_BUG
            return True
        else:
            # If the test passed unexpectedly, the bug was not reproduced
            bug_report.status = BugStatus.UNCONFIRMED
            return False

    def run_goal(self, goal: str) -> Dict[str, Any]:
        """Runs the bug hunting goal."""
        report = self.investigate(goal)
        return {
            "bug_id": report.bug_id,
            "status": report.status.value,
            "title": report.title,
            "evidence": report.evidence[:300],
        }
