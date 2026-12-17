"""Unit tests for Milestone 22: Counterfactual Simulation & Future Scenarios.

Verifies branching state simulation, what-if decision evaluation, Pareto branch trade-offs,
future stress scenarios, contingency synthesis, code refactor impact, and tool gateway governance.
"""

import pytest

from aurix.counterfactual.branching_engine import (
    BranchMetrics,
    BranchingStateEngine,
    DecisionHypothesis,
    DecisionType,
)
from aurix.counterfactual.future_scenarios import (
    FutureRiskCategory,
    FutureScenario,
    FutureScenarioEngine,
    HorizonPeriod,
)
from aurix.counterfactual.code_impact import (
    CodeImpactEvaluator,
    CodeRefactorProposal,
    RefactorType,
)
from aurix.tools.counterfactual_tool import CounterfactualTool
from aurix.security.risk_tiers import RiskTier


def test_branching_engine_fork_and_hypotheses():
    """Verifies branching from baseline and applying systemic decision hypotheses."""
    engine = BranchingStateEngine()
    branches = engine.list_branches()
    assert len(branches) == 1
    assert branches[0]["branch_id"] == "branch-main"

    # Fork branch
    branch_cache = engine.create_branch("branch-redis-cache", parent_branch_id="branch-main")
    assert branch_cache.branch_id != "branch-main"
    assert branch_cache.parent_branch_id == "branch-main"
    assert branch_cache.metrics.p99_latency_ms == 180.0

    # Apply Cache Layer Addition
    hypo_cache = DecisionHypothesis(
        hypothesis_id="hypo-c1",
        title="Add Redis Cluster Cache Layer",
        decision_type=DecisionType.CACHE_LAYER_ADDITION,
        target_component="API Gateway",
        estimated_cost_monthly_delta=140.0,
    )
    engine.apply_hypothesis(branch_cache.branch_id, hypo_cache)

    assert branch_cache.metrics.p99_latency_ms < 180.0
    assert branch_cache.metrics.monthly_cloud_cost > 1200.0
    assert len(branch_cache.applied_hypotheses) == 1

    # Apply Async Decoupling
    hypo_async = DecisionHypothesis(
        hypothesis_id="hypo-a1",
        title="Decouple Ingestion with Kafka Async Bus",
        decision_type=DecisionType.ASYNC_DECOUPLING,
        target_component="Ingress Queue",
    )
    engine.apply_hypothesis(branch_cache.branch_id, hypo_async)
    assert branch_cache.metrics.availability_nines > 99.9
    assert len(branch_cache.applied_hypotheses) == 2


def test_branch_comparison_and_pareto_ranking():
    """Verifies differential comparisons and multi-objective Pareto ranking."""
    engine = BranchingStateEngine()

    branch_opt = engine.create_branch("branch-optimized")
    engine.apply_hypothesis(
        branch_opt.branch_id,
        DecisionHypothesis(
            hypothesis_id="h1",
            title="Cache Acceleration",
            decision_type=DecisionType.CACHE_LAYER_ADDITION,
            target_component="Tier-1 Endpoints",
        ),
    )

    branch_db = engine.create_branch("branch-db-migration")
    engine.apply_hypothesis(
        branch_db.branch_id,
        DecisionHypothesis(
            hypothesis_id="h2",
            title="Postgres to ScyllaDB Migration",
            decision_type=DecisionType.DATABASE_MIGRATION,
            target_component="Primary DB",
        ),
    )

    # Compare optimized vs main
    cmp_opt = engine.compare_branches("branch-main", branch_opt.branch_id)
    assert cmp_opt.latency_change_pct < 0  # Latency reduced
    assert cmp_opt.pareto_optimal is True

    # Compare db migration vs main
    cmp_db = engine.compare_branches("branch-main", branch_db.branch_id)
    assert cmp_db.risk_delta > 0

    # Multi-objective ranking
    ranked = engine.rank_branches_pareto()
    assert len(ranked) == 3
    assert all("composite_score" in r for r in ranked)
    assert ranked[0]["composite_score"] >= ranked[-1]["composite_score"]


def test_future_scenarios_and_resilience_audit():
    """Verifies future risk scenario projection and architecture resilience scoring."""
    engine = FutureScenarioEngine()

    scenarios = engine.generate_future_scenarios(
        horizon=HorizonPeriod.DAYS_90,
        count=3,
    )
    assert len(scenarios) == 3
    for sc in scenarios:
        assert 0.0 < sc.plausibility_probability <= 1.0
        assert sc.severity_impact_score >= 1.0
        assert sc.projected_downtime_hours > 0
        assert len(sc.affected_subsystems) > 0

    # Audit system resilience
    metrics = BranchMetrics(
        p99_latency_ms=90.0,
        error_rate_pct=0.08,
        monthly_cloud_cost=1500.0,
        availability_nines=99.98,
        deployment_risk_score=1.5,
    )
    audit = engine.evaluate_system_resilience(scenarios, branch_metrics=metrics)

    assert "resilience_score_pct" in audit
    assert 0.0 <= audit["resilience_score_pct"] <= 100.0
    assert audit["resilience_rating"] in ["ROBUST", "DEFENSIBLE", "VULNERABLE"]


def test_contingency_plan_synthesis():
    """Verifies automated multi-step contingency plan generation with rollback triggers."""
    engine = FutureScenarioEngine()
    scenarios = engine.generate_future_scenarios(
        categories=[FutureRiskCategory.CLOUD_REGION_BLACKOUT],
        count=1,
    )
    assert len(scenarios) == 1
    scen = scenarios[0]

    plan = engine.synthesize_contingency_plan(scen.scenario_id)
    assert plan.scenario_id == scen.scenario_id
    assert len(plan.mitigation_steps) >= 3
    assert plan.expected_risk_reduction_pct >= 70.0
    assert plan.automated_rollback_trigger != ""

    # Verify step sequencing
    steps = plan.mitigation_steps
    assert steps[0].step_number == 1
    assert steps[1].step_number == 2
    assert any(s.actor_type == "CLOUD_ORCHESTRATOR" for s in steps)


def test_code_impact_evaluator():
    """Verifies what-if code refactoring blast radius and dependency modeling."""
    evaluator = CodeImpactEvaluator()

    proposal = CodeRefactorProposal(
        proposal_id="prop-split",
        title="Extract Microservice for Billing Engine",
        refactor_type=RefactorType.EXTRACT_MICROSERVICE,
        source_files=["aurix/billing/processor.py"],
        is_breaking_change=False,
    )

    assessment = evaluator.evaluate_proposal(proposal)
    assert assessment.proposal_id == "prop-split"
    assert len(assessment.blast_radius_files) >= 1
    assert assessment.estimated_tests_affected > 0
    assert assessment.estimated_complexity_reduction_pct > 20.0
    assert assessment.safe_to_proceed is True


def test_counterfactual_tool_gateway():
    """Verifies Universal Tool Gateway integration and dry-run safety for CounterfactualTool."""
    tool = CounterfactualTool()
    assert tool.name == "counterfactual_simulator"
    assert tool.risk_tier == RiskTier.LOW
    assert tool.supports_dry_run is True

    # Dry-run execution
    dry_res = tool.execute(action="CREATE_BRANCH", branch_name="test-sim", dry_run=True)
    assert dry_res.success is True
    assert dry_res.output["mode"] == "DRY_RUN"

    # Actual branch creation
    create_res = tool.execute(action="CREATE_BRANCH", branch_name="branch-gateway-test")
    assert create_res.success is True
    b_id = create_res.metadata["branch_id"]

    # Apply hypothesis
    hypo_res = tool.execute(
        action="APPLY_HYPOTHESIS",
        branch_id=b_id,
        decision_type="ASYNC_DECOUPLING",
        title="Add Async Event Bus",
    )
    assert hypo_res.success is True
    assert hypo_res.output["updated_branch"]["branch_id"] == b_id

    # Compare branches
    cmp_res = tool.execute(action="COMPARE_BRANCHES", base_branch_id="branch-main", candidate_branch_id=b_id)
    assert cmp_res.success is True
    assert "latency_change_pct" in cmp_res.output["comparison"]

    # Rank branches
    rank_res = tool.execute(action="RANK_BRANCHES")
    assert rank_res.success is True
    assert rank_res.output["count"] >= 2

    # Generate future scenarios
    scen_res = tool.execute(action="GENERATE_FUTURE_SCENARIOS", horizon="90_DAYS", count=2)
    assert scen_res.success is True
    assert len(scen_res.output["scenarios"]) == 2

    # Synthesize contingency plan
    first_scen_id = scen_res.output["scenarios"][0]["scenario_id"]
    plan_res = tool.execute(action="SYNTHESIZE_CONTINGENCY_PLAN", scenario_id=first_scen_id)
    assert plan_res.success is True
    assert "contingency_plan" in plan_res.output

    # Evaluate code impact
    impact_res = tool.execute(
        action="EVALUATE_CODE_IMPACT",
        refactor_type="SPLIT_MONOLITHIC_MODULE",
        source_files=["aurix/core/engine.py"],
    )
    assert impact_res.success is True
    assert impact_res.output["code_impact_assessment"]["safe_to_proceed"] is True
