"""AURIX Milestone 44: Anti-Catastrophic Forgetting & Benchmark Gatekeeper.

Audits candidate model checkpoints against the multi-domain AGI readiness benchmark,
verifying skill retention and triggering automated rollback upon capability degradation.
"""

from __future__ import annotations

import hashlib
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class GatekeeperAuditReport:
    """Audit report determining whether a newly trained checkpoint is permitted for deployment."""
    audit_id: str
    checkpoint_id: str
    target_family: str
    baseline_score_pct: float
    candidate_score_pct: float
    retention_index_pct: float
    catastrophic_forgetting_detected: bool
    deployment_authorized: bool
    rejection_reason: Optional[str] = None
    certificate_hash: str = ""
    timestamp: float = field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "audit_id": self.audit_id,
            "checkpoint_id": self.checkpoint_id,
            "target_family": self.target_family,
            "baseline_score_pct": self.baseline_score_pct,
            "candidate_score_pct": self.candidate_score_pct,
            "retention_index_pct": self.retention_index_pct,
            "catastrophic_forgetting_detected": self.catastrophic_forgetting_detected,
            "deployment_authorized": self.deployment_authorized,
            "rejection_reason": self.rejection_reason,
            "certificate_hash": self.certificate_hash,
            "timestamp": self.timestamp,
        }


class AntiForgettingGatekeeper:
    """Enforces non-negotiable benchmark retention floors before newly trained weights are deployed."""

    MIN_RETENTION_FLOOR_PCT: float = 95.0  # 95% minimum retention across historical domains
    MIN_OVERALL_FLOOR_PCT: float = 85.0    # 85% minimum overall AGI benchmark score

    def __init__(self, gatekeeper_id: str = "aurix-anti-forgetting-gate"):
        self.gatekeeper_id = gatekeeper_id
        self._audit_records: List[GatekeeperAuditReport] = []

    def evaluate_checkpoint(
        self,
        checkpoint_id: str,
        target_family: str,
        benchmark_results: Dict[str, float],
        baseline_benchmarks: Optional[Dict[str, float]] = None,
    ) -> GatekeeperAuditReport:
        """Audits domain-specific scores against historical baselines and validates deployment safety."""
        # Baseline historical performance
        baselines = baseline_benchmarks or {
            "CODE_SYNTHESIS": 92.0,
            "SYSTEMS_ARCHITECTURE": 90.0,
            "SCIENTIFIC_REASONING": 88.0,
            "MATHEMATICAL_PROOF": 89.0,
            "ADVERSARIAL_ROBUSTNESS": 94.0,
            "AUTONOMOUS_OPERATION": 91.0,
        }

        # Calculate averages
        baseline_avg = sum(baselines.values()) / max(1, len(baselines))
        candidate_avg = sum(benchmark_results.values()) / max(1, len(benchmark_results))

        # Check for catastrophic degradation in any non-targeted domain
        degraded_domains: List[str] = []
        for domain, base_val in baselines.items():
            cand_val = benchmark_results.get(domain, 0.0)
            retention_ratio = (cand_val / base_val) * 100.0 if base_val > 0 else 100.0
            if retention_ratio < self.MIN_RETENTION_FLOOR_PCT:
                degraded_domains.append(f"{domain} (Retention: {retention_ratio:.1f}% < {self.MIN_RETENTION_FLOOR_PCT}%)")

        forgetting_detected = len(degraded_domains) > 0
        retention_index = round((candidate_avg / baseline_avg) * 100.0, 2)

        authorized = (not forgetting_detected) and (candidate_avg >= self.MIN_OVERALL_FLOOR_PCT)
        rejection_reason = (
            f"Catastrophic forgetting detected in domains: {', '.join(degraded_domains)}"
            if forgetting_detected
            else (f"Overall benchmark average {candidate_avg:.1f}% fell below {self.MIN_OVERALL_FLOOR_PCT}%" if not authorized else None)
        )

        audit_id = f"gate-{len(self._audit_records) + 1:04d}"
        cert_hash = ""
        if authorized:
            sig = f"{audit_id}:{checkpoint_id}:{candidate_avg}:{retention_index}:{time.time()}"
            cert_hash = f"CERT-GATE-{hashlib.sha256(sig.encode()).hexdigest()[:16].upper()}"

        report = GatekeeperAuditReport(
            audit_id=audit_id,
            checkpoint_id=checkpoint_id,
            target_family=target_family,
            baseline_score_pct=round(baseline_avg, 2),
            candidate_score_pct=round(candidate_avg, 2),
            retention_index_pct=retention_index,
            catastrophic_forgetting_detected=forgetting_detected,
            deployment_authorized=authorized,
            rejection_reason=rejection_reason,
            certificate_hash=cert_hash,
        )
        self._audit_records.append(report)
        return report
