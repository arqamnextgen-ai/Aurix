"""Branching State Simulator for What-If Architectural and System Interventions.

Enables non-destructive parallel branching of full system state, simulation of
hypothetical architectural interventions, and multi-dimensional Pareto comparison.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
import uuid


class DecisionType(str, Enum):
    """Types of architectural and infrastructural decisions to simulate."""
    INFRASTRUCTURE_RESIZE = "INFRASTRUCTURE_RESIZE"
    DATABASE_MIGRATION = "DATABASE_MIGRATION"
    ASYNC_DECOUPLING = "ASYNC_DECOUPLING"
    CACHE_LAYER_ADDITION = "CACHE_LAYER_ADDITION"
    MONOLITH_DECOMPOSITION = "MONOLITH_DECOMPOSITION"
    DEPENDENCY_UPGRADE = "DEPENDENCY_UPGRADE"
    TRAFFIC_REROUTE = "TRAFFIC_REROUTE"


@dataclass
class DecisionHypothesis:
    """Hypothetical action or architectural alteration to be tested."""
    hypothesis_id: str
    title: str
    decision_type: DecisionType
    target_component: str
    parameters: Dict[str, Any] = field(default_factory=dict)
    estimated_effort_days: float = 5.0
    estimated_cost_monthly_delta: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "hypothesis_id": self.hypothesis_id,
            "title": self.title,
            "decision_type": self.decision_type.value,
            "target_component": self.target_component,
            "parameters": self.parameters,
            "estimated_effort_days": self.estimated_effort_days,
            "estimated_cost_monthly_delta": self.estimated_cost_monthly_delta,
        }


@dataclass
class BranchMetrics:
    """Simulated quantitative metrics for an architectural branch."""
    p99_latency_ms: float = 180.0
    error_rate_pct: float = 0.50
    monthly_cloud_cost: float = 1200.0
    availability_nines: float = 99.9
    deployment_risk_score: float = 2.0  # 0.0 (safe) to 10.0 (critical danger)
    developer_toil_hours_monthly: float = 30.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "p99_latency_ms": round(self.p99_latency_ms, 2),
            "error_rate_pct": round(self.error_rate_pct, 3),
            "monthly_cloud_cost": round(self.monthly_cloud_cost, 2),
            "availability_nines": round(self.availability_nines, 3),
            "deployment_risk_score": round(self.deployment_risk_score, 2),
            "developer_toil_hours_monthly": round(self.developer_toil_hours_monthly, 1),
        }


@dataclass
class SimulationBranch:
    """Independent virtual system branch tracking hypotheses and resulting metrics."""
    branch_id: str
    branch_name: str
    parent_branch_id: Optional[str]
    applied_hypotheses: List[DecisionHypothesis] = field(default_factory=list)
    metrics: BranchMetrics = field(default_factory=BranchMetrics)
    state_snapshot: Dict[str, Any] = field(default_factory=dict)
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "branch_id": self.branch_id,
            "branch_name": self.branch_name,
            "parent_branch_id": self.parent_branch_id,
            "applied_hypotheses": [h.to_dict() for h in self.applied_hypotheses],
            "metrics": self.metrics.to_dict(),
            "state_snapshot_keys": list(self.state_snapshot.keys()),
            "created_at": self.created_at,
        }


@dataclass
class BranchComparisonResult:
    """Quantitative comparison between two alternative branches."""
    base_branch_id: str
    candidate_branch_id: str
    latency_change_pct: float
    cost_change_pct: float
    error_rate_change_pct: float
    risk_delta: float
    pareto_optimal: bool
    verdict_summary: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "base_branch_id": self.base_branch_id,
            "candidate_branch_id": self.candidate_branch_id,
            "latency_change_pct": round(self.latency_change_pct, 2),
            "cost_change_pct": round(self.cost_change_pct, 2),
            "error_rate_change_pct": round(self.error_rate_change_pct, 2),
            "risk_delta": round(self.risk_delta, 2),
            "pareto_optimal": self.pareto_optimal,
            "verdict_summary": self.verdict_summary,
        }


class BranchingStateEngine:
    """Manages the lifecycle and multi-branch exploration of counterfactual system futures."""

    def __init__(self, baseline_metrics: Optional[BranchMetrics] = None):
        root_metrics = baseline_metrics or BranchMetrics()
        self._branches: Dict[str, SimulationBranch] = {}

        # Initialize default root branch
        root_branch = SimulationBranch(
            branch_id="branch-main",
            branch_name="baseline-main",
            parent_branch_id=None,
            metrics=root_metrics,
            state_snapshot={"topology": "production-live", "active_nodes": 6},
        )
        self._branches["branch-main"] = root_branch

    def create_branch(
        self,
        branch_name: str,
        parent_branch_id: Optional[str] = "branch-main",
        initial_snapshot: Optional[Dict[str, Any]] = None,
    ) -> SimulationBranch:
        """Forks an existing branch or creates a new one with inherited metrics and snapshot."""
        parent_id = parent_branch_id if parent_branch_id in self._branches else "branch-main"
        parent_branch = self._branches[parent_id]

        # Inherit parent metrics
        inherited_metrics = BranchMetrics(
            p99_latency_ms=parent_branch.metrics.p99_latency_ms,
            error_rate_pct=parent_branch.metrics.error_rate_pct,
            monthly_cloud_cost=parent_branch.metrics.monthly_cloud_cost,
            availability_nines=parent_branch.metrics.availability_nines,
            deployment_risk_score=parent_branch.metrics.deployment_risk_score,
            developer_toil_hours_monthly=parent_branch.metrics.developer_toil_hours_monthly,
        )

        snapshot = dict(parent_branch.state_snapshot)
        if initial_snapshot:
            snapshot.update(initial_snapshot)

        branch_id = f"branch-{uuid.uuid4().hex[:8]}"
        new_branch = SimulationBranch(
            branch_id=branch_id,
            branch_name=branch_name,
            parent_branch_id=parent_id,
            applied_hypotheses=list(parent_branch.applied_hypotheses),
            metrics=inherited_metrics,
            state_snapshot=snapshot,
        )
        self._branches[branch_id] = new_branch
        return new_branch

    def apply_hypothesis(
        self,
        branch_id: str,
        hypothesis: DecisionHypothesis,
    ) -> SimulationBranch:
        """Applies a hypothetical architectural modification and updates branch metrics."""
        if branch_id not in self._branches:
            raise KeyError(f"Simulation branch not found: {branch_id}")

        branch = self._branches[branch_id]
        branch.applied_hypotheses.append(hypothesis)

        # Calculate systemic impacts based on decision type
        m = branch.metrics
        d_type = hypothesis.decision_type

        if d_type == DecisionType.CACHE_LAYER_ADDITION:
            # Latency drops dramatically, cost increases modestly, slight risk
            m.p99_latency_ms = max(20.0, m.p99_latency_ms * 0.40)
            m.monthly_cloud_cost += hypothesis.estimated_cost_monthly_delta or 150.0
            m.error_rate_pct = max(0.01, m.error_rate_pct * 0.85)
            m.deployment_risk_score = min(10.0, m.deployment_risk_score + 0.8)

        elif d_type == DecisionType.ASYNC_DECOUPLING:
            # Error rates drop, availability improves, developer toil decreases
            m.p99_latency_ms = max(15.0, m.p99_latency_ms * 0.70)
            m.error_rate_pct = max(0.01, m.error_rate_pct * 0.50)
            m.availability_nines = min(99.999, m.availability_nines + 0.08)
            m.developer_toil_hours_monthly = max(5.0, m.developer_toil_hours_monthly * 0.75)
            m.monthly_cloud_cost += hypothesis.estimated_cost_monthly_delta or 80.0
            m.deployment_risk_score = min(10.0, m.deployment_risk_score + 1.2)

        elif d_type == DecisionType.DATABASE_MIGRATION:
            # High deployment risk during migration, variable latency/cost
            m.deployment_risk_score = min(10.0, m.deployment_risk_score + 4.5)
            m.monthly_cloud_cost += hypothesis.estimated_cost_monthly_delta or 300.0
            m.p99_latency_ms = max(10.0, m.p99_latency_ms * 0.60)
            m.availability_nines = min(99.999, m.availability_nines + 0.05)

        elif d_type == DecisionType.MONOLITH_DECOMPOSITION:
            # Deployment risk high, but toil drops and availability scales
            m.deployment_risk_score = min(10.0, m.deployment_risk_score + 3.0)
            m.developer_toil_hours_monthly = max(4.0, m.developer_toil_hours_monthly * 0.50)
            m.monthly_cloud_cost += hypothesis.estimated_cost_monthly_delta or 400.0
            m.p99_latency_ms = m.p99_latency_ms * 1.15  # Network hop penalty

        elif d_type == DecisionType.INFRASTRUCTURE_RESIZE:
            # Direct cost and latency tradeoffs
            scale_factor = hypothesis.parameters.get("scale_factor", 1.5)
            m.monthly_cloud_cost *= scale_factor
            m.p99_latency_ms = max(10.0, m.p99_latency_ms / (scale_factor ** 0.5))
            m.error_rate_pct = max(0.005, m.error_rate_pct / scale_factor)

        elif d_type == DecisionType.DEPENDENCY_UPGRADE:
            m.deployment_risk_score = min(10.0, m.deployment_risk_score + 1.5)
            m.developer_toil_hours_monthly = max(5.0, m.developer_toil_hours_monthly * 0.90)

        elif d_type == DecisionType.TRAFFIC_REROUTE:
            m.error_rate_pct = max(0.001, m.error_rate_pct * 0.60)
            m.availability_nines = min(99.999, m.availability_nines + 0.09)

        return branch

    def get_branch(self, branch_id: str) -> Optional[SimulationBranch]:
        """Retrieves a simulation branch by ID."""
        return self._branches.get(branch_id)

    def list_branches(self) -> List[Dict[str, Any]]:
        """Returns summaries of all branches in the simulator."""
        return [b.to_dict() for b in self._branches.values()]

    def compare_branches(
        self,
        base_branch_id: str,
        candidate_branch_id: str,
    ) -> BranchComparisonResult:
        """Performs differential metric analysis between two branches."""
        if base_branch_id not in self._branches:
            raise KeyError(f"Base branch not found: {base_branch_id}")
        if candidate_branch_id not in self._branches:
            raise KeyError(f"Candidate branch not found: {candidate_branch_id}")

        base = self._branches[base_branch_id].metrics
        cand = self._branches[candidate_branch_id].metrics

        lat_change = ((cand.p99_latency_ms - base.p99_latency_ms) / max(base.p99_latency_ms, 0.001)) * 100
        cost_change = ((cand.monthly_cloud_cost - base.monthly_cloud_cost) / max(base.monthly_cloud_cost, 0.001)) * 100
        err_change = ((cand.error_rate_pct - base.error_rate_pct) / max(base.error_rate_pct, 0.001)) * 100
        risk_delta = cand.deployment_risk_score - base.deployment_risk_score

        # Check Pareto efficiency: candidate improves latency or error without catastrophic cost/risk
        is_pareto = (lat_change <= 0 or err_change <= 0) and risk_delta < 5.0

        verdicts = []
        if lat_change < -20:
            verdicts.append(f"Latency improved by {abs(lat_change):.1f}%")
        elif lat_change > 20:
            verdicts.append(f"Latency degraded by {lat_change:.1f}%")

        if cost_change > 25:
            verdicts.append(f"Cost increased by {cost_change:.1f}%")
        elif cost_change < -10:
            verdicts.append(f"Cost decreased by {abs(cost_change):.1f}%")

        if risk_delta > 3.0:
            verdicts.append(f"High deployment risk penalty (+{risk_delta:.1f})")

        verdict_summary = "; ".join(verdicts) if verdicts else "Moderate overall variance between branches."

        return BranchComparisonResult(
            base_branch_id=base_branch_id,
            candidate_branch_id=candidate_branch_id,
            latency_change_pct=lat_change,
            cost_change_pct=cost_change,
            error_rate_change_pct=err_change,
            risk_delta=risk_delta,
            pareto_optimal=is_pareto,
            verdict_summary=verdict_summary,
        )

    def rank_branches_pareto(
        self,
        branch_ids: Optional[List[str]] = None,
    ) -> List[Dict[str, Any]]:
        """Ranks branches according to multi-objective composite fitness score."""
        target_ids = branch_ids or list(self._branches.keys())
        ranked = []

        for b_id in target_ids:
            if b_id not in self._branches:
                continue
            b = self._branches[b_id]
            m = b.metrics

            # Multi-objective fitness function (lower latency, cost, error, risk = higher score)
            # Normalization weights: Latency (30%), Cost (25%), Availability (25%), Risk (20%)
            lat_score = max(0.0, 100.0 - (m.p99_latency_ms / 3.0))
            cost_score = max(0.0, 100.0 - (m.monthly_cloud_cost / 50.0))
            avail_score = (m.availability_nines - 99.0) * 100.0
            risk_score = max(0.0, 100.0 - (m.deployment_risk_score * 10.0))

            composite_score = round(
                (lat_score * 0.30) + (cost_score * 0.25) + (avail_score * 0.25) + (risk_score * 0.20),
                2,
            )

            ranked.append({
                "branch_id": b.branch_id,
                "branch_name": b.branch_name,
                "composite_score": composite_score,
                "metrics": m.to_dict(),
                "hypotheses_count": len(b.applied_hypotheses),
            })

        ranked.sort(key=lambda x: x["composite_score"], reverse=True)
        return ranked
