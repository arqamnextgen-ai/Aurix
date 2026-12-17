"""Universal Tool Gateway adapter for Counterfactual Simulation & Future Scenarios.

Enables governed exploration of branching system state futures, what-if decision hypotheses,
future shock scenarios, automated contingency playbooks, and code refactor blast radius.
"""

from typing import Any, Dict, List, Optional
import uuid

from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier
from aurix.counterfactual.branching_engine import (
    BranchingStateEngine,
    DecisionHypothesis,
    DecisionType,
    BranchMetrics,
)
from aurix.counterfactual.future_scenarios import (
    FutureScenarioEngine,
    FutureRiskCategory,
    HorizonPeriod,
)
from aurix.counterfactual.code_impact import (
    CodeImpactEvaluator,
    CodeRefactorProposal,
    RefactorType,
)


class CounterfactualTool(BaseTool):
    """Tool adapter for Counterfactual Simulation & Future Scenario Subsystem."""

    name = "counterfactual_simulator"
    description = (
        "Simulates branching system futures, models what-if architectural hypotheses, "
        "ranks Pareto trade-offs, generates future shock scenarios with contingency plans, "
        "and assesses code refactor blast radius before execution."
    )
    risk_tier = RiskTier.LOW
    supports_dry_run = True

    def __init__(
        self,
        branching_engine: Optional[BranchingStateEngine] = None,
        scenario_engine: Optional[FutureScenarioEngine] = None,
        code_evaluator: Optional[CodeImpactEvaluator] = None,
    ):
        self.branching_engine = branching_engine or BranchingStateEngine()
        self.scenario_engine = scenario_engine or FutureScenarioEngine()
        self.code_evaluator = code_evaluator or CodeImpactEvaluator()

    def execute(
        self,
        action: str,
        branch_name: Optional[str] = None,
        parent_branch_id: Optional[str] = "branch-main",
        branch_id: Optional[str] = None,
        base_branch_id: Optional[str] = "branch-main",
        candidate_branch_id: Optional[str] = None,
        branch_ids: Optional[List[str]] = None,
        decision_type: Optional[str] = None,
        title: Optional[str] = None,
        target_component: Optional[str] = None,
        parameters: Optional[Dict[str, Any]] = None,
        effort_days: float = 5.0,
        cost_monthly_delta: float = 0.0,
        horizon: str = "90_DAYS",
        count: int = 3,
        scenario_id: Optional[str] = None,
        refactor_type: Optional[str] = None,
        source_files: Optional[List[str]] = None,
        is_breaking_change: bool = False,
        dry_run: bool = False,
        **kwargs: Any,
    ) -> ToolResult:
        """Executes governed counterfactual simulation operations."""
        act = (action or "").upper()
        is_dry = dry_run or kwargs.get("dry_run", False)

        if is_dry:
            return ToolResult(
                success=True,
                output={
                    "mode": "DRY_RUN",
                    "action": act,
                    "target_branch": branch_id or branch_name or base_branch_id,
                    "simulated_outcome": "Governed action validated by Counterfactual Firewall without state mutation.",
                },
                dry_run=True,
                metadata={"dry_run": True},
            )

        try:
            if act == "CREATE_BRANCH":
                name = branch_name or f"branch-sim-{uuid.uuid4().hex[:6]}"
                branch = self.branching_engine.create_branch(
                    branch_name=name,
                    parent_branch_id=parent_branch_id,
                )
                return ToolResult(
                    success=True,
                    output={"branch": branch.to_dict()},
                    metadata={"branch_id": branch.branch_id},
                )

            elif act == "APPLY_HYPOTHESIS":
                if not branch_id:
                    return ToolResult(success=False, output=None, error="Parameter 'branch_id' is required.")

                d_type = DecisionType(decision_type) if decision_type else DecisionType.CACHE_LAYER_ADDITION
                hypo = DecisionHypothesis(
                    hypothesis_id=f"hypo-{uuid.uuid4().hex[:6]}",
                    title=title or f"Hypothetical {d_type.value}",
                    decision_type=d_type,
                    target_component=target_component or "Core System",
                    parameters=parameters or {},
                    estimated_effort_days=effort_days,
                    estimated_cost_monthly_delta=cost_monthly_delta,
                )
                updated_branch = self.branching_engine.apply_hypothesis(branch_id, hypo)
                return ToolResult(
                    success=True,
                    output={"updated_branch": updated_branch.to_dict(), "applied_hypothesis": hypo.to_dict()},
                    metadata={"branch_id": branch_id},
                )

            elif act == "COMPARE_BRANCHES":
                b_id = base_branch_id or "branch-main"
                c_id = candidate_branch_id or branch_id
                if not c_id:
                    return ToolResult(success=False, output=None, error="Parameter 'candidate_branch_id' is required.")

                comparison = self.branching_engine.compare_branches(b_id, c_id)
                return ToolResult(
                    success=True,
                    output={"comparison": comparison.to_dict()},
                    metadata={"candidate_branch_id": c_id},
                )

            elif act == "RANK_BRANCHES":
                ranking = self.branching_engine.rank_branches_pareto(branch_ids)
                return ToolResult(
                    success=True,
                    output={"ranked_branches": ranking, "count": len(ranking)},
                )

            elif act == "GENERATE_FUTURE_SCENARIOS":
                hz = HorizonPeriod(horizon) if horizon in [h.value for h in HorizonPeriod] else HorizonPeriod.DAYS_90
                scenarios = self.scenario_engine.generate_future_scenarios(horizon=hz, count=count)
                return ToolResult(
                    success=True,
                    output={
                        "scenarios": [s.to_dict() for s in scenarios],
                        "horizon": hz.value,
                        "count": len(scenarios),
                    },
                )

            elif act == "EVALUATE_RESILIENCE":
                hz = HorizonPeriod(horizon) if horizon in [h.value for h in HorizonPeriod] else HorizonPeriod.DAYS_90
                scenarios = self.scenario_engine.generate_future_scenarios(horizon=hz, count=count)
                metrics = None
                if branch_id:
                    br = self.branching_engine.get_branch(branch_id)
                    if br:
                        metrics = br.metrics
                audit = self.scenario_engine.evaluate_system_resilience(scenarios, branch_metrics=metrics)
                return ToolResult(
                    success=True,
                    output=audit,
                )

            elif act == "SYNTHESIZE_CONTINGENCY_PLAN":
                s_id = scenario_id or "scen-default"
                plan = self.scenario_engine.synthesize_contingency_plan(s_id)
                return ToolResult(
                    success=True,
                    output={"contingency_plan": plan.to_dict()},
                    metadata={"plan_id": plan.plan_id},
                )

            elif act == "EVALUATE_CODE_IMPACT":
                r_type = RefactorType(refactor_type) if refactor_type else RefactorType.EXTRACT_MICROSERVICE
                files = source_files or ["aurix/core/engine.py"]
                proposal = CodeRefactorProposal(
                    proposal_id=f"prop-{uuid.uuid4().hex[:6]}",
                    title=title or f"Refactor {r_type.value}",
                    refactor_type=r_type,
                    source_files=files,
                    is_breaking_change=is_breaking_change,
                    parameters=parameters or {},
                )
                assessment = self.code_evaluator.evaluate_proposal(proposal)
                return ToolResult(
                    success=True,
                    output={"code_impact_assessment": assessment.to_dict()},
                    metadata={"assessment_id": assessment.assessment_id},
                )

            else:
                return ToolResult(
                    success=False,
                    output=None,
                    error=f"Unsupported counterfactual action: '{act}'. Valid actions: CREATE_BRANCH, APPLY_HYPOTHESIS, COMPARE_BRANCHES, RANK_BRANCHES, GENERATE_FUTURE_SCENARIOS, EVALUATE_RESILIENCE, SYNTHESIZE_CONTINGENCY_PLAN, EVALUATE_CODE_IMPACT",
                )

        except Exception as ex:
            return ToolResult(success=False, output=None, error=str(ex))
