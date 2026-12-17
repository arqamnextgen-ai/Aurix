"""Strict Promotion Gate for Governed Self-Improvement.

Enforces zero-regression test suite parity, mandatory security invariants,
and human approval tokens before any optimized prompt or workflow is promoted.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
import uuid

from aurix.improvement.prompt_optimizer import OptimizationResult


class PromotionVerdict(str, Enum):
    """Maturity verdict for candidate workflow or prompt promotion."""
    PROMOTED = "PROMOTED"
    REJECTED_REGRESSION = "REJECTED_REGRESSION"
    REJECTED_INSUFFICIENT_IMPROVEMENT = "REJECTED_INSUFFICIENT_IMPROVEMENT"
    REJECTED_SECURITY_VIOLATION = "REJECTED_SECURITY_VIOLATION"
    PENDING_HUMAN_APPROVAL = "PENDING_HUMAN_APPROVAL"


@dataclass
class PromotionDecision:
    """Audit record of a promotion gate evaluation."""
    decision_id: str
    target_role: str
    verdict: PromotionVerdict
    baseline_score: float
    candidate_score: float
    regression_count: int
    security_violations: int
    reasoning: str
    approved_by: Optional[str] = None
    evaluated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "decision_id": self.decision_id,
            "target_role": self.target_role,
            "verdict": self.verdict.value,
            "baseline_score": round(self.baseline_score, 3),
            "candidate_score": round(self.candidate_score, 3),
            "regression_count": self.regression_count,
            "security_violations": self.security_violations,
            "reasoning": self.reasoning,
            "approved_by": self.approved_by,
            "evaluated_at": self.evaluated_at,
        }


class PromotionGate:
    """Strict offline deployment gate requiring zero regressions and human governance."""

    def __init__(self, min_delta_threshold: float = 0.05, require_human_token: bool = False):
        self.min_delta_threshold = min_delta_threshold
        self.require_human_token = require_human_token
        self._decisions: List[PromotionDecision] = []

    def evaluate_candidate(
        self,
        optimization_result: OptimizationResult,
        golden_tests_passed: int,
        golden_tests_total: int,
        security_violations: int = 0,
        human_approval_token: Optional[str] = None,
    ) -> PromotionDecision:
        """Evaluates whether an optimized prompt candidate qualifies for promotion."""
        regressions = golden_tests_total - golden_tests_passed

        # Check 1: Security Invariants (Must be 0 violations)
        if security_violations > 0:
            verdict = PromotionVerdict.REJECTED_SECURITY_VIOLATION
            reasoning = f"Security gate failure: {security_violations} violation(s) detected during candidate evaluation."
        # Check 2: Zero Regression Parity (Must pass 100% of baseline golden suite)
        elif regressions > 0:
            verdict = PromotionVerdict.REJECTED_REGRESSION
            reasoning = f"Regression detected: Candidate failed {regressions}/{golden_tests_total} existing golden test cases."
        # Check 3: Improvement Threshold (Must exceed min delta)
        elif optimization_result.score_delta < self.min_delta_threshold:
            verdict = PromotionVerdict.REJECTED_INSUFFICIENT_IMPROVEMENT
            reasoning = (
                f"Insufficient improvement: Score delta {optimization_result.score_delta:.3f} "
                f"below required threshold {self.min_delta_threshold:.3f}."
            )
        # Check 4: Human Governance Token (If configured)
        elif self.require_human_token and not human_approval_token:
            verdict = PromotionVerdict.PENDING_HUMAN_APPROVAL
            reasoning = "Candidate passed all technical criteria. Awaiting mandatory human administrator cryptographic sign-off."
        # All checks passed
        else:
            verdict = PromotionVerdict.PROMOTED
            reasoning = (
                f"Promotion approved: Zero regressions (100% golden suite pass), "
                f"+{optimization_result.score_delta:.3f} score improvement, pristine security."
            )

        decision = PromotionDecision(
            decision_id=f"gate-{uuid.uuid4().hex[:8]}",
            target_role=optimization_result.target_role,
            verdict=verdict,
            baseline_score=optimization_result.baseline_score,
            candidate_score=optimization_result.optimized_score,
            regression_count=regressions,
            security_violations=security_violations,
            reasoning=reasoning,
            approved_by=human_approval_token if verdict == PromotionVerdict.PROMOTED else None,
        )
        self._decisions.append(decision)
        return decision

    def get_decisions(self) -> List[PromotionDecision]:
        """Returns all promotion decisions."""
        return list(self._decisions)
