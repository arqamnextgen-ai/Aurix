"""Counterfactual Simulator for Branching "What-If" Architectural Pre-Execution.

Forks the Digital Twin, applies hypothetical state transitions or migrations,
propagates dependency impacts, and assesses safety prior to live execution.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
import uuid

from aurix.simulation.digital_twin import DigitalTwinEnvironment, ServiceHealth, TwinService


class ProposedActionType(str, Enum):
    """Categorization of simulated proposed actions."""
    UPGRADE_VERSION = "UPGRADE_VERSION"
    SCALE_REPLICAS = "SCALE_REPLICAS"
    UPDATE_CONFIG = "UPDATE_CONFIG"
    KILL_CONTAINER = "KILL_CONTAINER"
    SCHEMA_MIGRATION = "SCHEMA_MIGRATION"


@dataclass
class CounterfactualOutcome:
    """Projected impact outcome from a counterfactual simulation."""
    outcome_id: str
    scenario_name: str
    action_type: ProposedActionType
    target_service_id: str
    safe_to_execute: bool
    blast_radius: List[str]
    latency_delta_ms: float
    error_rate_delta: float
    cascading_failures: List[str]
    recommendation: str
    simulated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "outcome_id": self.outcome_id,
            "scenario_name": self.scenario_name,
            "action_type": self.action_type.value,
            "target_service_id": self.target_service_id,
            "safe_to_execute": self.safe_to_execute,
            "blast_radius": self.blast_radius,
            "latency_delta_ms": round(self.latency_delta_ms, 2),
            "error_rate_delta": round(self.error_rate_delta, 4),
            "cascading_failures": self.cascading_failures,
            "recommendation": self.recommendation,
            "simulated_at": self.simulated_at,
        }


class CounterfactualSimulator:
    """Evaluates What-If scenarios against isolated digital twin forks."""

    def __init__(self, base_twin: DigitalTwinEnvironment):
        self.base_twin = base_twin
        self._outcomes: List[CounterfactualOutcome] = []

    def simulate_action(
        self,
        scenario_name: str,
        action_type: ProposedActionType,
        target_service_id: str,
        parameters: Optional[Dict[str, Any]] = None,
    ) -> CounterfactualOutcome:
        """Forks the digital twin, executes the proposed mutation, and models system ripple effects."""
        params = parameters or {}
        forked_env = self.base_twin.fork(branch_name=f"sim-{scenario_name}")
        target = forked_env.get_service(target_service_id)

        if not target:
            outcome = CounterfactualOutcome(
                outcome_id=f"cf-{uuid.uuid4().hex[:8]}",
                scenario_name=scenario_name,
                action_type=action_type,
                target_service_id=target_service_id,
                safe_to_execute=False,
                blast_radius=[],
                latency_delta_ms=0.0,
                error_rate_delta=0.0,
                cascading_failures=[],
                recommendation=f"Target service '{target_service_id}' does not exist in Digital Twin.",
            )
            self._outcomes.append(outcome)
            return outcome

        blast_radius: List[str] = [target.service_id]
        cascading_failures: List[str] = []
        latency_delta = 0.0
        error_delta = 0.0
        safe = True

        # 1. Apply Action on Target
        if action_type == ProposedActionType.SCALE_REPLICAS:
            new_replicas = params.get("replicas", target.replicas)
            if new_replicas <= 0:
                target.status = ServiceHealth.FAILED
                safe = False
                error_delta += 1.0
                latency_delta += 500.0
            elif new_replicas < target.replicas:
                # Reduced capacity -> increased latency
                ratio = target.replicas / max(1, new_replicas)
                latency_delta += (target.latency_p95_ms * (ratio - 1.0))
            else:
                # Increased capacity -> decreased latency
                latency_delta -= (target.latency_p95_ms * 0.2)
            target.replicas = new_replicas

        elif action_type == ProposedActionType.UPGRADE_VERSION:
            new_version = params.get("version", "v2.0.0")
            target.version = new_version
            # Check for simulated breaking change
            if params.get("breaking_change", False):
                target.status = ServiceHealth.DEGRADED
                error_delta += 0.05
                latency_delta += 40.0
                safe = False

        elif action_type == ProposedActionType.SCHEMA_MIGRATION:
            lock_duration_ms = params.get("lock_duration_ms", 50.0)
            latency_delta += lock_duration_ms
            if lock_duration_ms > 200.0:
                safe = False
                error_delta += 0.02

        elif action_type == ProposedActionType.KILL_CONTAINER:
            target.status = ServiceHealth.FAILED
            safe = False
            error_delta += 0.8
            latency_delta += 300.0

        elif action_type == ProposedActionType.UPDATE_CONFIG:
            for k, v in params.items():
                target.env_vars[k] = str(v)

        # 2. Dependency Ripple Propagation
        # If target degraded or failed, propagate to upstream callers that depend on it
        for s_id, svc in forked_env.services.items():
            if target_service_id in svc.dependencies:
                blast_radius.append(s_id)
                if target.status in [ServiceHealth.FAILED, ServiceHealth.DEGRADED]:
                    svc.status = ServiceHealth.DEGRADED
                    cascading_failures.append(s_id)
                    svc.latency_p95_ms += latency_delta * 0.5
                    svc.error_rate += error_delta * 0.4
                    safe = False

        # 3. Recommendations
        if safe:
            rec = f"Action '{action_type.value}' is safe to execute in production. Projected latency delta: {latency_delta:+.1f}ms."
        else:
            rec = (
                f"Action '{action_type.value}' carries high operational risk. "
                f"Affects {len(blast_radius)} services with cascading degradation on {cascading_failures}."
            )

        outcome = CounterfactualOutcome(
            outcome_id=f"cf-{uuid.uuid4().hex[:8]}",
            scenario_name=scenario_name,
            action_type=action_type,
            target_service_id=target_service_id,
            safe_to_execute=safe,
            blast_radius=list(set(blast_radius)),
            latency_delta_ms=latency_delta,
            error_rate_delta=error_delta,
            cascading_failures=cascading_failures,
            recommendation=rec,
        )
        self._outcomes.append(outcome)
        return outcome

    def get_outcomes(self) -> List[CounterfactualOutcome]:
        """Returns all simulated counterfactual outcomes."""
        return list(self._outcomes)
