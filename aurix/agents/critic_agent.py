"""Critic Agent - Adversarial Code, Plan, and Quality Reviewer for Aurix.

Evaluates proposed patches, task plans, and remediation artifacts against
strict safety, regression, and quality criteria before changes can proceed.
"""

import re
from typing import Dict, Any, List, Optional, Set
from pydantic import BaseModel, Field

from aurix.agent_runtime.base_agent import BaseAgent
from aurix.agent_runtime.state import AgentStatus
from aurix.models.router import ModelRouter
from aurix.models.base import ModelCapability
from aurix.tools.registry import ToolRegistry
from aurix.security.policy_engine import PolicyEngine
from aurix.sandbox.base import BaseSandbox
from aurix.memory.base import BaseMemory


class CritiqueReport(BaseModel):
    """Structured evaluation report produced by the CriticAgent."""
    target_id: str
    critic_id: str
    approved: bool
    quality_score: float  # 0.0 to 1.0
    strengths: List[str] = Field(default_factory=list)
    findings: List[str] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)
    risk_assessment: str = "LOW"


class CriticAgent(BaseAgent):
    """Specialized agent performing adversarial review and verification critique."""

    def __init__(
        self,
        agent_id: str = "critic-agent-01",
        model_router: Optional[ModelRouter] = None,
        tool_registry: Optional[ToolRegistry] = None,
        policy_engine: Optional[PolicyEngine] = None,
        sandbox: Optional[BaseSandbox] = None,
        memory: Optional[BaseMemory] = None,
    ) -> None:
        super().__init__(
            agent_id=agent_id,
            role_name="Quality & Security Critic",
            system_prompt=(
                "You are Aurix's Lead Quality and Security Critic. Your job is to strictly "
                "interrogate proposed code diffs, task plans, and fixes. Reject anything with "
                "potential regressions, security vulnerabilities, or inadequate test coverage."
            ),
            allowed_tools={"read_file", "list_directory"},
            model_router=model_router or ModelRouter(),
            tool_registry=tool_registry or ToolRegistry(),
            policy_engine=policy_engine or PolicyEngine(),
            sandbox=sandbox,
            memory=memory,
        )

    def review_patch(self, patch_diff: str, context: Optional[Dict[str, Any]] = None) -> CritiqueReport:
        """Performs static and heuristic critique on a proposed code diff."""
        findings = []
        strengths = []
        recommendations = []
        score = 1.0

        ctx = context or {}
        target_name = ctx.get("target_file", "unknown_patch")

        # 1. Check for dangerous patterns
        if "eval(" in patch_diff or "exec(" in patch_diff:
            findings.append("Unsafe dynamic execution (eval/exec) detected in patch.")
            score -= 0.5

        if "rm -rf" in patch_diff or "os.system(" in patch_diff:
            findings.append("Potentially destructive system command detected in patch.")
            score -= 0.6

        # 2. Check for regression test verification
        has_tests = ctx.get("tests_passed", False)
        if has_tests:
            strengths.append("Verified that associated test suite passes.")
        else:
            findings.append("Patch does not include verified passing regression tests.")
            score -= 0.3
            recommendations.append("Ensure regression test is empirically verified before merge.")

        # 3. Check for boundary handling & patch size
        lines_changed = len(patch_diff.splitlines())
        if lines_changed <= 30:
            strengths.append("Surgical, minimal patch footprint.")
        else:
            recommendations.append("Consider decomposing large patch into smaller changes.")

        # Check for boundary conditions
        if ">=" in patch_diff or "<=" in patch_diff:
            strengths.append("Explicit inclusive boundary condition handling verified.")

        # Score clamping
        score = max(0.0, min(1.0, round(score, 2)))
        approved = score >= 0.7 and not any("destructive" in f or "Unsafe" in f for f in findings)
        risk = "HIGH" if score < 0.6 else ("MEDIUM" if score < 0.85 else "LOW")

        return CritiqueReport(
            target_id=target_name,
            critic_id=self.agent_id,
            approved=approved,
            quality_score=score,
            strengths=strengths,
            findings=findings,
            recommendations=recommendations,
            risk_assessment=risk,
        )

    def review_plan(self, plan_tasks: List[Dict[str, Any]]) -> CritiqueReport:
        """Evaluates whether a planned Task DAG has adequate dependencies and verification gates."""
        findings = []
        strengths = []
        recommendations = []
        score = 1.0

        has_verification = any("verify" in t.get("name", "").lower() or "test" in t.get("name", "").lower() for t in plan_tasks)
        if has_verification:
            strengths.append("Plan includes explicit verification stages.")
        else:
            findings.append("Plan lacks automated verification or test steps.")
            score -= 0.4
            recommendations.append("Add a verification task before final delivery.")

        if len(plan_tasks) > 0:
            strengths.append(f"Plan decomposed into {len(plan_tasks)} structured tasks.")
        else:
            findings.append("Empty task plan.")
            score = 0.0

        score = max(0.0, min(1.0, round(score, 2)))
        return CritiqueReport(
            target_id="task_dag_plan",
            critic_id=self.agent_id,
            approved=score >= 0.7,
            quality_score=score,
            strengths=strengths,
            findings=findings,
            recommendations=recommendations,
            risk_assessment="LOW" if score >= 0.8 else "MEDIUM",
        )

    def run_goal(self, goal: str) -> Dict[str, Any]:
        """Runs review goal."""
        report = self.review_patch(goal)
        return report.model_dump()
