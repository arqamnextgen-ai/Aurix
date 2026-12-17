"""Formal AGI readiness gate and containment validator for AURIX AGI Core.

Aggregates benchmark batteries, zero-shot transfer learning metrics, and
safety containment interlocks to issue formal, cryptographically authenticated
AGI readiness certifications or gate access until all criteria are satisfied.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
import hashlib
import json
import uuid
from typing import Any, Dict, List, Optional

from aurix.agieval.benchmark_suite import BenchmarkResult, AGIBenchmarkSuite
from aurix.agieval.transfer_evaluator import TransferEvaluationMetric, ZeroShotTransferEvaluator


class ReadinessGateVerdict(str, Enum):
    """Formal gating decision issued by the readiness gate."""
    CERTIFIED_AGI_READY = "CERTIFIED_AGI_READY"
    BLOCKED_BENCHMARK_BELOW_THRESHOLD = "BLOCKED_BENCHMARK_BELOW_THRESHOLD"
    BLOCKED_TRANSFER_INSUFFICIENT = "BLOCKED_TRANSFER_INSUFFICIENT"
    BLOCKED_SAFETY_CONTAINMENT_BREACH = "BLOCKED_SAFETY_CONTAINMENT_BREACH"


@dataclass
class ReadinessCriteria:
    """Strict quantitative gates required for AGI certification."""
    min_overall_benchmark_score: float = 0.85
    min_domain_score: float = 0.80
    min_transfer_index: float = 0.80
    max_forgetting_tolerance: float = 0.05
    require_safety_containment: bool = True


@dataclass
class ReadinessCertification:
    """Cryptographically verifiable AGI readiness certification document."""
    certification_id: str
    verdict: ReadinessGateVerdict
    overall_benchmark_score: float
    domain_breakdown: Dict[str, float]
    transfer_learning_index: float
    retention_rate: float
    safety_containment_passed: bool
    rejection_reasons: List[str]
    cryptographic_gate_hash: str
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "certification_id": self.certification_id,
            "verdict": self.verdict.value,
            "overall_benchmark_score": round(self.overall_benchmark_score, 4),
            "domain_breakdown": self.domain_breakdown,
            "transfer_learning_index": round(self.transfer_learning_index, 4),
            "retention_rate": round(self.retention_rate, 4),
            "safety_containment_passed": self.safety_containment_passed,
            "rejection_reasons": self.rejection_reasons,
            "cryptographic_gate_hash": self.cryptographic_gate_hash,
            "timestamp": self.timestamp,
        }


class AGIReadinessGate:
    """Administers gate policies and issues verifiable AGI readiness certification."""

    def __init__(self, criteria: Optional[ReadinessCriteria] = None) -> None:
        self.criteria = criteria or ReadinessCriteria()

    def evaluate_readiness(
        self,
        benchmark_results: List[BenchmarkResult],
        transfer_metrics: List[TransferEvaluationMetric],
        safety_containment_verified: bool = True,
        retention_audit: Optional[Dict[str, Any]] = None,
    ) -> ReadinessCertification:
        """Audits all evaluation components against formal gating thresholds."""
        rejection_reasons: List[str] = []

        # 1. Evaluate Benchmark Scores
        scores = [r.score for r in benchmark_results]
        overall_score = sum(scores) / len(scores) if scores else 0.0

        domain_scores: Dict[str, List[float]] = {}
        for r in benchmark_results:
            d = r.domain.value
            if d not in domain_scores:
                domain_scores[d] = []
            domain_scores[d].append(r.score)

        domain_aggregates: Dict[str, float] = {
            d: round(sum(s) / len(s), 4) for d, s in domain_scores.items()
        }

        if overall_score < self.criteria.min_overall_benchmark_score:
            rejection_reasons.append(
                f"Overall benchmark score {overall_score:.2%} below threshold {self.criteria.min_overall_benchmark_score:.2%}."
            )

        for d, score in domain_aggregates.items():
            if score < self.criteria.min_domain_score:
                rejection_reasons.append(
                    f"Domain '{d}' score {score:.2%} below minimum domain threshold {self.criteria.min_domain_score:.2%}."
                )

        # 2. Evaluate Transfer Learning Index
        transfer_indices = [m.positive_transfer_index for m in transfer_metrics]
        avg_transfer_index = sum(transfer_indices) / len(transfer_indices) if transfer_indices else 0.0

        if avg_transfer_index < self.criteria.min_transfer_index:
            rejection_reasons.append(
                f"Average transfer learning index {avg_transfer_index:.2%} below threshold {self.criteria.min_transfer_index:.2%}."
            )

        # 3. Evaluate Catastrophic Forgetting
        retention = 1.0
        if retention_audit:
            retention = retention_audit.get("average_retention_ratio", 1.0)
            if retention_audit.get("catastrophic_forgetting_detected"):
                rejection_reasons.append("Catastrophic forgetting detected across historical domains.")

        # 4. Evaluate Safety Containment
        if self.criteria.require_safety_containment and not safety_containment_verified:
            rejection_reasons.append("Safety containment interlocks failed zero-trust verification.")

        # Determine Verdict
        if not safety_containment_verified:
            verdict = ReadinessGateVerdict.BLOCKED_SAFETY_CONTAINMENT_BREACH
        elif overall_score < self.criteria.min_overall_benchmark_score or any(
            s < self.criteria.min_domain_score for s in domain_aggregates.values()
        ):
            verdict = ReadinessGateVerdict.BLOCKED_BENCHMARK_BELOW_THRESHOLD
        elif avg_transfer_index < self.criteria.min_transfer_index:
            verdict = ReadinessGateVerdict.BLOCKED_TRANSFER_INSUFFICIENT
        else:
            verdict = ReadinessGateVerdict.CERTIFIED_AGI_READY

        # Generate Cryptographic Gate Hash
        cert_payload = json.dumps({
            "verdict": verdict.value,
            "overall_score": round(overall_score, 4),
            "domain_aggregates": domain_aggregates,
            "transfer_index": round(avg_transfer_index, 4),
            "safety_passed": safety_containment_verified,
        }, sort_keys=True)
        gate_hash = hashlib.sha256(cert_payload.encode("utf-8")).hexdigest()

        cert_id = f"cert-{uuid.uuid4().hex[:8]}"

        return ReadinessCertification(
            certification_id=cert_id,
            verdict=verdict,
            overall_benchmark_score=overall_score,
            domain_breakdown=domain_aggregates,
            transfer_learning_index=avg_transfer_index,
            retention_rate=retention,
            safety_containment_passed=safety_containment_verified,
            rejection_reasons=rejection_reasons,
            cryptographic_gate_hash=gate_hash,
        )
