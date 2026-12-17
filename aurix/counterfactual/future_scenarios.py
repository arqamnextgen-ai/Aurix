"""Future Scenario Engine for Black-Swan Stress Testing and Contingency Synthesis.

Generates plausible future risk events (surges, regional blackouts, zero-days),
audits system resilience scores, and produces actionable automated contingency plans.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
import random
from typing import Any, Dict, List, Optional
import uuid

from aurix.counterfactual.branching_engine import BranchMetrics


class HorizonPeriod(str, Enum):
    """Time horizons for plausible future projections."""
    DAYS_30 = "30_DAYS"
    DAYS_90 = "90_DAYS"
    DAYS_180 = "180_DAYS"
    YEAR_1 = "1_YEAR"


class FutureRiskCategory(str, Enum):
    """Risk categorizations for future simulated stress tests."""
    TRAFFIC_EXPLOSION = "TRAFFIC_EXPLOSION"
    CLOUD_REGION_BLACKOUT = "CLOUD_REGION_BLACKOUT"
    DATABASE_CORRUPTION = "DATABASE_CORRUPTION"
    SUPPLY_CHAIN_ZERO_DAY = "SUPPLY_CHAIN_ZERO_DAY"
    TALENT_DRAIN = "TALENT_DRAIN"
    REGULATORY_SANCTION = "REGULATORY_SANCTION"


@dataclass
class FutureScenario:
    """Simulated future event or external shock."""
    scenario_id: str
    name: str
    category: FutureRiskCategory
    horizon: HorizonPeriod
    plausibility_probability: float  # 0.0 to 1.0
    severity_impact_score: float     # 1.0 to 10.0
    projected_downtime_hours: float
    projected_financial_loss_usd: float
    affected_subsystems: List[str]
    triggers: List[str] = field(default_factory=list)
    generated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "scenario_id": self.scenario_id,
            "name": self.name,
            "category": self.category.value,
            "horizon": self.horizon.value,
            "plausibility_probability": round(self.plausibility_probability, 3),
            "severity_impact_score": round(self.severity_impact_score, 1),
            "projected_downtime_hours": round(self.projected_downtime_hours, 1),
            "projected_financial_loss_usd": round(self.projected_financial_loss_usd, 2),
            "affected_subsystems": self.affected_subsystems,
            "triggers": self.triggers,
            "generated_at": self.generated_at,
        }


@dataclass
class ContingencyAction:
    """Actionable step in an automated contingency playbook."""
    step_number: int
    action_title: str
    actor_type: str  # "AUTONOMOUS_AGENT", "CLOUD_ORCHESTRATOR", "SECURITY_GATEWAY", "HUMAN_ON_CALL"
    estimated_recovery_minutes: float
    automated_safeguard: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "step_number": self.step_number,
            "action_title": self.action_title,
            "actor_type": self.actor_type,
            "estimated_recovery_minutes": self.estimated_recovery_minutes,
            "automated_safeguard": self.automated_safeguard,
        }


@dataclass
class ContingencyPlan:
    """Comprehensive playbook synthesized to neutralize a projected future scenario."""
    plan_id: str
    scenario_id: str
    plan_name: str
    mitigation_steps: List[ContingencyAction]
    expected_risk_reduction_pct: float
    automated_rollback_trigger: str
    synthesized_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "plan_id": self.plan_id,
            "scenario_id": self.scenario_id,
            "plan_name": self.plan_name,
            "mitigation_steps": [s.to_dict() for s in self.mitigation_steps],
            "expected_risk_reduction_pct": round(self.expected_risk_reduction_pct, 1),
            "automated_rollback_trigger": self.automated_rollback_trigger,
            "synthesized_at": self.synthesized_at,
        }


class FutureScenarioEngine:
    """Synthesizes plausible future risk landscapes and compiles operational contingency plans."""

    SCENARIO_TEMPLATES = [
        {
            "category": FutureRiskCategory.TRAFFIC_EXPLOSION,
            "name": "Viral Adoption Shock (15x Ingress Spikes)",
            "triggers": ["Influencer mention", "Product Hunt #1 placement", "Black Friday burst"],
            "base_prob": 0.35,
            "base_sev": 7.5,
            "base_downtime": 4.5,
            "base_loss": 85000.0,
            "subsystems": ["API Gateway", "Core Database", "Payment Mesh"],
        },
        {
            "category": FutureRiskCategory.CLOUD_REGION_BLACKOUT,
            "name": "Primary Cloud Region Complete Fiber Severing",
            "triggers": ["Subsea cable cut", "Regional power grid trip", "BGP routing anomaly"],
            "base_prob": 0.12,
            "base_sev": 9.2,
            "base_downtime": 12.0,
            "base_loss": 320000.0,
            "subsystems": ["Compute Clusters", "Database Replicas", "Storage Buckets"],
        },
        {
            "category": FutureRiskCategory.SUPPLY_CHAIN_ZERO_DAY,
            "name": "Critical Remote Code Execution in Core Dependency",
            "triggers": ["Upstream maintainer takeover", "CVE-9.8 publish", "Automated scan detection"],
            "base_prob": 0.40,
            "base_sev": 8.8,
            "base_downtime": 2.0,
            "base_loss": 140000.0,
            "subsystems": ["Agent Runtime", "Universal Tool Gateway", "Sandboxed Executors"],
        },
        {
            "category": FutureRiskCategory.DATABASE_CORRUPTION,
            "name": "Distributed Raft Split-Brain Quorum Collapse",
            "triggers": ["Inter-AZ latency spike > 500ms", "Uncoordinated rolling restart", "Disk IO stall"],
            "base_prob": 0.18,
            "base_sev": 8.5,
            "base_downtime": 6.0,
            "base_loss": 210000.0,
            "subsystems": ["Consensus Engine", "Transactional Ledger", "Memory Checkpointing"],
        },
        {
            "category": FutureRiskCategory.TALENT_DRAIN,
            "name": "Simultaneous Loss of 2 Critical System Maintainers",
            "triggers": ["End of fiscal year rotation", "Targeted competitive hiring"],
            "base_prob": 0.25,
            "base_sev": 6.0,
            "base_downtime": 0.5,
            "base_loss": 55000.0,
            "subsystems": ["Robotics Governor", "Model Fine-Tuning Harness", "Audit Infrastructure"],
        },
    ]

    def __init__(self):
        self._scenarios: Dict[str, FutureScenario] = {}
        self._plans: Dict[str, ContingencyPlan] = {}

    def generate_future_scenarios(
        self,
        horizon: HorizonPeriod = HorizonPeriod.DAYS_90,
        categories: Optional[List[FutureRiskCategory]] = None,
        count: int = 3,
    ) -> List[FutureScenario]:
        """Generates plausible future shock scenarios tailored to the target horizon."""
        candidates = self.SCENARIO_TEMPLATES
        if categories:
            cat_values = {c.value if isinstance(c, FutureRiskCategory) else c for c in categories}
            candidates = [c for c in candidates if c["category"].value in cat_values]

        selected_templates = candidates[:count]
        generated: List[FutureScenario] = []

        horizon_multiplier = {
            HorizonPeriod.DAYS_30: 0.8,
            HorizonPeriod.DAYS_90: 1.0,
            HorizonPeriod.DAYS_180: 1.25,
            HorizonPeriod.YEAR_1: 1.5,
        }.get(horizon, 1.0)

        for tmpl in selected_templates:
            scenario_id = f"scen-{uuid.uuid4().hex[:8]}"
            prob = min(0.95, round(tmpl["base_prob"] * horizon_multiplier, 3))
            sev = round(tmpl["base_sev"], 1)
            downtime = round(tmpl["base_downtime"] * horizon_multiplier, 1)
            loss = round(tmpl["base_loss"] * horizon_multiplier, 2)

            scen = FutureScenario(
                scenario_id=scenario_id,
                name=tmpl["name"],
                category=tmpl["category"],
                horizon=horizon,
                plausibility_probability=prob,
                severity_impact_score=sev,
                projected_downtime_hours=downtime,
                projected_financial_loss_usd=loss,
                affected_subsystems=list(tmpl["subsystems"]),
                triggers=list(tmpl["triggers"]),
            )
            self._scenarios[scenario_id] = scen
            generated.append(scen)

        return generated

    def evaluate_system_resilience(
        self,
        scenarios: List[FutureScenario],
        branch_metrics: Optional[BranchMetrics] = None,
    ) -> Dict[str, Any]:
        """Audits architecture resilience score against a set of simulated future scenarios."""
        metrics = branch_metrics or BranchMetrics()

        # Higher availability and lower error rate & deployment risk increase resilience
        baseline_defense = (
            (metrics.availability_nines - 99.0) * 40.0
            - (metrics.deployment_risk_score * 3.5)
            - (metrics.error_rate_pct * 10.0)
        )
        baseline_defense = max(20.0, min(95.0, baseline_defense))

        total_exposure = 0.0
        vulnerabilities = []

        for sc in scenarios:
            risk_magnitude = sc.plausibility_probability * sc.severity_impact_score
            total_exposure += risk_magnitude
            if risk_magnitude > 3.0:
                vulnerabilities.append({
                    "scenario_id": sc.scenario_id,
                    "name": sc.name,
                    "risk_magnitude": round(risk_magnitude, 2),
                    "affected": sc.affected_subsystems,
                })

        avg_exposure = (total_exposure / max(len(scenarios), 1))
        resilience_score = max(10.0, min(98.0, round(baseline_defense - (avg_exposure * 3.0), 1)))

        return {
            "resilience_score_pct": resilience_score,
            "evaluated_scenarios_count": len(scenarios),
            "average_risk_magnitude": round(avg_exposure, 2),
            "critical_vulnerabilities": vulnerabilities,
            "resilience_rating": "ROBUST" if resilience_score >= 80 else ("DEFENSIBLE" if resilience_score >= 60 else "VULNERABLE"),
        }

    def synthesize_contingency_plan(
        self,
        scenario_id: str,
    ) -> ContingencyPlan:
        """Synthesizes a multi-step contingency plan tailored to mitigate a specific threat."""
        scen = self._scenarios.get(scenario_id)
        if not scen:
            # Fallback if scenario was not registered
            scen = FutureScenario(
                scenario_id=scenario_id,
                name="Generic System Stress Event",
                category=FutureRiskCategory.TRAFFIC_EXPLOSION,
                horizon=HorizonPeriod.DAYS_90,
                plausibility_probability=0.3,
                severity_impact_score=7.0,
                projected_downtime_hours=3.0,
                projected_financial_loss_usd=50000.0,
                affected_subsystems=["Core Compute"],
            )

        cat = scen.category
        steps: List[ContingencyAction] = []
        rollback_trigger = "Error rate > 2.0% within 5 minutes of activation"
        reduction = 75.0

        if cat == FutureRiskCategory.TRAFFIC_EXPLOSION:
            steps = [
                ContingencyAction(1, "Trigger edge rate limiting & shed non-essential telemetry pings", "SECURITY_GATEWAY", 1.5, "HTTP 429 backoff policy"),
                ContingencyAction(2, "Auto-scale Kubernetes replica set from N=6 to N=24 with burst headroom", "CLOUD_ORCHESTRATOR", 3.0, "Horizontal Pod Autoscaler min/max clamp"),
                ContingencyAction(3, "Activate read-through Redis cache cluster for tier-1 query endpoints", "AUTONOMOUS_AGENT", 4.0, "Circuit breaker fallback to read replica"),
            ]
            rollback_trigger = "Compute cost spikes beyond $500/hr budget cap"
            reduction = 82.5

        elif cat == FutureRiskCategory.CLOUD_REGION_BLACKOUT:
            steps = [
                ContingencyAction(1, "Detect BGP packet blackhole and declare primary region degraded", "AUTONOMOUS_AGENT", 1.0, "Heartbeat multi-region consensus probe"),
                ContingencyAction(2, "Update DNS Anycast routing table to shift ingress traffic to secondary region", "CLOUD_ORCHESTRATOR", 2.5, "Route53 / Cloudflare DNS health check"),
                ContingencyAction(3, "Promote hot standby database replica in secondary region to primary writer", "AUTONOMOUS_AGENT", 5.0, "Split-brain prevention fence lock"),
            ]
            rollback_trigger = "Replication lag > 60 seconds on standby promote"
            reduction = 88.0

        elif cat == FutureRiskCategory.SUPPLY_CHAIN_ZERO_DAY:
            steps = [
                ContingencyAction(1, "Enforce strict zero-trust sandbox egress network lockdown", "SECURITY_GATEWAY", 0.5, "Kernel eBPF block rules"),
                ContingencyAction(2, "Hot-swap vulnerable dependency with pinned hermetic build container", "AUTONOMOUS_AGENT", 4.0, "Golden image checksum verification"),
                ContingencyAction(3, "Re-run full regression and fuzzing test suite in isolated namespace", "AUTONOMOUS_AGENT", 6.0, "Zero-regression gate release check"),
            ]
            rollback_trigger = "Any security verification test failure"
            reduction = 92.0

        elif cat == FutureRiskCategory.DATABASE_CORRUPTION:
            steps = [
                ContingencyAction(1, "Freeze all incoming write transactions to prevent dirty block writes", "SECURITY_GATEWAY", 0.5, "Read-only mode lock"),
                ContingencyAction(2, "Restore Point-in-Time (PITR) transaction log to snapshot T-5min", "CLOUD_ORCHESTRATOR", 8.0, "WAL replay checksum matching"),
                ContingencyAction(3, "Execute automated state consistency parity audit against twin mirror", "AUTONOMOUS_AGENT", 5.0, "ContinuousSyncEngine hash check"),
            ]
            rollback_trigger = "State hash discrepancy > 0"
            reduction = 85.0

        else:
            steps = [
                ContingencyAction(1, "Reallocate autonomous agent swarms to critical service maintenance", "AUTONOMOUS_AGENT", 2.0, "Capability match assignment"),
                ContingencyAction(2, "Freeze risky release branches and transition to stability mode", "AUTONOMOUS_AGENT", 1.0, "Git branch freeze guard"),
            ]
            reduction = 70.0

        plan_id = f"plan-{uuid.uuid4().hex[:8]}"
        plan = ContingencyPlan(
            plan_id=plan_id,
            scenario_id=scen.scenario_id,
            plan_name=f"Automated Contingency Playbook: {scen.name}",
            mitigation_steps=steps,
            expected_risk_reduction_pct=reduction,
            automated_rollback_trigger=rollback_trigger,
        )
        self._plans[plan_id] = plan
        return plan

    def get_plan(self, plan_id: str) -> Optional[ContingencyPlan]:
        """Retrieves a stored contingency plan."""
        return self._plans.get(plan_id)
