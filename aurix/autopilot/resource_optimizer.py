"""Dynamic Resource & Compute Optimizer for AURIX.

Optimizes LLM model tier routing, token budgets, compute concurrency,
and cost efficiency across local edge, hybrid, and frontier AI models.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
import uuid


class ModelTier(str, Enum):
    """Available compute model tiers with differing capability and cost trade-offs."""
    EDGE_7B = "EDGE_7B"            # On-device/Local, 0 cost or minimal, fast latency
    LOGIC_14B = "LOGIC_14B"        # Mid-weight local/hybrid, reasoning focused
    CODE_32B = "CODE_32B"          # Heavy local or cloud, high accuracy coding
    FRONTIER_70B = "FRONTIER_70B"  # Cloud frontier, maximum intelligence, high cost


class TaskComplexity(str, Enum):
    """Semantic difficulty classification for tasks."""
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


# Approximate benchmark cost per 1k tokens in USD for accounting & optimization
MODEL_TIER_COST_PER_1K: Dict[ModelTier, float] = {
    ModelTier.EDGE_7B: 0.0001,
    ModelTier.LOGIC_14B: 0.0005,
    ModelTier.CODE_32B: 0.0020,
    ModelTier.FRONTIER_70B: 0.0150,
}

MODEL_TIER_DEVICE: Dict[ModelTier, str] = {
    ModelTier.EDGE_7B: "local_npu_or_cpu",
    ModelTier.LOGIC_14B: "local_gpu_accelerated",
    ModelTier.CODE_32B: "hybrid_cloud_worker",
    ModelTier.FRONTIER_70B: "cloud_frontier_cluster",
}


@dataclass
class ResourceQuota:
    """Configurable compute and financial budget limits."""
    token_budget: int = 1_000_000
    max_cost_usd: float = 50.0
    max_concurrency: int = 8
    tokens_used: int = 0
    cost_spent_usd: float = 0.0

    @property
    def remaining_tokens(self) -> int:
        return max(0, self.token_budget - self.tokens_used)

    @property
    def remaining_budget_usd(self) -> float:
        return max(0.0, self.max_cost_usd - self.cost_spent_usd)

    @property
    def budget_exhausted(self) -> bool:
        return self.tokens_used >= self.token_budget or self.cost_spent_usd >= self.max_cost_usd

    def to_dict(self) -> Dict[str, Any]:
        return {
            "token_budget": self.token_budget,
            "tokens_used": self.tokens_used,
            "remaining_tokens": self.remaining_tokens,
            "max_cost_usd": round(self.max_cost_usd, 4),
            "cost_spent_usd": round(self.cost_spent_usd, 4),
            "remaining_budget_usd": round(self.remaining_budget_usd, 4),
            "max_concurrency": self.max_concurrency,
            "budget_exhausted": self.budget_exhausted,
        }


@dataclass
class AllocationPlan:
    """Target compute allocation and routing decision for a given task."""
    task_id: str
    selected_tier: ModelTier
    recommended_device: str
    estimated_tokens: int
    estimated_cost_usd: float
    rate_limit_tps: int
    downgraded_for_budget: bool
    rationale: str
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "task_id": self.task_id,
            "selected_tier": self.selected_tier.value,
            "recommended_device": self.recommended_device,
            "estimated_tokens": self.estimated_tokens,
            "estimated_cost_usd": round(self.estimated_cost_usd, 5),
            "rate_limit_tps": self.rate_limit_tps,
            "downgraded_for_budget": self.downgraded_for_budget,
            "rationale": self.rationale,
            "timestamp": self.timestamp,
        }


class DynamicResourceOptimizer:
    """Dynamically routes workloads, enforces budgets, and optimizes cost/compute."""

    def __init__(self, quota: Optional[ResourceQuota] = None) -> None:
        self.quota = quota or ResourceQuota()
        self._allocation_history: List[AllocationPlan] = []
        self._usage_records: List[Dict[str, Any]] = []

    def optimize_allocation(
        self,
        task_id: str,
        task_complexity: TaskComplexity = TaskComplexity.MEDIUM,
        estimated_tokens: int = 1500,
        latency_critical: bool = False,
    ) -> AllocationPlan:
        """Determines the optimal model tier, execution target, and rate limit.
        
        Balances capability needs with remaining token/cost budget and latency requirements.
        """
        # Desired tier based strictly on complexity
        if task_complexity == TaskComplexity.CRITICAL:
            ideal_tier = ModelTier.FRONTIER_70B
        elif task_complexity == TaskComplexity.HIGH:
            ideal_tier = ModelTier.CODE_32B
        elif task_complexity == TaskComplexity.MEDIUM:
            ideal_tier = ModelTier.LOGIC_14B
        else:
            ideal_tier = ModelTier.EDGE_7B

        selected_tier = ideal_tier
        downgraded = False
        rationale_parts: List[str] = []

        # If latency is critical and complexity is LOW or MEDIUM, prioritize EDGE_7B for ultra-low latency
        if latency_critical and task_complexity in (TaskComplexity.LOW, TaskComplexity.MEDIUM):
            selected_tier = ModelTier.EDGE_7B
            rationale_parts.append("Low latency priority enforced edge execution")

        # Check budget availability
        cost_per_1k = MODEL_TIER_COST_PER_1K[selected_tier]
        projected_cost = (estimated_tokens / 1000.0) * cost_per_1k

        # If projected cost exceeds remaining budget, downgrade gracefully
        if projected_cost > self.quota.remaining_budget_usd or (self.quota.tokens_used + estimated_tokens > self.quota.token_budget):
            downgraded = True
            if self.quota.remaining_budget_usd > 0.05:
                selected_tier = ModelTier.LOGIC_14B
                rationale_parts.append("Downgraded to LOGIC_14B to preserve budget")
            else:
                selected_tier = ModelTier.EDGE_7B
                rationale_parts.append("Downgraded to EDGE_7B due to near-exhausted budget")
            
            cost_per_1k = MODEL_TIER_COST_PER_1K[selected_tier]
            projected_cost = (estimated_tokens / 1000.0) * cost_per_1k

        if not rationale_parts:
            rationale_parts.append(f"Optimal tier matched to {task_complexity.value} complexity")

        # Rate limits based on tier
        rate_limits = {
            ModelTier.EDGE_7B: 120,      # Fast local streaming
            ModelTier.LOGIC_14B: 60,
            ModelTier.CODE_32B: 40,
            ModelTier.FRONTIER_70B: 20,  # Clamped frontier calls
        }

        plan = AllocationPlan(
            task_id=task_id,
            selected_tier=selected_tier,
            recommended_device=MODEL_TIER_DEVICE[selected_tier],
            estimated_tokens=estimated_tokens,
            estimated_cost_usd=projected_cost,
            rate_limit_tps=rate_limits[selected_tier],
            downgraded_for_budget=downgraded,
            rationale="; ".join(rationale_parts),
        )

        self._allocation_history.append(plan)
        return plan

    def record_usage(
        self,
        task_id: str,
        tokens_consumed: int,
        cost_delta_usd: Optional[float] = None,
        tier_used: Optional[ModelTier] = None,
    ) -> Dict[str, Any]:
        """Records realized compute usage and increments financial & token counters."""
        tier = tier_used or ModelTier.LOGIC_14B
        if cost_delta_usd is None:
            cost_delta_usd = (tokens_consumed / 1000.0) * MODEL_TIER_COST_PER_1K[tier]

        self.quota.tokens_used += tokens_consumed
        self.quota.cost_spent_usd += cost_delta_usd

        record = {
            "record_id": f"rec-{uuid.uuid4().hex[:8]}",
            "task_id": task_id,
            "tokens_consumed": tokens_consumed,
            "cost_delta_usd": round(cost_delta_usd, 5),
            "tier_used": tier.value,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        self._usage_records.append(record)
        return record

    def enforce_budget_limits(self) -> Dict[str, Any]:
        """Audits current burn rate and issues budget warnings or clamps."""
        burn_pct_tokens = (self.quota.tokens_used / max(self.quota.token_budget, 1)) * 100.0
        burn_pct_cost = (self.quota.cost_spent_usd / max(self.quota.max_cost_usd, 0.0001)) * 100.0

        if burn_pct_tokens >= 100.0 or burn_pct_cost >= 100.0:
            status = "EXHAUSTED"
            recommendation = "Halt non-essential jobs; force on-device EDGE_7B fallback"
        elif burn_pct_tokens >= 80.0 or burn_pct_cost >= 80.0:
            status = "WARNING_HIGH_BURN"
            recommendation = "Clamp concurrency and route to LOGIC_14B/EDGE_7B"
        else:
            status = "HEALTHY"
            recommendation = "Budget nominal; frontier routing permitted"

        return {
            "status": status,
            "token_burn_pct": round(burn_pct_tokens, 1),
            "cost_burn_pct": round(burn_pct_cost, 1),
            "remaining_tokens": self.quota.remaining_tokens,
            "remaining_budget_usd": round(self.quota.remaining_budget_usd, 4),
            "recommendation": recommendation,
        }

    def get_metrics(self) -> Dict[str, Any]:
        """Returns comprehensive optimizer statistics and quota state."""
        return {
            "quota": self.quota.to_dict(),
            "allocations_count": len(self._allocation_history),
            "usage_events_count": len(self._usage_records),
            "budget_health": self.enforce_budget_limits(),
        }
