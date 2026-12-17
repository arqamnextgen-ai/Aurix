"""Unit tests for Milestone 20: Frontier AURIX Platform."""

import pytest
from aurix.frontier.orchestrator import (
    FrontierPlatformState,
    SubsystemDescriptor,
    FrontierOrchestrator,
)
from aurix.frontier.mission_control import (
    MissionPriority,
    MissionStage,
    UnifiedMission,
    UnifiedMissionControl,
)
from aurix.frontier.self_healing import (
    AnomalyType,
    IncidentRecord,
    SelfHealingEngine,
)
from aurix.tools.frontier_tool import FrontierTool
from aurix.tools.gateway import UniversalToolGateway
from aurix.tools.base import ToolRequest


def test_frontier_orchestrator_bootstrap_and_overview():
    orch = FrontierOrchestrator()
    assert orch.state == FrontierPlatformState.READY

    overview = orch.get_platform_overview()
    assert overview["platform_name"] == "AURIX Frontier Operational Intelligence"
    assert overview["subsystems_online"] == "20/20"
    assert overview["health_ratio"] == 1.0
    assert overview["indexed_model_family_count"] == 10
    assert overview["fleet_capacity"] == 15
    assert len(overview["subsystems"]) == 20


def test_frontier_orchestrator_containment():
    orch = FrontierOrchestrator()
    assert orch.state == FrontierPlatformState.READY

    # Engage containment
    orch.set_emergency_containment(True)
    assert orch.state == FrontierPlatformState.CONTAINED
    assert orch.robotics_gov.state.value == "TRIGGERED_ESTOP"

    # Disengage containment
    orch.set_emergency_containment(False)
    assert orch.state == FrontierPlatformState.READY
    assert orch.robotics_gov.state.value == "ARMED"


def test_unified_mission_control_lifecycle():
    orch = FrontierOrchestrator()
    mc = UnifiedMissionControl(orchestrator=orch)

    # Submit mission
    mission = mc.submit_mission(
        title="Distributed Swarm Code Synthesis",
        priority=MissionPriority.HIGH,
        required_subsystems=["Multi-Agent Swarms", "AURIX Model Family"],
    )
    assert mission.stage == MissionStage.EXECUTING
    assert orch.state == FrontierPlatformState.MISSION_ACTIVE
    assert len(mission.assigned_swarms) >= 1
    assert len(mission.assigned_fleet_nodes) >= 1

    # Complete mission
    completed = mc.complete_mission(mission.mission_id, outcome_summary="100% test pass rate.")
    assert completed.stage == MissionStage.COMPLETED
    assert completed.completed_at is not None
    assert orch.state == FrontierPlatformState.READY


def test_mission_control_containment_rejection():
    orch = FrontierOrchestrator()
    mc = UnifiedMissionControl(orchestrator=orch)

    orch.set_emergency_containment(True)
    with pytest.raises(RuntimeError, match="EMERGENCY_CONTAINED"):
        mc.submit_mission(title="Blocked Mission")


def test_self_healing_engine():
    orch = FrontierOrchestrator()
    healing = SelfHealingEngine(orchestrator=orch)

    # 1. Trigger an E-STOP on robotics
    orch.robotics_gov.trigger_estop("Test proximity trip")

    # 2. Mark a subsystem as degraded
    orch._subsystems["Foundational Kernel"].status = "DEGRADED"
    orch._subsystems["Foundational Kernel"].healthy = False

    # 3. Run scan and remediate
    incidents = healing.scan_and_remediate()
    assert len(incidents) >= 2
    assert any(i.anomaly_type == AnomalyType.ROBOTICS_ESTOP_TRIPPED for i in incidents)
    assert any(i.anomaly_type == AnomalyType.SUBSYSTEM_DEGRADATION for i in incidents)

    # 4. Verify subsystem was restored
    assert orch._subsystems["Foundational Kernel"].healthy is True
    assert orch._subsystems["Foundational Kernel"].status == "ONLINE"

    audit = healing.get_healing_audit()
    assert audit["total_incidents_healed"] >= 2


def test_frontier_tool_and_gateway():
    tool = FrontierTool()
    gateway = UniversalToolGateway()
    gateway.register_tool(tool)

    # 1. Overview query
    res_status = tool.execute(action="GET_PLATFORM_STATUS")
    assert res_status.success is True
    assert res_status.output["subsystems_online"] == "20/20"

    # 2. Dry run check
    res_dry = tool.execute(action="SUBMIT_UNIFIED_MISSION", title="Simulated Mission", dry_run=True)
    assert res_dry.success is True
    assert res_dry.dry_run is True

    # 3. Live mission submission and completion
    res_sub = tool.execute(action="SUBMIT_UNIFIED_MISSION", title="Cross-Platform Research Mission")
    assert res_sub.success is True
    msn_id = res_sub.output["mission"]["mission_id"]

    res_comp = tool.execute(action="COMPLETE_MISSION", mission_id=msn_id, outcome_summary="Success.")
    assert res_comp.success is True
    assert res_comp.output["mission"]["stage"] == "COMPLETED"

    # 4. Self-heal execution
    res_heal = tool.execute(action="TRIGGER_SELF_HEAL")
    assert res_heal.success is True

    # 5. Full pipeline via UniversalToolGateway
    req = ToolRequest(
        tool_name="frontier",
        arguments={"action": "DISPATCH_CROSS_PLATFORM_PIPELINE", "title": "End-to-End Frontier Verification"},
    )
    gw_res = gateway.execute_request(req)
    assert gw_res.success is True
    assert gw_res.output["pipeline_status"] == "SUCCESS"
    assert gw_res.output["platform_overview"]["state"] == "READY"
