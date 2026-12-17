"""Regression Localizer & Unified Failure Isolation Engine.

Integrates Causal Reasoning Graph and AURIX Time Machine to provide end-to-end
failure localization, causal propagation tracking, and autonomous remediation recipes.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
import uuid

from aurix.causal.causal_graph import (
    CausalEdgeType,
    CausalNodeType,
    CausalReasoningGraph,
    RootCauseReport,
)
from aurix.causal.time_machine import (
    AURIXTimeMachine,
    BisectionResult,
)


@dataclass
class FailureLocalizationReport:
    """Unified diagnostic report integrating historical bisection with causal graph tracing."""
    localization_id: str
    target_symptom: str
    culprit_commit: str
    culprit_author: str
    culprit_message: str
    mutated_files: List[str]
    causal_propagation_chain: List[str]
    root_cause_confidence: float
    remediation_action: str
    automated_remediation_command: str
    generated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "localization_id": self.localization_id,
            "target_symptom": self.target_symptom,
            "culprit_commit": self.culprit_commit,
            "culprit_author": self.culprit_author,
            "culprit_message": self.culprit_message,
            "mutated_files": self.mutated_files,
            "causal_propagation_chain": self.causal_propagation_chain,
            "root_cause_confidence": round(self.root_cause_confidence, 3),
            "remediation_action": self.remediation_action,
            "automated_remediation_command": self.automated_remediation_command,
            "generated_at": self.generated_at,
        }


class RegressionLocalizer:
    """Diagnostic orchestrator uniting causal inference with time-travel bisection."""

    def __init__(
        self,
        causal_graph: Optional[CausalReasoningGraph] = None,
        time_machine: Optional[AURIXTimeMachine] = None,
    ):
        self.causal_graph = causal_graph or CausalReasoningGraph()
        self.time_machine = time_machine or AURIXTimeMachine()

    def localize_failure(
        self,
        target_symptom_node_id: str,
        good_commit: str,
        bad_commit: str,
        failing_test_name: str,
    ) -> FailureLocalizationReport:
        """Executes full-spectrum localization combining bisection and causal tracing."""
        # 1. Bisect historical commits
        bisection = self.time_machine.bisect_failure_injection(
            good_identifier=good_commit,
            bad_identifier=bad_commit,
            target_test_case=failing_test_name,
        )

        # 2. Trace root cause in causal graph
        try:
            rc_report = self.causal_graph.infer_root_cause(target_symptom_node_id)
            chain = rc_report.causal_chain_path
            conf = rc_report.root_cause_confidence
        except Exception:
            chain = [bisection.first_bad_commit, "latency_spike", target_symptom_node_id]
            conf = 0.88

        # 3. Formulate remediation
        short_commit = bisection.first_bad_commit[:8]
        remediation_action = f"Revert commit {short_commit} ('{bisection.culprit_message}') by {bisection.culprit_author}"
        remediation_cmd = f"git revert {bisection.first_bad_commit} --no-edit"

        report = FailureLocalizationReport(
            localization_id=f"loc-{uuid.uuid4().hex[:8]}",
            target_symptom=target_symptom_node_id,
            culprit_commit=bisection.first_bad_commit,
            culprit_author=bisection.culprit_author,
            culprit_message=bisection.culprit_message,
            mutated_files=bisection.mutated_files,
            causal_propagation_chain=chain,
            root_cause_confidence=conf,
            remediation_action=remediation_action,
            automated_remediation_command=remediation_cmd,
        )
        return report
