"""Universal Tool Gateway adapter for Personal Workflow Compiler & Goal Autopilot Subsystem.

Provides governed access to trigger-condition-action workflow compilation,
long-horizon multi-day mission milestone tracking, blocker detection, and dynamic
resource/model compute optimization.
"""

from typing import Any, Dict, List, Optional
import uuid

from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier
from aurix.autopilot.workflow_compiler import WorkflowCompiler
from aurix.autopilot.goal_autopilot import GoalAutopilotEngine, MilestoneStatus
from aurix.autopilot.resource_optimizer import (
    DynamicResourceOptimizer,
    ModelTier,
    TaskComplexity,
)


class GoalAutopilotTool(BaseTool):
    """Tool adapter for workflow compilation, autonomous goal execution, and resource optimization."""

    name = "goal_autopilot"
    description = (
        "Compiles declarative natural language automation rules into executable DAGs, "
        "tracks long-horizon multi-day mission milestones and blockers, and dynamically "
        "optimizes token budgets and LLM model tier routing."
    )
    risk_tier = RiskTier.LOW
    supports_dry_run = True

    def __init__(
        self,
        workflow_compiler: Optional[WorkflowCompiler] = None,
        autopilot_engine: Optional[GoalAutopilotEngine] = None,
        resource_optimizer: Optional[DynamicResourceOptimizer] = None,
    ):
        self.compiler = workflow_compiler or WorkflowCompiler()
        self.engine = autopilot_engine or GoalAutopilotEngine()
        self.optimizer = resource_optimizer or DynamicResourceOptimizer()

    def execute(
        self,
        action: str,
        # Workflow parameters
        rule_text: Optional[str] = None,
        workflow_id: Optional[str] = None,
        event_context: Optional[Dict[str, Any]] = None,
        # Mission parameters
        mission_id: Optional[str] = None,
        title: Optional[str] = None,
        objective: Optional[str] = None,
        milestones_data: Optional[List[Dict[str, Any]]] = None,
        milestone_id: Optional[str] = None,
        tasks_delta: int = 1,
        log_entry: Optional[str] = None,
        blocker_description: Optional[str] = None,
        blocker_text: Optional[str] = None,
        # Resource optimizer parameters
        task_id: Optional[str] = None,
        task_complexity: str = "MEDIUM",
        estimated_tokens: int = 1500,
        tokens_consumed: int = 0,
        cost_delta_usd: Optional[float] = None,
        tier_used: Optional[str] = None,
        latency_critical: bool = False,
        dry_run: bool = False,
        **kwargs: Any,
    ) -> ToolResult:
        act = action.upper().strip()

        if dry_run:
            return ToolResult(
                success=True,
                output={
                    "dry_run": True,
                    "action": act,
                    "simulated_outcome": f"Dry-run simulation for goal autopilot action '{act}' passed successfully.",
                    "params": {
                        "rule_text": rule_text,
                        "workflow_id": workflow_id,
                        "mission_id": mission_id,
                        "task_id": task_id,
                    },
                },
                dry_run=True,
            )

        try:
            if act == "COMPILE_WORKFLOW":
                if not rule_text:
                    return ToolResult(success=False, output=None, error="rule_text is required for COMPILE_WORKFLOW")
                wf_id = workflow_id or f"wf-{uuid.uuid4().hex[:8]}"
                dag = self.compiler.compile_rule(natural_language_rule=rule_text, workflow_id=wf_id)
                return ToolResult(success=True, output=dag.to_dict())

            elif act == "EXECUTE_WORKFLOW":
                if not workflow_id:
                    return ToolResult(success=False, output=None, error="workflow_id is required for EXECUTE_WORKFLOW")
                res = self.compiler.execute_workflow(
                    workflow_id=workflow_id,
                    event_context=event_context or {},
                )
                return ToolResult(success=True, output=res.to_dict())

            elif act == "CREATE_MISSION":
                if not title or not objective:
                    return ToolResult(success=False, output=None, error="title and objective are required for CREATE_MISSION")
                m_id = mission_id or f"mission-{uuid.uuid4().hex[:8]}"
                mission = self.engine.create_mission(
                    mission_id=m_id,
                    title=title,
                    objective=objective,
                    milestones_data=milestones_data,
                )
                return ToolResult(success=True, output=mission.to_dict())

            elif act == "ADVANCE_MISSION":
                if not mission_id or not milestone_id:
                    return ToolResult(success=False, output=None, error="mission_id and milestone_id are required for ADVANCE_MISSION")
                mission = self.engine.advance_milestone(
                    mission_id=mission_id,
                    milestone_id=milestone_id,
                    tasks_delta=tasks_delta,
                    log_entry=log_entry,
                )
                return ToolResult(success=True, output=mission.to_dict())

            elif act == "ADD_BLOCKER":
                if not mission_id or not blocker_description:
                    return ToolResult(success=False, output=None, error="mission_id and blocker_description are required for ADD_BLOCKER")
                mission = self.engine.add_blocker(mission_id=mission_id, blocker_description=blocker_description)
                return ToolResult(success=True, output=mission.to_dict())

            elif act == "RESOLVE_BLOCKER":
                if not mission_id or not blocker_text:
                    return ToolResult(success=False, output=None, error="mission_id and blocker_text are required for RESOLVE_BLOCKER")
                mission = self.engine.resolve_blocker(mission_id=mission_id, blocker_text=blocker_text)
                return ToolResult(success=True, output=mission.to_dict())

            elif act == "CHECKPOINT_MISSION":
                if not mission_id:
                    return ToolResult(success=False, output=None, error="mission_id is required for CHECKPOINT_MISSION")
                ckpt = self.engine.checkpoint_mission(mission_id=mission_id)
                return ToolResult(success=True, output=ckpt)

            elif act == "AUDIT_MISSION_HEALTH":
                if not mission_id:
                    return ToolResult(success=False, output=None, error="mission_id is required for AUDIT_MISSION_HEALTH")
                health = self.engine.audit_mission_health(mission_id=mission_id)
                return ToolResult(success=True, output=health)

            elif act == "OPTIMIZE_RESOURCES":
                t_id = task_id or f"task-{uuid.uuid4().hex[:8]}"
                try:
                    complexity = TaskComplexity(task_complexity.upper())
                except ValueError:
                    complexity = TaskComplexity.MEDIUM

                plan = self.optimizer.optimize_allocation(
                    task_id=t_id,
                    task_complexity=complexity,
                    estimated_tokens=estimated_tokens,
                    latency_critical=latency_critical,
                )
                return ToolResult(success=True, output=plan.to_dict())

            elif act == "RECORD_USAGE":
                t_id = task_id or "unspecified_task"
                tier = None
                if tier_used:
                    try:
                        tier = ModelTier(tier_used.upper())
                    except ValueError:
                        tier = None

                rec = self.optimizer.record_usage(
                    task_id=t_id,
                    tokens_consumed=tokens_consumed,
                    cost_delta_usd=cost_delta_usd,
                    tier_used=tier,
                )
                return ToolResult(success=True, output=rec)

            elif act == "GET_RESOURCE_METRICS":
                return ToolResult(success=True, output=self.optimizer.get_metrics())

            else:
                return ToolResult(
                    success=False,
                    output=None,
                    error=f"Unsupported action: '{action}'. Available actions: COMPILE_WORKFLOW, "
                          f"EXECUTE_WORKFLOW, CREATE_MISSION, ADVANCE_MISSION, ADD_BLOCKER, RESOLVE_BLOCKER, "
                          f"CHECKPOINT_MISSION, AUDIT_MISSION_HEALTH, OPTIMIZE_RESOURCES, RECORD_USAGE, GET_RESOURCE_METRICS.",
                )

        except Exception as e:
            return ToolResult(success=False, output=None, error=str(e))
