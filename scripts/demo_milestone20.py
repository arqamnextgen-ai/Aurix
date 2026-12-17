"""Milestone 20 Demonstration: Frontier AURIX Platform.

Demonstrates:
1. Unified Platform Bootstrap: 20 operating subsystems united into a single operational plane.
2. Cross-Domain Mission Dispatch: Coordinated workload distribution across swarms, fleet nodes, and models.
3. Proactive Self-Healing & Resilience: Automated anomaly remediation with cryptographic audit trail.
4. Global Emergency Containment: Zero-trust system freeze and safe supervisor recovery.
5. Universal Tool Gateway Integration via FrontierTool.
"""

import sys
import os
import json

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from aurix.frontier.orchestrator import (
    FrontierOrchestrator,
    FrontierPlatformState,
)
from aurix.frontier.mission_control import (
    UnifiedMissionControl,
    MissionPriority,
    MissionStage,
)
from aurix.frontier.self_healing import (
    SelfHealingEngine,
    AnomalyType,
)
from aurix.tools.frontier_tool import FrontierTool
from aurix.tools.gateway import UniversalToolGateway
from aurix.tools.base import ToolRequest


def run_demo():
    print("================================================================================")
    print("AURIX MILESTONE 20: Frontier AURIX Platform Operational Demonstration")
    print("================================================================================\n")

    # 1. Initialize Master Platform Orchestrator
    print("[1/5] Bootstrapping Frontier Unified Operating Plane")
    orchestrator = FrontierOrchestrator()
    mission_control = UnifiedMissionControl(orchestrator=orchestrator)
    self_healing = SelfHealingEngine(orchestrator=orchestrator)

    overview = orchestrator.get_platform_overview()
    print(f"      Platform Name       : {overview['platform_name']}")
    print(f"      Operational State   : [{overview['state']}]")
    print(f"      Subsystems Online   : {overview['subsystems_online']} ({overview['health_ratio']*100:.1f}% operational)")
    print(f"      Fleet Capacity      : {overview['fleet_capacity']} nodes")
    print(f"      Specialized Models  : {overview['indexed_model_family_count']} models indexed")
    print("      Sample Subsystems Integrated:")
    for sub in overview["subsystems"][:6]:
        print(f"        * [{sub['milestone']}] {sub['name']:<35} Category: {sub['category']:<20} -> {sub['status']}")

    # 2. Cross-Domain Autonomous Mission Dispatch
    print("\n[2/5] Dispatching Multi-Domain Unified Mission")
    mission = mission_control.submit_mission(
        title="Cross-Fleet Consensus & Automated Code Synthesis Mission",
        priority=MissionPriority.HIGH,
        required_subsystems=[
            "Multi-Agent Swarms",
            "15-Device Fleet Intelligence",
            "AURIX Model Family & LoRA Harness",
            "Bug Remediation",
        ],
        target_fleet_node_count=2,
    )
    print(f"      Mission ID          : {mission.mission_id}")
    print(f"      Title               : \"{mission.title}\"")
    print(f"      Priority            : [{mission.priority.value}]")
    print(f"      Stage               : [{mission.stage.value}]")
    print(f"      Assigned Swarms     : {mission.assigned_swarms}")
    print(f"      Assigned Fleet Nodes: {mission.assigned_fleet_nodes}")

    # Complete mission
    completed_mission = mission_control.complete_mission(
        mission_id=mission.mission_id,
        outcome_summary="Synthesized AST verified code across distributed nodes with zero defects.",
    )
    print(f"      Execution Stage     : [{completed_mission.stage.value}]")
    print(f"      Completed At        : {completed_mission.completed_at}")
    print(f"      Platform State      : [{orchestrator.state.value}]")

    # 3. Autonomous Self-Healing & Resilience
    print("\n[3/5] Testing Proactive Self-Healing & Anomaly Remediation")
    print("      [SIMULATION] Injecting transient actuator E-STOP and degraded subsystem...")
    orchestrator.robotics_gov.trigger_estop("Simulated LiDAR barrier breach")
    orchestrator._subsystems["Foundational Kernel"].healthy = False
    orchestrator._subsystems["Foundational Kernel"].status = "DEGRADED"

    print("      Executing autonomous self-healing diagnostic sweep...")
    incidents = self_healing.scan_and_remediate()
    print(f"      Remediated Incidents ({len(incidents)}):")
    for inc in incidents:
        print(f"        * Type: {inc.anomaly_type.value:<25} Component: {inc.affected_component:<35} -> Action: {inc.remediation_action}")

    audit = self_healing.get_healing_audit()
    print(f"      Total Healed Incidents in Audit Trail: {audit['total_incidents_healed']}")
    print(f"      Kernel Health Status Post-Healing    : {orchestrator._subsystems['Foundational Kernel'].status}")

    # 4. Emergency Containment Protocol
    print("\n[4/5] Testing Global Emergency Containment ('Break-Glass')")
    print("      Engaging Emergency Containment Freeze...")
    orchestrator.set_emergency_containment(True)
    print(f"      Platform State: [{orchestrator.state.value}], Actuator State: [{orchestrator.robotics_gov.state.value}]")

    print("      Attempting mission dispatch during containment...")
    try:
        mission_control.submit_mission(title="Unauthorized Mission During Containment")
        print("      [ERROR] Mission unexpectedly dispatched!")
    except RuntimeError as e:
        print(f"      [BLOCKED] Deterministic rejection: \"{e}\"")

    print("      Disengaging Emergency Containment...")
    orchestrator.set_emergency_containment(False)
    print(f"      Platform State: [{orchestrator.state.value}], Actuator State: [{orchestrator.robotics_gov.state.value}]")

    # 5. Universal Tool Gateway Integration
    print("\n[5/5] Governed Universal Tool Gateway Pipeline Execution")
    tool = FrontierTool(
        orchestrator=orchestrator,
        mission_control=mission_control,
        self_healing=self_healing,
    )
    gateway = UniversalToolGateway()
    gateway.register_tool(tool)

    req = ToolRequest(
        tool_name="frontier",
        arguments={
            "action": "DISPATCH_CROSS_PLATFORM_PIPELINE",
            "title": "Frontier Swarm Fleet Scientific Synthesis",
        },
    )
    gw_res = gateway.execute_request(req)
    print(f"      Gateway Pipeline Success: {gw_res.success}")
    out = gw_res.output
    print(f"      Dispatched Mission Title: \"{out['mission']['title']}\"")
    print(f"      Mission Status          : [{out['mission']['stage']}]")
    print(f"      Platform Subsystems     : {out['platform_overview']['subsystems_online']}")

    print("\n================================================================================")
    print("AURIX MILESTONE 20 COMPLETED SUCCESSFULLY: FRONTIER PLATFORM OPERATIONAL")
    print("================================================================================")


if __name__ == "__main__":
    run_demo()
