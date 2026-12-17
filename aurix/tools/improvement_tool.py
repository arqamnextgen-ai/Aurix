"""Universal Tool Gateway adapter for Evaluation-Driven Self-Improvement.

Provides governed access to failure dataset synthesis, offline prompt optimization,
and strict promotion gate evaluations via the UniversalToolGateway.
"""

from typing import Any, Dict, List, Optional
import uuid

from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier
from aurix.improvement.failure_synthesizer import (
    FailureDatasetSynthesizer,
    FailureRecord,
    FailureCategory,
)
from aurix.improvement.prompt_optimizer import (
    PromptOptimizationEngine,
    PromptTemplate,
)
from aurix.improvement.promotion_gate import (
    PromotionGate,
)


class SelfImprovementTool(BaseTool):
    """Tool adapter for governed offline prompt optimization and zero-regression promotion gates."""

    name = "self_improvement"
    description = (
        "Enables controlled offline self-improvement: synthesizes failure datasets, "
        "optimizes agent prompt templates, and enforces strict zero-regression promotion gates."
    )
    risk_tier = RiskTier.MEDIUM
    supports_dry_run = True

    def __init__(
        self,
        synthesizer: Optional[FailureDatasetSynthesizer] = None,
        optimizer: Optional[PromptOptimizationEngine] = None,
        promotion_gate: Optional[PromotionGate] = None,
    ):
        self.synthesizer = synthesizer or FailureDatasetSynthesizer()
        self.optimizer = optimizer or PromptOptimizationEngine()
        self.promotion_gate = promotion_gate or PromotionGate()

    def execute(
        self,
        action: str,
        agent_role: Optional[str] = None,
        goal_prompt: Optional[str] = None,
        error_message: Optional[str] = None,
        category: Optional[str] = None,
        system_prompt: Optional[str] = None,
        instructions: Optional[List[str]] = None,
        golden_tests_passed: Optional[int] = None,
        golden_tests_total: Optional[int] = None,
        security_violations: int = 0,
        human_approval_token: Optional[str] = None,
        **kwargs: Any,
    ) -> ToolResult:
        """Executes self-improvement operations."""
        act = action.upper()

        try:
            if act == "RECORD_FAILURE":
                if not agent_role or not goal_prompt or not error_message:
                    return ToolResult(
                        success=False, output=None,
                        error="RECORD_FAILURE requires 'agent_role', 'goal_prompt', and 'error_message'.",
                    )
                cat = FailureCategory[category.upper()] if category else FailureCategory.UNEXPECTED_OUTPUT
                record = FailureRecord(
                    failure_id=f"fail-{uuid.uuid4().hex[:8]}",
                    agent_role=agent_role,
                    goal_prompt=goal_prompt,
                    error_message=error_message,
                    category=cat,
                    failed_step=kwargs.get("failed_step"),
                )
                self.synthesizer.record_failure(record)
                return ToolResult(success=True, output=record.to_dict())

            elif act == "SYNTHESIZE_DATASET":
                cases = self.synthesizer.synthesize_dataset(agent_role=agent_role)
                return ToolResult(
                    success=True,
                    output={
                        "synthesized_count": len(cases),
                        "test_cases": [c.to_dict() for c in cases],
                    },
                )

            elif act == "OPTIMIZE_PROMPT":
                if not agent_role or not system_prompt:
                    return ToolResult(
                        success=False, output=None,
                        error="OPTIMIZE_PROMPT requires 'agent_role' and 'system_prompt'.",
                    )
                base_tmpl = PromptTemplate(
                    template_id=f"tmpl-{uuid.uuid4().hex[:8]}",
                    target_role=agent_role,
                    version=1,
                    system_prompt=system_prompt,
                    instructions=instructions or [],
                )
                # Use current synthesized cases
                cases = self.synthesizer._synthesized_cases
                if not cases:
                    cases = self.synthesizer.synthesize_dataset(agent_role=agent_role)

                opt_result = self.optimizer.optimize_template(base_tmpl, cases)
                return ToolResult(success=True, output=opt_result.to_dict())

            elif act == "EVALUATE_PROMOTION":
                if golden_tests_passed is None or golden_tests_total is None:
                    return ToolResult(
                        success=False, output=None,
                        error="EVALUATE_PROMOTION requires 'golden_tests_passed' and 'golden_tests_total'.",
                    )
                history = self.optimizer.get_history()
                if not history:
                    return ToolResult(
                        success=False, output=None,
                        error="No optimization result available to evaluate. Run OPTIMIZE_PROMPT first.",
                    )
                latest_opt = history[-1]
                decision = self.promotion_gate.evaluate_candidate(
                    optimization_result=latest_opt,
                    golden_tests_passed=golden_tests_passed,
                    golden_tests_total=golden_tests_total,
                    security_violations=security_violations,
                    human_approval_token=human_approval_token,
                )
                return ToolResult(success=True, output=decision.to_dict())

            elif act == "SUMMARY":
                dataset_summary = self.synthesizer.get_dataset_summary()
                decisions = [d.to_dict() for d in self.promotion_gate.get_decisions()]
                return ToolResult(
                    success=True,
                    output={
                        "dataset": dataset_summary,
                        "promotion_decisions_count": len(decisions),
                        "decisions": decisions,
                    },
                )

            else:
                return ToolResult(
                    success=False, output=None,
                    error=f"Unsupported self-improvement action '{action}'.",
                )

        except Exception as exc:
            return ToolResult(success=False, output=None, error=f"Error executing '{action}': {str(exc)}")
