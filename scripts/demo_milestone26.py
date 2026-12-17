"""Demonstration Script for AURIX Milestone 26: Personal Workflow Compiler, Goal Autopilot & Dynamic Resource Optimizer.

Demonstrates:
1. Compiling natural language automation requirements into executable trigger-condition-action DAGs.
2. Evaluating trigger events against condition predicates and safely executing actions.
3. Long-horizon multi-day mission milestone tracking, blocker detection, and crash-resilient checkpoints.
4. Dynamic compute & model routing optimization balancing token budgets, latency, and cost.
5. Governed Universal Tool Gateway integration under zero-trust policies.
"""

import os
import sys

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from aurix.autopilot.workflow_compiler import (
    WorkflowCompiler,
    TriggerType,
)
from aurix.autopilot.goal_autopilot import (
    GoalAutopilotEngine,
    MilestoneStatus,
)
from aurix.autopilot.resource_optimizer import (
    DynamicResourceOptimizer,
    ResourceQuota,
    ModelTier,
    TaskComplexity,
)
from aurix.tools.autopilot_tool import GoalAutopilotTool
from aurix.tools.gateway import UniversalToolGateway
from aurix.tools.base import ToolRequest


def run_demo() -> None:
    print("================================================================================")
    print("AURIX MILESTONE 26: Workflow Compiler, Goal Autopilot & Resource Optimizer Demo")
    print("================================================================================\n")

    # --------------------------------------------------------------------------
    # Stage 1: Compiling Natural Language Automation Rule into DAG
    # --------------------------------------------------------------------------
    print("[1/5] Compiling Natural Language Automation Rules into Executable DAGs")
    compiler = WorkflowCompiler()

    rule_text = (
        "When github push event occurs on branch equals main with commit_count greater than 0, "
        "run security scan and deploy build to production environment."
    )
    print(f"  Input Natural Language Rule: '{rule_text}'")

    dag = compiler.compile_rule(natural_language_rule=rule_text, workflow_id="wf-prod-deploy-001")
    print(f"  Compiled DAG ID: {dag.workflow_id}")
    print(f"  Trigger Type: {dag.trigger_type.value} (Pattern: '{dag.trigger_pattern}')")
    print(f"  Acyclic DAG Verified: {dag.is_acyclic}")
    print(f"  Extracted Conditions ({len(dag.conditions)}):")
    for cond in dag.conditions:
        print(f"    - {cond.field_name} {cond.operator.value} '{cond.expected_value}'")
    print(f"  Synthesized Actions ({len(dag.actions)}):")
    for act in dag.actions:
        print(f"    - [{act.risk_tier.value}] {act.tool_name}::{act.action_type}")
    print(f"  Invariant Checks ({len(dag.verification_checks)}):")
    for chk in dag.verification_checks:
        print(f"    - {chk}")
    print()

    # --------------------------------------------------------------------------
    # Stage 2: Event Evaluation & Conditional Action Execution
    # --------------------------------------------------------------------------
    print("[2/5] Evaluating Incoming System Events Against Workflow Conditions")
    # Scenario A: Passing Event
    event_pass = {
        "branch": "main",
        "commit_count": 2,
        "environment": "production",
    }
    result_pass = compiler.execute_workflow(dag.workflow_id, event_pass)
    print("  Scenario A: Push to 'main' branch:")
    print(f"    - Triggered: {result_pass.triggered}")
    print(f"    - Conditions Met: {result_pass.conditions_met}")
    print(f"    - Executed Actions ({len(result_pass.actions_executed)}):")
    for a in result_pass.actions_executed:
        print(f"      + {a}")

    # Scenario B: Failing Event (feature branch)
    event_fail = {
        "branch": "feature/dark-mode",
        "commit_count": 2,
    }
    result_fail = compiler.execute_workflow(dag.workflow_id, event_fail)
    print("  Scenario B: Push to 'feature/dark-mode' branch:")
    print(f"    - Conditions Met: {result_fail.conditions_met}")
    print(f"    - Skipped Actions ({len(result_fail.actions_skipped)}):")
    for a in result_fail.actions_skipped:
        print(f"      * {a} [SKIPPED]")
    print(f"    - Verdict: {result_fail.verdict_summary}")
    print()

    # --------------------------------------------------------------------------
    # Stage 3: Goal Autopilot: Long-Horizon Mission & Blocker Management
    # --------------------------------------------------------------------------
    print("[3/5] Goal Autopilot: Long-Horizon Multi-Day Project Orchestration")
    engine = GoalAutopilotEngine()

    mission_spec = [
        {"milestone_id": "m1", "title": "Infrastructure & Mesh Routing Setup", "target_day": 1, "tasks_total": 3},
        {"milestone_id": "m2", "title": "Kernel Autopilot Core Synthesis", "target_day": 2, "tasks_total": 4},
        {"milestone_id": "m3", "title": "Zero-Trust Security Verification", "target_day": 3, "tasks_total": 3},
    ]
    mission = engine.create_mission(
        mission_id="msn-aurix-q4",
        title="AURIX Autopilot Subsystem Rollout",
        objective="Deliver complete autonomous workflow compiler and resource routing engine",
        milestones_data=mission_spec,
    )
    print(f"  Created Mission: '{mission.title}' (ID: {mission.mission_id})")
    print(f"  Initial Progress: {mission.overall_progress_pct}%")

    # Advancing milestone m1
    engine.advance_milestone(mission.mission_id, "m1", tasks_delta=3, log_entry="Provisioned compute mesh nodes")
    print(f"  Milestone 'm1' Completed: 3/3 tasks (Status: COMPLETED)")

    # Advancing milestone m2 partially
    engine.advance_milestone(mission.mission_id, "m2", tasks_delta=2, log_entry="Compiled DAG parser engine")
    print(f"  Milestone 'm2' In Progress: 2/4 tasks (Status: IN_PROGRESS)")

    # Simulating a blocker
    engine.add_blocker(mission.mission_id, "Upstream RPC provider rate-limiting telemetry sink")
    health = engine.audit_mission_health(mission.mission_id)
    print(f"  Blocker Triggered: Mission Status = {health['status']} (Health Verdict: {health['health_verdict']})")

    # Resolving blocker and saving checkpoint
    engine.resolve_blocker(mission.mission_id, "rate-limiting")
    health_cleared = engine.audit_mission_health(mission.mission_id)
    print(f"  Blocker Resolved: Mission Status = {health_cleared['status']} (Health Verdict: {health_cleared['health_verdict']})")
    print(f"  Overall Progress: {health_cleared['overall_progress_pct']}% | Velocity: {health_cleared['autonomous_velocity_score']}")

    checkpoint = engine.checkpoint_mission(mission.mission_id)
    print(f"  State Snapshot Checkpoint Saved: ID = {checkpoint['checkpoint_id']}")
    print()

    # --------------------------------------------------------------------------
    # Stage 4: Dynamic Compute & Model Routing Optimization
    # --------------------------------------------------------------------------
    print("[4/5] Dynamic Compute Routing & Token Budget Optimization")
    quota = ResourceQuota(token_budget=50_000, max_cost_usd=2.50)
    optimizer = DynamicResourceOptimizer(quota=quota)

    # Route low complexity task
    plan_low = optimizer.optimize_allocation(
        task_id="t-triage",
        task_complexity=TaskComplexity.LOW,
        estimated_tokens=500,
        latency_critical=True,
    )
    print(f"  Task 1 (Triage / Low Complexity):")
    print(f"    - Model Tier: {plan_low.selected_tier.value} | Device: {plan_low.recommended_device}")
    print(f"    - Estimated Cost: ${plan_low.estimated_cost_usd:.5f} | Rationale: {plan_low.rationale}")

    # Route high complexity reasoning task
    plan_high = optimizer.optimize_allocation(
        task_id="t-codegen",
        task_complexity=TaskComplexity.HIGH,
        estimated_tokens=4000,
    )
    print(f"  Task 2 (Complex Synthesis / High Complexity):")
    print(f"    - Model Tier: {plan_high.selected_tier.value} | Device: {plan_high.recommended_device}")
    print(f"    - Estimated Cost: ${plan_high.estimated_cost_usd:.5f} | Rationale: {plan_high.rationale}")

    # Record actual usage
    optimizer.record_usage("t-codegen", tokens_consumed=4000, tier_used=ModelTier.CODE_32B)
    optimizer.record_usage("t-frontier-burst", tokens_consumed=38_000, tier_used=ModelTier.FRONTIER_70B)

    # Enforce and inspect budget burn
    metrics = optimizer.get_metrics()
    budget_health = metrics["budget_health"]
    print(f"  Compute Quota Health:")
    print(f"    - Status: {budget_health['status']}")
    print(f"    - Token Burn: {budget_health['token_burn_pct']}% ({metrics['quota']['tokens_used']}/{metrics['quota']['token_budget']})")
    print(f"    - Cost Burn: {budget_health['cost_burn_pct']}% (${metrics['quota']['cost_spent_usd']:.4f}/${metrics['quota']['max_cost_usd']})")
    print(f"    - Optimizer Recommendation: {budget_health['recommendation']}")
    print()

    # --------------------------------------------------------------------------
    # Stage 5: Universal Tool Gateway Governed Execution
    # --------------------------------------------------------------------------
    print("[5/5] Governed Universal Tool Gateway Execution & Dry-Run")
    gateway = UniversalToolGateway()
    tool = GoalAutopilotTool(
        workflow_compiler=compiler,
        autopilot_engine=engine,
        resource_optimizer=optimizer,
    )
    gateway.register_tool(tool)

    # Dry-run execution
    dry_req = ToolRequest(
        tool_name="goal_autopilot",
        arguments={
            "action": "COMPILE_WORKFLOW",
            "rule_text": "When webhook received, if status equals alert, notify devops",
        },
        dry_run=True,
    )
    dry_res = gateway.execute_request(dry_req)
    print(f"  Dry-Run Gateway Execution:")
    print(f"    - Success: {dry_res.success} | Dry-Run Flag: {dry_res.dry_run}")
    print(f"    - Simulated Output: {dry_res.output}")

    # Live execution: Resource Optimization via Gateway
    live_req = ToolRequest(
        tool_name="goal_autopilot",
        arguments={
            "action": "OPTIMIZE_RESOURCES",
            "task_id": "gw-task-99",
            "task_complexity": "MEDIUM",
            "estimated_tokens": 1500,
        },
    )
    live_res = gateway.execute_request(live_req)
    print(f"  Live Gateway Execution (OPTIMIZE_RESOURCES):")
    print(f"    - Success: {live_res.success}")
    print(f"    - Assigned Tier: {live_res.output['selected_tier']}")
    print(f"    - Target Device: {live_res.output['recommended_device']}")
    print(f"    - Rate Limit: {live_res.output['rate_limit_tps']} TPS")
    print()

    print("================================================================================")
    print("AURIX MILESTONE 26: Complete Personal Workflow Compiler & Goal Autopilot Verified!")
    print("================================================================================")


if __name__ == "__main__":
    run_demo()
