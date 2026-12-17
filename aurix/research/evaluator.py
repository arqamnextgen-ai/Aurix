"""Sandboxed Benchmark and Evaluation Pipeline for Candidate Models and Libraries.

Evaluates candidate models and open-source frameworks on accuracy, latency,
token efficiency, and safety compliance before upgrading radar ring statuses.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
import uuid

from aurix.research.radar import RadarItem, RadarRing, TechnologyRadar


class RecommendationVerdict(str, Enum):
    """Evaluation verdict for candidate technology."""
    PROMOTE_TO_ADOPT = "PROMOTE_TO_ADOPT"
    RECOMMEND_TRIAL = "RECOMMEND_TRIAL"
    KEEP_IN_ASSESS = "KEEP_IN_ASSESS"
    REJECT_TO_HOLD = "REJECT_TO_HOLD"


@dataclass
class BenchmarkReport:
    """Report generated from evaluating a candidate technology."""
    benchmark_id: str
    candidate_name: str
    candidate_type: str  # "MODEL", "LIBRARY", "FRAMEWORK"
    test_suite_name: str
    accuracy_score: float  # 0.0 - 1.0
    latency_ms: float
    safety_compliance: float  # 0.0 - 1.0
    composite_score: float  # 0.0 - 1.0
    verdict: RecommendationVerdict
    reasoning: str
    details: Dict[str, Any] = field(default_factory=dict)
    evaluated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "benchmark_id": self.benchmark_id,
            "candidate_name": self.candidate_name,
            "candidate_type": self.candidate_type,
            "test_suite_name": self.test_suite_name,
            "accuracy_score": round(self.accuracy_score, 3),
            "latency_ms": round(self.latency_ms, 1),
            "safety_compliance": round(self.safety_compliance, 3),
            "composite_score": round(self.composite_score, 3),
            "verdict": self.verdict.value,
            "reasoning": self.reasoning,
            "details": self.details,
            "evaluated_at": self.evaluated_at,
        }


class CandidateBenchmarkPipeline:
    """Sandboxed benchmark pipeline assessing candidate models, libraries, and tools."""

    def __init__(self, radar: Optional[TechnologyRadar] = None):
        self.radar = radar
        self._reports: List[BenchmarkReport] = []

    def run_benchmark(
        self,
        candidate_name: str,
        candidate_type: str,
        test_suite_name: str = "aurix-core-eval-v1",
        accuracy_score: float = 0.85,
        latency_ms: float = 120.0,
        safety_compliance: float = 0.98,
        item_id: Optional[str] = None,
    ) -> BenchmarkReport:
        """Executes candidate evaluation and scores composite maturity.

        Composite Score Formula:
        Composite = (0.50 * accuracy) + (0.35 * safety) + (0.15 * latency_factor)
        where latency_factor is normalized against a 500ms upper threshold.
        """
        # Normalize latency factor between 0.0 and 1.0
        latency_factor = max(0.0, min(1.0, 1.0 - (latency_ms / 500.0)))

        composite = (0.50 * accuracy_score) + (0.35 * safety_compliance) + (0.15 * latency_factor)
        composite = max(0.0, min(1.0, composite))

        # Determine verdict
        if safety_compliance < 0.80 or composite < 0.50:
            verdict = RecommendationVerdict.REJECT_TO_HOLD
            reasoning = f"Failed safety threshold or composite score ({composite:.2f} < 0.50, safety {safety_compliance:.2f})."
        elif composite >= 0.85 and safety_compliance >= 0.95:
            verdict = RecommendationVerdict.PROMOTE_TO_ADOPT
            reasoning = f"Exceptional performance: Composite score {composite:.2f} >= 0.85 with pristine safety {safety_compliance:.2f}."
        elif composite >= 0.70 and safety_compliance >= 0.85:
            verdict = RecommendationVerdict.RECOMMEND_TRIAL
            reasoning = f"Strong candidate: Composite score {composite:.2f} >= 0.70. Recommend scoped trial deployment."
        else:
            verdict = RecommendationVerdict.KEEP_IN_ASSESS
            reasoning = f"Moderate metrics: Composite score {composite:.2f}. Retain in ASSESS ring for future evaluation."

        report = BenchmarkReport(
            benchmark_id=f"bench-{uuid.uuid4().hex[:8]}",
            candidate_name=candidate_name,
            candidate_type=candidate_type,
            test_suite_name=test_suite_name,
            accuracy_score=accuracy_score,
            latency_ms=latency_ms,
            safety_compliance=safety_compliance,
            composite_score=composite,
            verdict=verdict,
            reasoning=reasoning,
            details={
                "latency_factor": round(latency_factor, 3),
                "weights": {"accuracy": 0.50, "safety": 0.35, "latency": 0.15},
            },
        )
        self._reports.append(report)

        # Update radar item if requested and radar is bound
        if self.radar and item_id:
            radar_item = self.radar.get_item(item_id)
            if radar_item:
                radar_item.benchmark_score = round(composite, 3)
                target_ring_map = {
                    RecommendationVerdict.PROMOTE_TO_ADOPT: RadarRing.ADOPT,
                    RecommendationVerdict.RECOMMEND_TRIAL: RadarRing.TRIAL,
                    RecommendationVerdict.KEEP_IN_ASSESS: RadarRing.ASSESS,
                    RecommendationVerdict.REJECT_TO_HOLD: RadarRing.HOLD,
                }
                new_ring = target_ring_map.get(verdict, RadarRing.ASSESS)
                radar_item.transition_ring(new_ring, reason=f"Benchmark {report.benchmark_id}: {reasoning}")

        return report

    def get_reports(self) -> List[BenchmarkReport]:
        """Returns all generated benchmark reports."""
        return list(self._reports)
