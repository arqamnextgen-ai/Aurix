"""AURIX AGI Evaluation & Readiness Gates Subsystem (Milestone 39).

Provides multi-domain standardized benchmark batteries, autonomous zero-shot
transfer learning evaluation, catastrophic forgetting auditing, and formal
cryptographically authenticated AGI readiness gating.
"""

from aurix.agieval.benchmark_suite import (
    AGIBenchmarkSuite,
    EvaluationDomain,
    BenchmarkTaskSpec,
    BenchmarkResult,
)
from aurix.agieval.transfer_evaluator import (
    ZeroShotTransferEvaluator,
    TransferDomainPair,
    TransferEvaluationMetric,
)
from aurix.agieval.readiness_gate import (
    AGIReadinessGate,
    ReadinessGateVerdict,
    ReadinessCriteria,
    ReadinessCertification,
)

__all__ = [
    "AGIBenchmarkSuite",
    "EvaluationDomain",
    "BenchmarkTaskSpec",
    "BenchmarkResult",
    "ZeroShotTransferEvaluator",
    "TransferDomainPair",
    "TransferEvaluationMetric",
    "AGIReadinessGate",
    "ReadinessGateVerdict",
    "ReadinessCriteria",
    "ReadinessCertification",
]
