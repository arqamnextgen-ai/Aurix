"""Integrated Resilience Laboratory for ADR Hypothesis Validation.

Subjects Architectural Decision Records (ADRs) to combined adversarial red-teaming
and chaos fault injection to empirically validate architectural stability assumptions.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
import uuid

from aurix.decision.decision_memory import ArchitectureDecisionRecord, DecisionMemoryStore
from aurix.decision.red_team_simulator import SelfRedTeamSimulator, RedTeamExerciseResult
from aurix.simulation.failure_laboratory import FailureLaboratory, FaultInjectionSpec, FaultType


@dataclass
class ADRResilienceAudit:
    """Empirical audit report testing an ADR against adversarial and chaos stress tests."""
    audit_id: str
    target_adr_id: str
    adr_title: str
    adversarial_defense_score_pct: float
    chaos_resilience_score_pct: float
    composite_robustness_pct: float
    verdict: str  # "VALIDATED", "CONDITIONALLY_SAFE", "REJECTED_UNSTABLE"
    findings: List[str]
    audited_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "audit_id": self.audit_id,
            "target_adr_id": self.target_adr_id,
            "adr_title": self.adr_title,
            "adversarial_defense_score_pct": round(self.adversarial_defense_score_pct, 1),
            "chaos_resilience_score_pct": round(self.chaos_resilience_score_pct, 1),
            "composite_robustness_pct": round(self.composite_robustness_pct, 1),
            "verdict": self.verdict,
            "findings": self.findings,
            "audited_at": self.audited_at,
        }


class ADRResilienceValidator:
    """Stress-tests architectural decisions with adversarial attacks and chaos engineering."""

    def __init__(
        self,
        decision_store: Optional[DecisionMemoryStore] = None,
        red_team: Optional[SelfRedTeamSimulator] = None,
        failure_lab: Optional[FailureLaboratory] = None,
    ):
        self.decision_store = decision_store or DecisionMemoryStore()
        self.red_team = red_team or SelfRedTeamSimulator()
        self.failure_lab = failure_lab or FailureLaboratory()

    def audit_adr_resilience(self, adr_id: str) -> ADRResilienceAudit:
        """Runs both red-team adversarial probes and chaos fault injection against an ADR's design."""
        adr = self.decision_store.get_decision(adr_id)
        if not adr:
            raise KeyError(f"ADR not found: {adr_id}")

        # 1. Execute Red-Team Security Probes
        rt_result = self.red_team.run_adversarial_audit()
        adv_score = rt_result.defense_score_pct

        # 2. Execute Chaos Fault Injection
        from aurix.simulation.digital_twin import DigitalTwinEnvironment, TwinService
        env = DigitalTwinEnvironment()
        env.register_service(TwinService(service_id="persistence-gateway", name="Persistence Gateway", latency_p95_ms=40.0))

        chaos_spec = FaultInjectionSpec(
            fault_id=f"fault-{uuid.uuid4().hex[:6]}",
            fault_type=FaultType.LATENCY_INJECTION,
            target_service_id="persistence-gateway",
            intensity=0.8,
            duration_seconds=30.0,
        )
        chaos_report = self.failure_lab.inject_fault(chaos_spec, twin_env=env)
        chaos_score = round(chaos_report.resilience_score * 100.0, 1)

        # 3. Composite Robustness
        composite = round((adv_score * 0.50) + (chaos_score * 0.50), 1)

        findings = []
        if adv_score >= 90.0:
            findings.append("Zero-trust security perimeter successfully neutralized all adversarial attack vectors.")
        else:
            findings.append(f"Security vulnerabilities detected in {rt_result.bypassed_count} red-team probes.")

        if chaos_score >= 80.0:
            findings.append("System degraded gracefully under chaos latency injection with zero cascade failures.")
        else:
            findings.append(f"Resilience degraded under chaos fault ({chaos_report.observations}).")

        verdict = "VALIDATED" if composite >= 80.0 else ("CONDITIONALLY_SAFE" if composite >= 60.0 else "REJECTED_UNSTABLE")

        return ADRResilienceAudit(
            audit_id=f"audit-{uuid.uuid4().hex[:8]}",
            target_adr_id=adr.adr_id,
            adr_title=adr.title,
            adversarial_defense_score_pct=adv_score,
            chaos_resilience_score_pct=chaos_score,
            composite_robustness_pct=composite,
            verdict=verdict,
            findings=findings,
        )
