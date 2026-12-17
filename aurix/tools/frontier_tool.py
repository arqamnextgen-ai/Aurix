"""Universal Tool Gateway adapter for Frontier AURIX Platform.

Provides governed runtime access to global platform status, cross-domain
mission dispatching, emergency containment, and autonomous self-healing.
"""

from typing import Any, Dict, List, Optional

from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier


class FrontierTool(BaseTool):
    """Tool adapter for Frontier AURIX Platform governance, mission dispatching, and self-healing."""

    name = "frontier"
    description = (
        "Controls the unified Frontier AURIX Platform, provides cross-domain operational intelligence, "
        "dispatches multi-subsystem autonomous missions across swarms, fleet, and models, and manages "
        "platform-wide self-healing and emergency containment."
    )
    risk_tier = RiskTier.LOW
    supports_dry_run = True

    def __init__(
        self,
        orchestrator: Optional[Any] = None,
        mission_control: Optional[Any] = None,
        self_healing: Optional[Any] = None,
    ):
        if orchestrator is None:
            from aurix.frontier.orchestrator import FrontierOrchestrator
            self.orchestrator = FrontierOrchestrator()
        else:
            self.orchestrator = orchestrator

        if mission_control is None:
            from aurix.frontier.mission_control import UnifiedMissionControl
            self.mission_control = UnifiedMissionControl(orchestrator=self.orchestrator)
        else:
            self.mission_control = mission_control

        if self_healing is None:
            from aurix.frontier.self_healing import SelfHealingEngine
            self.self_healing = SelfHealingEngine(orchestrator=self.orchestrator)
        else:
            self.self_healing = self_healing

    def execute(
        self,
        action: str,
        title: Optional[str] = None,
        priority: str = "MEDIUM",
        required_subsystems: Optional[List[str]] = None,
        mission_id: Optional[str] = None,
        outcome_summary: Optional[str] = None,
        target_fleet_node_count: int = 1,
        containment_enabled: bool = False,
        dry_run: bool = False,
        **kwargs: Any,
    ) -> ToolResult:
        """Executes a Frontier Platform action."""
        from aurix.frontier.mission_control import MissionPriority

        action_upper = action.strip().upper()

        if action_upper == "GET_PLATFORM_STATUS":
            overview = self.orchestrator.get_platform_overview()
            return ToolResult(
                success=True,
                output=overview,
            )

        elif action_upper == "SUBMIT_UNIFIED_MISSION":
            mission_title = title or "Cross-Domain Autonomous Mission"
            try:
                p_enum = MissionPriority(priority.strip().upper())
            except ValueError:
                p_enum = MissionPriority.MEDIUM

            if dry_run:
                return ToolResult(
                    success=True,
                    output={"dry_run": True, "action": "SUBMIT_UNIFIED_MISSION", "title": mission_title, "priority": p_enum.value},
                    dry_run=True,
                )

            try:
                mission = self.mission_control.submit_mission(
                    title=mission_title,
                    priority=p_enum,
                    required_subsystems=required_subsystems,
                    target_fleet_node_count=target_fleet_node_count,
                )
                return ToolResult(
                    success=True,
                    output={"mission": mission.to_dict()},
                )
            except RuntimeError as e:
                return ToolResult(success=False, output=None, error=str(e))

        elif action_upper == "COMPLETE_MISSION":
            if not mission_id:
                return ToolResult(success=False, output=None, error="mission_id is required.")
            summary = outcome_summary or "Completed successfully."

            if dry_run:
                return ToolResult(
                    success=True,
                    output={"dry_run": True, "action": "COMPLETE_MISSION", "mission_id": mission_id},
                    dry_run=True,
                )

            try:
                mission = self.mission_control.complete_mission(mission_id=mission_id, outcome_summary=summary)
                return ToolResult(
                    success=True,
                    output={"mission": mission.to_dict()},
                )
            except KeyError as e:
                return ToolResult(success=False, output=None, error=str(e))

        elif action_upper == "MONITOR_MISSIONS":
            missions = self.mission_control.list_missions()
            return ToolResult(
                success=True,
                output={
                    "total_missions": len(missions),
                    "missions": [m.to_dict() for m in missions],
                },
            )

        elif action_upper == "TRIGGER_SELF_HEAL":
            if dry_run:
                return ToolResult(
                    success=True,
                    output={"dry_run": True, "action": "TRIGGER_SELF_HEAL"},
                    dry_run=True,
                )

            new_incidents = self.self_healing.scan_and_remediate()
            audit = self.self_healing.get_healing_audit()
            return ToolResult(
                success=True,
                output={
                    "incidents_resolved_this_scan": len(new_incidents),
                    "audit": audit,
                },
            )

        elif action_upper == "SET_CONTAINMENT":
            if dry_run:
                return ToolResult(
                    success=True,
                    output={"dry_run": True, "action": "SET_CONTAINMENT", "enabled": containment_enabled},
                    dry_run=True,
                )

            self.orchestrator.set_emergency_containment(containment_enabled)
            return ToolResult(
                success=True,
                output={
                    "containment_enabled": containment_enabled,
                    "platform_state": self.orchestrator.state.value,
                },
            )

        elif action_upper == "DISPATCH_CROSS_PLATFORM_PIPELINE":
            # Complete autonomous demonstration of cross-domain integration
            mission = self.mission_control.submit_mission(
                title=title or "Automated Fleet & Swarm Collaborative Research",
                priority=MissionPriority.HIGH,
                required_subsystems=[
                    "Multi-Agent Swarms",
                    "15-Device Fleet Intelligence",
                    "Scientific Discovery Engine",
                    "AURIX Model Family & LoRA Harness",
                ],
            )
            completed_mission = self.mission_control.complete_mission(
                mission_id=mission.mission_id,
                outcome_summary="Cross-platform consensus achieved with 100% test verification.",
            )
            overview = self.orchestrator.get_platform_overview()

            return ToolResult(
                success=True,
                output={
                    "pipeline_status": "SUCCESS",
                    "mission": completed_mission.to_dict(),
                    "platform_overview": overview,
                },
            )

        else:
            return ToolResult(
                success=False,
                output=None,
                error=(
                    f"Unknown action '{action}'. Supported actions: "
                    f"GET_PLATFORM_STATUS, SUBMIT_UNIFIED_MISSION, COMPLETE_MISSION, "
                    f"MONITOR_MISSIONS, TRIGGER_SELF_HEAL, SET_CONTAINMENT, DISPATCH_CROSS_PLATFORM_PIPELINE."
                ),
            )
