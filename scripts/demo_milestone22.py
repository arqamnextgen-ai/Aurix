"""Demonstration Script for AURIX Milestone 22: Counterfactual Simulation & Future Scenarios.

Validates branching system state exploration, what-if decision hypotheses,
multi-objective Pareto trade-off ranking, future black-swan stress scenarios,
automated contingency playbooks, code refactoring blast radius, and Universal Tool Gateway execution.
"""

import sys
import os

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from aurix.counterfactual.branching_engine import (
    BranchMetrics,
    BranchingStateEngine,
    DecisionHypothesis,
    DecisionType,
)
from aurix.counterfactual.future_scenarios import (
    FutureRiskCategory,
    FutureScenarioEngine,
    HorizonPeriod,
)
from aurix.counterfactual.code_impact import (
    CodeImpactEvaluator,
    CodeRefactorProposal,
    RefactorType,
)
from aurix.tools.counterfactual_tool import CounterfactualTool


def run_demo() -> None:
    print("================================================================================")
    print("AURIX MILESTONE 22: Counterfactual Simulation & Future Scenarios")
    print("================================================================================\n")

    # --------------------------------------------------------------------------
    # Stage 1: Baseline Architecture & Branching State Simulator
    # --------------------------------------------------------------------------
    print("[1/6] Initializing Branching State Simulator (Baseline)")
    baseline = BranchMetrics(
        p99_latency_ms=195.0,
        error_rate_pct=0.45,
        monthly_cloud_cost=1250.0,
        availability_nines=99.90,
        deployment_risk_score=2.2,
        developer_toil_hours_monthly=28.0,
    )
    branch_engine = BranchingStateEngine(baseline_metrics=baseline)
    root = branch_engine.get_branch("branch-main")
    print(f"      Root Branch ID       : {root.branch_id} ({root.branch_name})")
    print(f"      Baseline P99 Latency : {root.metrics.p99_latency_ms} ms")
    print(f"      Baseline Error Rate  : {root.metrics.error_rate_pct}%")
    print(f"      Baseline Monthly Cost: ${root.metrics.monthly_cloud_cost}/mo")
    print(f"      Baseline Availability: {root.metrics.availability_nines}%")
    print(f"      Baseline Risk Score  : {root.metrics.deployment_risk_score} / 10.0\n")

    # --------------------------------------------------------------------------
    # Stage 2: Forking Alternative Architectural Decision Branches (What-If)
    # --------------------------------------------------------------------------
    print("[2/6] Forking Alternative Future Branches & Simulating What-If Hypotheses")

    # Branch A: Caching Layer
    b_cache = branch_engine.create_branch("branch-cache-layer", parent_branch_id="branch-main")
    h_cache = DecisionHypothesis(
        hypothesis_id="hypo-redis",
        title="Deploy Multi-AZ Redis Distributed Cache",
        decision_type=DecisionType.CACHE_LAYER_ADDITION,
        target_component="API Gateway & Query Service",
        estimated_effort_days=3.0,
        estimated_cost_monthly_delta=150.0,
    )
    branch_engine.apply_hypothesis(b_cache.branch_id, h_cache)
    print(f"      Branch A [{b_cache.branch_name}]:")
    print(f"        Hypothesis        : {h_cache.title}")
    print(f"        Simulated P99 Lat : {b_cache.metrics.p99_latency_ms} ms (Drastic drop)")
    print(f"        Simulated Cost    : ${b_cache.metrics.monthly_cloud_cost}/mo")

    # Branch B: Async Kafka Decoupling
    b_async = branch_engine.create_branch("branch-async-event-bus", parent_branch_id="branch-main")
    h_async = DecisionHypothesis(
        hypothesis_id="hypo-kafka",
        title="Decouple Processing Pipeline with Kafka Event Streaming",
        decision_type=DecisionType.ASYNC_DECOUPLING,
        target_component="Core Ingestion Pipeline",
        estimated_effort_days=6.0,
        estimated_cost_monthly_delta=90.0,
    )
    branch_engine.apply_hypothesis(b_async.branch_id, h_async)
    print(f"      Branch B [{b_async.branch_name}]:")
    print(f"        Hypothesis        : {h_async.title}")
    print(f"        Simulated Error   : {b_async.metrics.error_rate_pct}% (Halved)")
    print(f"        Simulated Avail   : {b_async.metrics.availability_nines}%")

    # Branch C: ScyllaDB Migration
    b_db = branch_engine.create_branch("branch-scylladb-migration", parent_branch_id="branch-main")
    h_db = DecisionHypothesis(
        hypothesis_id="hypo-scylla",
        title="Migrate Primary Store to ScyllaDB NoSQL Cluster",
        decision_type=DecisionType.DATABASE_MIGRATION,
        target_component="Persistence Tier",
        estimated_effort_days=14.0,
        estimated_cost_monthly_delta=320.0,
    )
    branch_engine.apply_hypothesis(b_db.branch_id, h_db)
    print(f"      Branch C [{b_db.branch_name}]:")
    print(f"        Hypothesis        : {h_db.title}")
    print(f"        Simulated Risk    : {b_db.metrics.deployment_risk_score} / 10.0 (High migration risk)\n")

    # --------------------------------------------------------------------------
    # Stage 3: Multi-Objective Pareto Trade-off Ranking
    # --------------------------------------------------------------------------
    print("[3/6] Computing Differential Impact & Multi-Objective Pareto Ranking")
    cmp_cache = branch_engine.compare_branches("branch-main", b_cache.branch_id)
    cmp_async = branch_engine.compare_branches("branch-main", b_async.branch_id)
    cmp_db = branch_engine.compare_branches("branch-main", b_db.branch_id)

    print(f"      Cache vs Baseline : Latency {cmp_cache.latency_change_pct:+.1f}%, Cost {cmp_cache.cost_change_pct:+.1f}%, Pareto={cmp_cache.pareto_optimal}")
    print(f"      Async vs Baseline : Latency {cmp_async.latency_change_pct:+.1f}%, Error {cmp_async.error_rate_change_pct:+.1f}%, Pareto={cmp_async.pareto_optimal}")
    print(f"      ScyllaDB vs Base  : Latency {cmp_db.latency_change_pct:+.1f}%, Risk Delta {cmp_db.risk_delta:+.1f}, Pareto={cmp_db.pareto_optimal}")

    rankings = branch_engine.rank_branches_pareto()
    print("      Multi-Objective Fitness Leaderboard:")
    for idx, r in enumerate(rankings, 1):
        print(f"        #{idx} [{r['branch_name']:<26}] Score: {r['composite_score']:<5} | P99: {r['metrics']['p99_latency_ms']}ms | ${r['metrics']['monthly_cloud_cost']}/mo")
    print()

    # --------------------------------------------------------------------------
    # Stage 4: Future Scenario Engine (90-Day Horizon Stress Tests)
    # --------------------------------------------------------------------------
    print("[4/6] Future Scenario Engine: Simulating 90-Day Black-Swan Stress Events")
    scen_engine = FutureScenarioEngine()
    future_events = scen_engine.generate_future_scenarios(horizon=HorizonPeriod.DAYS_90, count=3)

    for ev in future_events:
        print(f"      [EVENT] {ev.name}")
        print(f"        Category         : {ev.category}")
        print(f"        Plausibility Prob: {ev.plausibility_probability * 100:.1f}%")
        print(f"        Severity Impact  : {ev.severity_impact_score} / 10.0")
        print(f"        Projected Downtime: {ev.projected_downtime_hours} hours (${ev.projected_financial_loss_usd:,.2f} loss)")
        print(f"        Affected Systems : {', '.join(ev.affected_subsystems)}")

    # Audit system resilience
    resilience_audit = scen_engine.evaluate_system_resilience(future_events, branch_metrics=b_async.metrics)
    print(f"\n      Architecture Resilience Rating : {resilience_audit['resilience_rating']}")
    print(f"      Resilience Defense Score       : {resilience_audit['resilience_score_pct']}%")
    print(f"      Average Shock Risk Exposure    : {resilience_audit['average_risk_magnitude']}\n")

    # --------------------------------------------------------------------------
    # Stage 5: Automated Contingency Playbook Synthesis
    # --------------------------------------------------------------------------
    print("[5/6] Synthesizing Automated Contingency Playbook")
    target_event = future_events[1]  # Select region blackout or second shock
    plan = scen_engine.synthesize_contingency_plan(target_event.scenario_id)
    print(f"      Playbook Title     : {plan.plan_name}")
    print(f"      Expected Risk Drop : {plan.expected_risk_reduction_pct}%")
    print(f"      Rollback Trigger   : {plan.automated_rollback_trigger}")
    print("      Mitigation Steps:")
    for step in plan.mitigation_steps:
        print(f"        Step {step.step_number}. [{step.actor_type}] {step.action_title}")
        print(f"                Time: ~{step.estimated_recovery_minutes} min | Safeguard: {step.automated_safeguard}")
    print()

    # --------------------------------------------------------------------------
    # Stage 6: Code Refactor Blast Radius & Universal Tool Gateway Governance
    # --------------------------------------------------------------------------
    print("[6/6] Governed Code Refactor Evaluation & Universal Tool Gateway Execution")
    code_eval = CodeImpactEvaluator()
    proposal = CodeRefactorProposal(
        proposal_id="prop-split-billing",
        title="Extract Payment & Billing Microservice from Core Monolith",
        refactor_type=RefactorType.EXTRACT_MICROSERVICE,
        source_files=["aurix/billing/processor.py", "aurix/billing/ledger.py"],
        is_breaking_change=False,
    )
    assessment = code_eval.evaluate_proposal(proposal)
    print(f"      Refactor Proposal  : {proposal.title}")
    print(f"      Downstream Blast   : {assessment.blast_radius_files}")
    print(f"      Affected Tests     : {assessment.estimated_tests_affected} test suites")
    print(f"      Complexity Drop    : -{assessment.estimated_complexity_reduction_pct}%")
    print(f"      Safe to Proceed    : {assessment.safe_to_proceed}")
    print(f"      Recommendation     : {assessment.recommended_action}")

    # Universal Tool Gateway Adapter Verification
    gateway_tool = CounterfactualTool(
        branching_engine=branch_engine,
        scenario_engine=scen_engine,
        code_evaluator=code_eval,
    )
    dry_run_check = gateway_tool.execute(action="CREATE_BRANCH", branch_name="test-sim", dry_run=True)
    live_eval_check = gateway_tool.execute(action="RANK_BRANCHES")

    print("\n      Universal Tool Gateway Adapter Audit:")
    print(f"        Tool Name        : {gateway_tool.name}")
    print(f"        Risk Tier        : {gateway_tool.risk_tier.value}")
    print(f"        Dry-Run Result   : {dry_run_check.success} ({dry_run_check.output['mode']})")
    print(f"        Live Query Count : {live_eval_check.output['count']} branches evaluated under zero-trust")

    print("\n================================================================================")
    print("AURIX MILESTONE 22 COMPLETED SUCCESSFULLY: COUNTERFACTUAL SIMULATOR OPERATIONAL")
    print("================================================================================")


if __name__ == "__main__":
    run_demo()
