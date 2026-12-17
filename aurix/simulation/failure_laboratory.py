"""Failure Laboratory & Chaos Testing Engine for Pre-Execution Stress Testing.

Injects synthetic faults (network partitions, latency spikes, resource starvation,
database deadlocks) into the digital twin to stress-test system resilience.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
import uuid

from aurix.simulation.digital_twin import DigitalTwinEnvironment, ServiceHealth, TwinService


class FaultType(str, Enum):
    """Types of synthetic faults injected during chaos experiments."""
    LATENCY_INJECTION = "LATENCY_INJECTION"
    NETWORK_PARTITION = "NETWORK_PARTITION"
    RESOURCE_EXHAUSTION = "RESOURCE_EXHAUSTION"
    DATABASE_DEADLOCK = "DATABASE_DEADLOCK"
    PACKET_LOSS = "PACKET_LOSS"


@dataclass
class FaultInjectionSpec:
    """Specification of a chaos fault experiment."""
    fault_id: str
    fault_type: FaultType
    target_service_id: str
    intensity: float = 0.5  # 0.0 to 1.0
    duration_seconds: float = 30.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "fault_id": self.fault_id,
            "fault_type": self.fault_type.value,
            "target_service_id": self.target_service_id,
            "intensity": self.intensity,
            "duration_seconds": self.duration_seconds,
        }


@dataclass
class ChaosExperimentResult:
    """Outcome of a chaos fault injection experiment."""
    experiment_id: str
    fault_spec: FaultInjectionSpec
    survived: bool
    recovery_time_seconds: float
    resilience_score: float  # 0.0 to 1.0
    impacted_services: List[str]
    observations: str
    executed_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "experiment_id": self.experiment_id,
            "fault_spec": self.fault_spec.to_dict(),
            "survived": self.survived,
            "recovery_time_seconds": round(self.recovery_time_seconds, 1),
            "resilience_score": round(self.resilience_score, 2),
            "impacted_services": self.impacted_services,
            "observations": self.observations,
            "executed_at": self.executed_at,
        }


class FailureLaboratory:
    """Engine executing controlled chaos experiments on digital twins."""

    def __init__(self):
        self._results: List[ChaosExperimentResult] = []

    def inject_fault(
        self,
        fault_spec: FaultInjectionSpec,
        twin_env: DigitalTwinEnvironment,
    ) -> ChaosExperimentResult:
        """Injects a synthetic fault into a digital twin fork and measures system survivability."""
        # Work on an isolated fork
        sim_env = twin_env.fork(branch_name=f"chaos-{fault_spec.fault_id}")
        target = sim_env.get_service(fault_spec.target_service_id)

        if not target:
            res = ChaosExperimentResult(
                experiment_id=f"exp-{uuid.uuid4().hex[:8]}",
                fault_spec=fault_spec,
                survived=False,
                recovery_time_seconds=0.0,
                resilience_score=0.0,
                impacted_services=[],
                observations=f"Target service '{fault_spec.target_service_id}' does not exist.",
            )
            self._results.append(res)
            return res

        impacted: List[str] = [target.service_id]
        survived = True

        # Apply specific fault dynamics
        if fault_spec.fault_type == FaultType.LATENCY_INJECTION:
            added_ms = 200.0 * fault_spec.intensity
            target.latency_p95_ms += added_ms
            if target.latency_p95_ms > 250.0:
                target.status = ServiceHealth.DEGRADED
            survived = target.status != ServiceHealth.FAILED
            recovery_time = 5.0 * fault_spec.intensity
            resilience = max(0.2, 1.0 - (target.latency_p95_ms / 500.0))
            obs = f"Injected +{added_ms:.1f}ms latency. P95 reached {target.latency_p95_ms:.1f}ms."

        elif fault_spec.fault_type == FaultType.NETWORK_PARTITION:
            target.status = ServiceHealth.FAILED
            target.error_rate = 1.0
            survived = target.replicas > 1  # Survives if redundant replicas exist
            recovery_time = 15.0 if survived else 60.0
            resilience = 0.85 if survived else 0.25
            obs = f"Simulated network partition. Target replicas={target.replicas}, survived={survived}."

        elif fault_spec.fault_type == FaultType.RESOURCE_EXHAUSTION:
            if fault_spec.intensity >= 0.8:
                target.status = ServiceHealth.FAILED
                survived = False
                recovery_time = 45.0
                resilience = 0.3
                obs = "High intensity resource starvation triggered OOM kill."
            else:
                target.status = ServiceHealth.DEGRADED
                survived = True
                recovery_time = 12.0
                resilience = 0.75
                obs = "Moderate resource contention handled with throttling."

        elif fault_spec.fault_type == FaultType.DATABASE_DEADLOCK:
            target.status = ServiceHealth.DEGRADED
            target.error_rate += 0.15 * fault_spec.intensity
            survived = True
            recovery_time = 8.0
            resilience = 0.70
            obs = "Transient deadlocks detected; retry logic recovered gracefully."

        else:  # PACKET_LOSS
            target.error_rate += 0.05 * fault_spec.intensity
            survived = True
            recovery_time = 4.0
            resilience = 0.88
            obs = f"Injected packet loss with intensity {fault_spec.intensity}."

        # Cascade check
        for s_id, svc in sim_env.services.items():
            if target.service_id in svc.dependencies:
                impacted.append(s_id)
                if target.status == ServiceHealth.FAILED:
                    svc.status = ServiceHealth.DEGRADED
                    svc.error_rate += 0.25

        result = ChaosExperimentResult(
            experiment_id=f"exp-{uuid.uuid4().hex[:8]}",
            fault_spec=fault_spec,
            survived=survived,
            recovery_time_seconds=recovery_time,
            resilience_score=resilience,
            impacted_services=list(set(impacted)),
            observations=obs,
        )
        self._results.append(result)
        return result

    def get_resilience_audit(self) -> Dict[str, Any]:
        """Summarizes resilience scores across all executed chaos experiments."""
        if not self._results:
            return {"total_experiments": 0, "overall_resilience_score": 1.0, "experiments": []}

        avg_resilience = sum(r.resilience_score for r in self._results) / len(self._results)
        survived_count = sum(1 for r in self._results if r.survived)

        return {
            "total_experiments": len(self._results),
            "survived_count": survived_count,
            "survival_rate": round(survived_count / len(self._results), 2),
            "overall_resilience_score": round(avg_resilience, 2),
            "experiments": [r.to_dict() for r in self._results],
        }
