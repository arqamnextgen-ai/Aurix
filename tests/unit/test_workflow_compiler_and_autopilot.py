"""Unit tests for Milestone 26: Personal Workflow Compiler, Goal Autopilot & Dynamic Resource Optimizer."""

import pytest
from typing import Dict, Any

from aurix.autopilot.workflow_compiler import (
    WorkflowCompiler,
    TriggerType,
    ConditionOperator,
    WorkflowCondition,
    WorkflowAction,
)
from aurix.autopilot.goal_autopilot import (
    GoalAutopilotEngine,
    MilestoneStatus,
    GoalMilestone,
)
from aurix.autopilot.resource_optimizer import (
    DynamicResourceOptimizer,
    ResourceQuota,
    ModelTier,
    TaskComplexity,
)
from aurix.tools.autopilot_tool import GoalAutopilotTool
from aurix.tools.gateway import UniversalToolGateway
from aurix.tools.registry import ToolRegistry
from aurix.security.risk_tiers import RiskTier


def test_workflow_compiler_dag_generation_and_execution():
    compiler = WorkflowCompiler()

    # Compile natural language rule
    rule = "When github push event occurs, if branch equals main and commit_count greater than 0, run security scan and deploy build"
    dag = compiler.compile_rule(rule, workflow_id="wf-cicd-01")

    assert dag.workflow_id == "wf-cicd-01"
    assert dag.trigger_type in (TriggerType.GIT_PUSH, TriggerType.EVENT_RECEIVED)
    assert len(dag.conditions) >= 1
    assert len(dag.actions) >= 1
    assert len(dag.verification_checks) >= 1
    assert dag.is_acyclic is True

    # Test execution when conditions match
    matching_context = {
        "branch": "main",
        "commit_count": 3,
        "author": "engineer@aurix.io",
    }
    result_success = compiler.execute_workflow("wf-cicd-01", matching_context)
    assert result_success.triggered is True
    assert result_success.conditions_met is True
    assert len(result_success.actions_executed) > 0
    assert len(result_success.actions_skipped) == 0

    # Test execution when condition fails
    non_matching_context = {
        "branch": "feature/ui-v2",
        "commit_count": 3,
    }
    result_skipped = compiler.execute_workflow("wf-cicd-01", non_matching_context)
    assert result_skipped.triggered is True
    assert result_skipped.conditions_met is False
    assert len(result_skipped.actions_executed) == 0
    assert len(result_skipped.actions_skipped) > 0


def test_goal_autopilot_mission_lifecycle_and_milestones():
    engine = GoalAutopilotEngine()

    milestones_data = [
        {"milestone_id": "m1", "title": "Architecture Setup", "tasks_total": 2, "target_day": 1},
        {"milestone_id": "m2", "title": "Core Engine Implementation", "tasks_total": 4, "target_day": 2},
        {"milestone_id": "m3", "title": "Validation & Verification", "tasks_total": 2, "target_day": 3},
    ]

    mission = engine.create_mission(
        mission_id="mission-aurix-core",
        title="AURIX Autopilot Implementation",
        objective="Deliver production-ready autonomous workflow engine",
        milestones_data=milestones_data,
    )

    assert mission.mission_id == "mission-aurix-core"
    assert mission.status == "ACTIVE"
    assert len(mission.milestones) == 3
    assert mission.overall_progress_pct == 0.0

    # Advance first milestone partially
    engine.advance_milestone("mission-aurix-core", "m1", tasks_delta=1, log_entry="Completed scaffolding")
    m1 = [m for m in engine.get_mission("mission-aurix-core").milestones if m.milestone_id == "m1"][0]
    assert m1.status == MilestoneStatus.IN_PROGRESS
    assert m1.tasks_completed == 1

    # Advance first milestone to completion
    engine.advance_milestone("mission-aurix-core", "m1", tasks_delta=1, log_entry="Completed setup")
    m1_done = [m for m in engine.get_mission("mission-aurix-core").milestones if m.milestone_id == "m1"][0]
    assert m1_done.status == MilestoneStatus.COMPLETED

    # Test blocker detection
    engine.add_blocker("mission-aurix-core", "Awaiting API credentials for external model provider")
    mission_blocked = engine.get_mission("mission-aurix-core")
    assert mission_blocked.status == "BLOCKED"
    assert len(mission_blocked.blockers) == 1

    health_audit = engine.audit_mission_health("mission-aurix-core")
    assert health_audit["health_verdict"] == "BLOCKED"
    assert health_audit["blockers_active"] == 1

    # Resolve blocker
    engine.resolve_blocker("mission-aurix-core", "API credentials")
    mission_cleared = engine.get_mission("mission-aurix-core")
    assert mission_cleared.status == "ACTIVE"
    assert len(mission_cleared.blockers) == 0

    # Checkpoint mission
    ckpt = engine.checkpoint_mission("mission-aurix-core")
    assert "checkpoint_id" in ckpt
    assert ckpt["mission_id"] == "mission-aurix-core"


def test_dynamic_resource_optimizer_routing_and_budgets():
    quota = ResourceQuota(token_budget=10_000, max_cost_usd=1.0)
    optimizer = DynamicResourceOptimizer(quota=quota)

    # 1. Routing by complexity
    low_plan = optimizer.optimize_allocation("task-low", TaskComplexity.LOW, estimated_tokens=500)
    assert low_plan.selected_tier == ModelTier.EDGE_7B
    assert low_plan.downgraded_for_budget is False

    high_plan = optimizer.optimize_allocation("task-high", TaskComplexity.HIGH, estimated_tokens=1000)
    assert high_plan.selected_tier == ModelTier.CODE_32B

    # 2. Latency critical routing
    latency_plan = optimizer.optimize_allocation("task-fast", TaskComplexity.MEDIUM, latency_critical=True)
    assert latency_plan.selected_tier == ModelTier.EDGE_7B

    # 3. Usage recording
    optimizer.record_usage("task-high", tokens_consumed=8_500, tier_used=ModelTier.CODE_32B)
    assert optimizer.quota.tokens_used == 8_500
    assert optimizer.quota.remaining_tokens == 1_500

    # 4. Critical task requiring budget exceeding remaining tokens -> should downgrade
    downgraded_plan = optimizer.optimize_allocation(
        "task-frontier",
        TaskComplexity.CRITICAL,
        estimated_tokens=5000,  # exceeds remaining 1,500
    )
    assert downgraded_plan.downgraded_for_budget is True
    assert downgraded_plan.selected_tier in (ModelTier.LOGIC_14B, ModelTier.EDGE_7B)

    # 5. Check health metrics
    metrics = optimizer.get_metrics()
    assert metrics["budget_health"]["status"] in ("WARNING_HIGH_BURN", "EXHAUSTED")
    assert metrics["allocations_count"] == 4


def test_goal_autopilot_tool_gateway_integration():
    from aurix.tools.base import ToolRequest

    gateway = UniversalToolGateway()
    tool = GoalAutopilotTool()
    gateway.register_tool(tool)

    # Test dry run
    dry_run_res = gateway.execute_request(
        ToolRequest(
            tool_name="goal_autopilot",
            arguments={
                "action": "COMPILE_WORKFLOW",
                "rule_text": "When webhook arrives, if payload contains alert, send notification",
            },
            dry_run=True,
        )
    )
    assert dry_run_res.success is True
    assert dry_run_res.dry_run is True

    # Real compilation
    compile_res = gateway.execute_request(
        ToolRequest(
            tool_name="goal_autopilot",
            arguments={
                "action": "COMPILE_WORKFLOW",
                "rule_text": "When log error occurs, if severity equals critical, restart service and alert ops",
                "workflow_id": "wf-auto-ops",
            },
        )
    )
    assert compile_res.success is True
    assert compile_res.output["workflow_id"] == "wf-auto-ops"

    # Execute compiled workflow
    exec_res = gateway.execute_request(
        ToolRequest(
            tool_name="goal_autopilot",
            arguments={
                "action": "EXECUTE_WORKFLOW",
                "workflow_id": "wf-auto-ops",
                "event_context": {"severity": "critical", "service": "payment-api"},
            },
        )
    )
    assert exec_res.success is True
    assert exec_res.output["conditions_met"] is True

    # Mission lifecycle via Gateway
    mission_res = gateway.execute_request(
        ToolRequest(
            tool_name="goal_autopilot",
            arguments={
                "action": "CREATE_MISSION",
                "mission_id": "gw-mission-1",
                "title": "Gateway Autopilot Mission",
                "objective": "Verify gateway tool integration",
                "milestones_data": [{"milestone_id": "ms-1", "title": "Setup", "tasks_total": 1, "target_day": 1}],
            },
        )
    )
    assert mission_res.success is True
    assert mission_res.output["mission_id"] == "gw-mission-1"

    # Resource optimization via Gateway
    opt_res = gateway.execute_request(
        ToolRequest(
            tool_name="goal_autopilot",
            arguments={
                "action": "OPTIMIZE_RESOURCES",
                "task_id": "task-gw-101",
                "task_complexity": "HIGH",
                "estimated_tokens": 1200,
            },
        )
    )
    assert opt_res.success is True
    assert opt_res.output["selected_tier"] == "CODE_32B"


def test_autopilot_error_handling_and_validations():
    tool = GoalAutopilotTool()

    # Missing rule_text
    err1 = tool.execute(action="COMPILE_WORKFLOW")
    assert err1.success is False
    assert "rule_text is required" in err1.error

    # Non-existent workflow
    err2 = tool.execute(action="EXECUTE_WORKFLOW", workflow_id="non_existent_wf")
    assert err2.success is False

    # Missing mission parameters
    err3 = tool.execute(action="CREATE_MISSION")
    assert err3.success is False
    assert "title and objective are required" in err3.error

    # Unsupported action
    err4 = tool.execute(action="UNKNOWN_ACTION")
    assert err4.success is False
    assert "Unsupported action" in err4.error
