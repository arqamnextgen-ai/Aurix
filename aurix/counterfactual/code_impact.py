"""Code Refactor Impact & What-If Architecture Evaluator.

Simulates the blast radius, test dependencies, build time deltas, and coupling
implications of proposed code refactoring interventions before committing edits.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
import uuid

from aurix.twin.repo_mirror import RepositoryStateMirror


class RefactorType(str, Enum):
    """Categorization of proposed codebase refactoring actions."""
    EXTRACT_MICROSERVICE = "EXTRACT_MICROSERVICE"
    REPLACE_SYNCHRONOUS_RPC = "REPLACE_SYNCHRONOUS_RPC"
    DEPRECATE_PUBLIC_API = "DEPRECATE_PUBLIC_API"
    SPLIT_MONOLITHIC_MODULE = "SPLIT_MONOLITHIC_MODULE"
    ISOLATE_DATA_ACCESS_LAYER = "ISOLATE_DATA_ACCESS_LAYER"
    CONVERT_SYNC_TO_ASYNC = "CONVERT_SYNC_TO_ASYNC"


@dataclass
class CodeRefactorProposal:
    """Specification of a hypothetical code structural modification."""
    proposal_id: str
    title: str
    refactor_type: RefactorType
    source_files: List[str]
    target_interfaces: List[str] = field(default_factory=list)
    is_breaking_change: bool = False
    parameters: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "proposal_id": self.proposal_id,
            "title": self.title,
            "refactor_type": self.refactor_type.value,
            "source_files": self.source_files,
            "target_interfaces": self.target_interfaces,
            "is_breaking_change": self.is_breaking_change,
            "parameters": self.parameters,
        }


@dataclass
class CodeImpactAssessment:
    """Projected blast radius and stability evaluation for a code refactor."""
    assessment_id: str
    proposal_id: str
    blast_radius_files: List[str]
    estimated_tests_affected: int
    build_time_delta_sec: float
    estimated_complexity_reduction_pct: float
    safe_to_proceed: bool
    recommended_action: str
    assessed_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "assessment_id": self.assessment_id,
            "proposal_id": self.proposal_id,
            "blast_radius_files": self.blast_radius_files,
            "blast_radius_count": len(self.blast_radius_files),
            "estimated_tests_affected": self.estimated_tests_affected,
            "build_time_delta_sec": round(self.build_time_delta_sec, 2),
            "estimated_complexity_reduction_pct": round(self.estimated_complexity_reduction_pct, 1),
            "safe_to_proceed": self.safe_to_proceed,
            "recommended_action": self.recommended_action,
            "assessed_at": self.assessed_at,
        }


class CodeImpactEvaluator:
    """Evaluates the hypothetical impact of codebase changes against repo models."""

    def __init__(self):
        self._assessments: Dict[str, CodeImpactAssessment] = {}

    def evaluate_proposal(
        self,
        proposal: CodeRefactorProposal,
        repo_mirror: Optional[RepositoryStateMirror] = None,
    ) -> CodeImpactAssessment:
        """Models the blast radius, test disruption, and safety rating of a proposal."""
        assessment_id = f"assess-{uuid.uuid4().hex[:8]}"
        
        # Calculate blast radius based on repo mirror or input files
        known_files = set(repo_mirror.tracked_files.keys()) if repo_mirror else set()
        blast_radius: List[str] = []

        for src in proposal.source_files:
            blast_radius.append(src)
            # Find downstream dependent simulated modules
            prefix = src.rsplit("/", 1)[0] if "/" in src else ""
            if repo_mirror:
                for kf in known_files:
                    if kf != src and prefix and kf.startswith(prefix) and kf not in blast_radius:
                        blast_radius.append(kf)

        # In case no known files matched or no mirror provided, synthesize downstream dependents
        if len(blast_radius) == len(proposal.source_files):
            for src in proposal.source_files:
                base = src.replace(".py", "")
                blast_radius.append(f"{base}_test.py")
                blast_radius.append(f"{base}_consumer.py")

        # Refactor type specific calculations
        rtype = proposal.refactor_type
        if rtype == RefactorType.EXTRACT_MICROSERVICE:
            tests_affected = len(blast_radius) * 4
            build_time_delta = +4.5  # New packaging / container step
            complexity_reduction = 28.0
            safe = not proposal.is_breaking_change
            rec = "Statically verified; recommend deploying with blue-green traffic canary."

        elif rtype == RefactorType.CONVERT_SYNC_TO_ASYNC:
            tests_affected = len(blast_radius) * 3
            build_time_delta = -0.5
            complexity_reduction = 15.0
            safe = True
            rec = "Non-blocking event loop refactor safe; verify concurrency limits."

        elif rtype == RefactorType.SPLIT_MONOLITHIC_MODULE:
            tests_affected = len(blast_radius) * 2
            build_time_delta = -1.2  # Modular compilation caching benefit
            complexity_reduction = 35.0
            safe = True
            rec = "High architectural payoff; split module along bounded context boundaries."

        elif rtype == RefactorType.DEPRECATE_PUBLIC_API:
            tests_affected = len(blast_radius) * 5
            build_time_delta = 0.0
            complexity_reduction = 10.0
            safe = not proposal.is_breaking_change
            rec = "Breaking changes detected. Maintain backward-compatible adapter shim for 1 major release."

        else:
            tests_affected = len(blast_radius) * 2
            build_time_delta = 0.5
            complexity_reduction = 12.0
            safe = not proposal.is_breaking_change
            rec = "Standard refactoring step within acceptable safety parameters."

        assessment = CodeImpactAssessment(
            assessment_id=assessment_id,
            proposal_id=proposal.proposal_id,
            blast_radius_files=blast_radius,
            estimated_tests_affected=tests_affected,
            build_time_delta_sec=build_time_delta,
            estimated_complexity_reduction_pct=complexity_reduction,
            safe_to_proceed=safe,
            recommended_action=rec,
        )

        self._assessments[assessment_id] = assessment
        return assessment

    def get_assessment(self, assessment_id: str) -> Optional[CodeImpactAssessment]:
        """Retrieves an existing assessment by ID."""
        return self._assessments.get(assessment_id)
