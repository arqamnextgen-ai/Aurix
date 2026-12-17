"""Unit tests for Milestone 49: Fully Realized Planetary Operating Intelligence."""

import pytest

from aurix.planetary.operating_mesh import (
    PlanetaryComputeTier,
    SupremeAlignmentGovernor,
    PlanetaryOperatingIntelligenceMesh,
)
from aurix.planetary.harmonic_orchestrator import (
    CivilizationalMissionDomain,
    HarmonicMissionOrchestrator,
)
from aurix.tools.planetary_ops_tool import AurixPlanetaryOpsTool
from aurix.tools.base import ToolRequest


def test_planetary_mesh_telemetry():
    mesh = PlanetaryOperatingIntelligenceMesh()
    snap = mesh.get_planetary_telemetry()

    assert snap.total_active_nodes >= 100000
    assert snap.aggregate_pflops > 1000.0
    assert snap.quantum_coherence_rate > 0.99
    assert snap.alignment_integrity_score > 0.99
    assert snap.circuit_breaker_engaged is False
    assert len(snap.active_compute_tiers) == 4


def test_supreme_alignment_governor():
    governor = SupremeAlignmentGovernor()

    # Normal impact action
    aligned, reason = governor.verify_action_alignment(
        action_name="routine_cache_sync",
        target_domain="edge_iot_devices",
        estimated_impact_score=0.1,
    )
    assert aligned is True

    # High impact action without proof must fail
    aligned_high_no_proof, reason_fail = governor.verify_action_alignment(
        action_name="planetary_grid_restructure",
        target_domain="cloud_supercluster",
        estimated_impact_score=0.98,
        formal_proof_hash=None,
    )
    assert aligned_high_no_proof is False
    assert "formal cryptographic proof" in reason_fail

    # High impact action with valid proof hash passes
    aligned_high_proof, _ = governor.verify_action_alignment(
        action_name="planetary_grid_restructure",
        target_domain="cloud_supercluster",
        estimated_impact_score=0.98,
        formal_proof_hash="0123456789abcdef0123",
    )
    assert aligned_high_proof is True

    # Trigger circuit breaker
    governor.trigger_existential_circuit_breaker("Simulated existential trip test")
    assert governor.is_circuit_breaker_engaged is True

    # Any action rejected while circuit breaker engaged
    blocked, block_msg = governor.verify_action_alignment("test", "test", 0.05)
    assert blocked is False
    assert "circuit breaker is ACTIVE" in block_msg

    # Reset circuit breaker
    success, _ = governor.reset_circuit_breaker("human-veto-override-auth-token-1234")
    assert success is True
    assert governor.is_circuit_breaker_engaged is False


def test_harmonic_civilizational_mission_synthesis():
    mesh = PlanetaryOperatingIntelligenceMesh()
    orchestrator = HarmonicMissionOrchestrator(mesh=mesh)

    mission = orchestrator.synthesize_civilizational_mission(
        domain=CivilizationalMissionDomain.GLOBAL_DISEASE_ERADICATION,
        macro_goal="Design pan-viral synthetic mRNA countermeasures and distribute via global cold-chain.",
    )

    assert mission.mission_id.startswith("mission-")
    assert mission.domain == "global_disease_eradication"
    assert len(mission.subtasks) == 4
    assert mission.status == "ACTIVE"

    # Execute stage
    step_res = orchestrator.execute_governed_mission_stage(mission.mission_id)
    assert step_res["success"] is True
    assert step_res["dispatched_subtasks"] == 4
    assert step_res["current_progress"] == 1.0
    assert step_res["mission_status"] == "COMPLETED"


def test_planetary_ops_tool_gateway():
    tool = AurixPlanetaryOpsTool()

    # Dry-run
    dry_req = ToolRequest(tool_name="planetary_ops_core", arguments={"action": "full_planetary_ops_cycle"}, dry_run=True)
    res_dry = tool.execute(request=dry_req)
    assert res_dry.success is True
    assert res_dry.dry_run is True
    assert res_dry.output["status"] == "DRY_RUN_PERMITTED"

    # Full cycle live
    res_live = tool.execute(action="full_planetary_ops_cycle")
    assert res_live.success is True
    assert res_live.dry_run is False
    assert res_live.output["alignment_verification"]["aligned"] is True
    assert res_live.output["dispatch_status"]["success"] is True
    assert res_live.verification_result.verified is True

    # Circuit breaker trigger and reset via tool
    trip_res = tool.execute(action="trigger_circuit_breaker", reason="Drill test")
    assert trip_res.success is True

    reset_res = tool.execute(action="reset_circuit_breaker", human_veto_override_token="valid-token-for-human-veto-1234")
    assert reset_res.success is True
