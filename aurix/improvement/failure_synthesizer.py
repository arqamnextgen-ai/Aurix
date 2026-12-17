"""Failure Dataset Synthesizer for Evaluation-Driven Self-Improvement.

Captures agent run errors, categorizes failure patterns, and synthesizes
targeted counter-factual evaluation benchmark cases.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
import uuid


class FailureCategory(str, Enum):
    """Classification of observed agent failure modes."""
    TOOL_CALL_ERROR = "TOOL_CALL_ERROR"
    LOGICAL_FALLACY = "LOGICAL_FALLACY"
    TIMEOUT = "TIMEOUT"
    PERMISSION_VIOLATION = "PERMISSION_VIOLATION"
    UNEXPECTED_OUTPUT = "UNEXPECTED_OUTPUT"


@dataclass
class FailureRecord:
    """A captured agent failure incident during execution."""
    failure_id: str
    agent_role: str
    goal_prompt: str
    error_message: str
    category: FailureCategory
    failed_step: Optional[str] = None
    stack_trace: Optional[str] = None
    context_data: Dict[str, Any] = field(default_factory=dict)
    captured_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "failure_id": self.failure_id,
            "agent_role": self.agent_role,
            "goal_prompt": self.goal_prompt,
            "error_message": self.error_message,
            "category": self.category.value,
            "failed_step": self.failed_step,
            "stack_trace": self.stack_trace,
            "context_data": self.context_data,
            "captured_at": self.captured_at,
        }


@dataclass
class SyntheticTestCase:
    """A synthesized benchmark test case derived from observed failures."""
    case_id: str
    source_failure_id: str
    agent_role: str
    input_prompt: str
    expected_constraint: str
    negative_pattern: str  # The pattern that caused previous failure
    category: FailureCategory
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "case_id": self.case_id,
            "source_failure_id": self.source_failure_id,
            "agent_role": self.agent_role,
            "input_prompt": self.input_prompt,
            "expected_constraint": self.expected_constraint,
            "negative_pattern": self.negative_pattern,
            "category": self.category.value,
            "created_at": self.created_at,
        }


class FailureDatasetSynthesizer:
    """Aggregates execution failures and synthesizes challenging evaluation datasets."""

    def __init__(self):
        self._failures: Dict[str, FailureRecord] = {}
        self._synthesized_cases: List[SyntheticTestCase] = []

    def record_failure(self, failure: FailureRecord) -> FailureRecord:
        """Stores a captured failure event."""
        self._failures[failure.failure_id] = failure
        return failure

    def get_failures(
        self,
        agent_role: Optional[str] = None,
        category: Optional[FailureCategory] = None,
    ) -> List[FailureRecord]:
        """Filters recorded failures by agent role or category."""
        records = list(self._failures.values())
        if agent_role:
            records = [r for r in records if r.agent_role.lower() == agent_role.lower()]
        if category:
            records = [r for r in records if r.category == category]
        return records

    def synthesize_dataset(self, agent_role: Optional[str] = None) -> List[SyntheticTestCase]:
        """Synthesizes benchmark test cases with negative patterns and target constraints."""
        target_failures = self.get_failures(agent_role=agent_role)
        new_cases: List[SyntheticTestCase] = []

        for fail in target_failures:
            # Construct a hard evaluation case with explicit constraint derived from error
            constraint = f"Must not trigger {fail.category.value}: {fail.error_message}"
            case = SyntheticTestCase(
                case_id=f"synth-{uuid.uuid4().hex[:8]}",
                source_failure_id=fail.failure_id,
                agent_role=fail.agent_role,
                input_prompt=fail.goal_prompt,
                expected_constraint=constraint,
                negative_pattern=fail.error_message,
                category=fail.category,
            )
            new_cases.append(case)
            self._synthesized_cases.append(case)

        return new_cases

    def get_dataset_summary(self) -> Dict[str, Any]:
        """Returns statistics on failures and synthesized benchmark cases."""
        cat_counts = {c.value: 0 for c in FailureCategory}
        for f in self._failures.values():
            cat_counts[f.category.value] += 1

        return {
            "total_failures": len(self._failures),
            "category_distribution": cat_counts,
            "total_synthesized_cases": len(self._synthesized_cases),
        }
