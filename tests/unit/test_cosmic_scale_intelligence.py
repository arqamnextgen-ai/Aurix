"""Unit tests for Milestone 50: Infinite Horizons & Cosmic-Scale Intelligence."""

import pytest

from aurix.cosmic.interstellar_bridge import (
    CelestialNodeLocation,
    DelayTolerantInterstellarBridge,
)
from aurix.cosmic.post_scarcity_engine import (
    CivilizationalSector,
    PostScarcityEngine,
)
from aurix.cosmic.cosmic_mesh import (
    CosmicIntelligenceTier,
    CosmicOperatingIntelligenceMesh,
    ExobiologyPreservationGovernor,
)
from aurix.cosmic.horizon_orchestrator import (
    CosmicMissionObjective,
    InfiniteHorizonMissionOrchestrator,
)
from aurix.tools.cosmic_ops_tool import AurixCosmicOpsTool
from aurix.tools.base import ToolRequest


def test_interstellar_bridge_relativistic_dtn():
    bridge = DelayTolerantInterstellarBridge()

    # Relativistic Lorentz gamma factor verification
    gamma_rest = bridge.calculate_lorentz_gamma(0.0)
    assert gamma_rest == 1.0

    gamma_05 = bridge.calculate_lorentz_gamma(0.5)
    assert round(gamma_05, 4) == 1.1547

    gamma_08 = bridge.calculate_lorentz_gamma(0.8)
    assert round(gamma_08, 4) == 1.6667

    # Light travel time check (Earth to Mars > 700s, Earth to Alpha Centauri > 1e8s)
    mars_light_sec = bridge.calculate_one_way_light_time_seconds(
        CelestialNodeLocation.EARTH_ORBITAL_RING,
        CelestialNodeLocation.MARS_COLONY_RELAY,
    )
    assert mars_light_sec > 700.0

    alpha_cen_light_sec = bridge.calculate_one_way_light_time_seconds(
        CelestialNodeLocation.EARTH_ORBITAL_RING,
        CelestialNodeLocation.ALPHA_CENTAURI_EXPEDITION,
    )
    assert alpha_cen_light_sec > 1.3e8

    # Dispatch bundle with relativistic velocity ratio 0.2c
    bundle = bridge.create_and_dispatch_bundle(
        source=CelestialNodeLocation.EARTH_ORBITAL_RING,
        destination=CelestialNodeLocation.MARS_COLONY_RELAY,
        payload={"directive": "coordinate_surface_rover_telemetry"},
        velocity_ratio=0.2,
    )

    assert bundle.bundle_id.startswith("bundle-")
    assert bundle.status == "QUEUED_FOR_PROPAGATION"
    assert bundle.lorentz_gamma > 1.0

    # Route and deliver bundle
    ok, report = bridge.route_and_deliver_bundle(bundle.bundle_id)
    assert ok is True
    assert report["status"] == "DELIVERED_AND_VERIFIED"
    assert len(report["route_hops"]) >= 2
    assert report["lorentz_gamma"] > 1.0

    # Link telemetry
    telem = bridge.get_link_telemetry()
    assert telem["active_relays_count"] == len(CelestialNodeLocation)
    assert telem["delivered_bundles"] == 1


def test_post_scarcity_engine_and_kardashev_scale():
    engine = PostScarcityEngine()

    cap = engine.get_current_harvest_capacity()
    assert cap["harvest_power_watts"] > 0.0
    assert cap["harvest_power_exawatts"] > 100.0
    assert cap["kardashev_scale"] >= 1.4

    # Solve zero-marginal-cost equilibrium
    plan = engine.solve_resource_equilibrium()
    assert plan.equilibrium_achieved is True
    assert plan.thermodynamic_entropy_ratio < 0.05
    assert len(plan.sector_allocations_watts) == 5
    assert "graphene_and_carbon_nanotubes" in plan.materials_synthesized_tons
    assert plan.materials_synthesized_tons["graphene_and_carbon_nanotubes"] > 1.0e7


def test_exobiology_preservation_governor():
    governor = ExobiologyPreservationGovernor()

    # Normal low-impact celestial operation
    ok_normal, _ = governor.verify_celestial_action(
        action_name="Lagrange Station Attitude Adjustment",
        target_location=CelestialNodeLocation.LAGRANGE_L2_OUTPOST,
        estimated_environmental_impact=0.1,
    )
    assert ok_normal is True

    # High-impact operation without proof must fail
    ok_high_fail, reason_fail = governor.verify_celestial_action(
        action_name="Asteroid Orbital Redirection",
        target_location=CelestialNodeLocation.KUIPER_BELT_HUB,
        estimated_environmental_impact=0.98,
        formal_proof_hash=None,
    )
    assert ok_high_fail is False
    assert "formal containment proof" in reason_fail

    # Biosignature detected without proof must fail (Prime Directive)
    ok_bio_fail, reason_bio = governor.verify_celestial_action(
        action_name="Exoplanet Soil Sampling",
        target_location=CelestialNodeLocation.ALPHA_CENTAURI_EXPEDITION,
        estimated_environmental_impact=0.4,
        biosignature_detected=True,
        formal_proof_hash=None,
    )
    assert ok_bio_fail is False
    assert "indigenous biosignatures" in reason_bio

    # Biosignature detected WITH valid proof succeeds
    ok_bio_pass, _ = governor.verify_celestial_action(
        action_name="Exoplanet Soil Sampling",
        target_location=CelestialNodeLocation.ALPHA_CENTAURI_EXPEDITION,
        estimated_environmental_impact=0.4,
        biosignature_detected=True,
        formal_proof_hash="7f83b1657ff1fc53b92dc18148a1d65d",
    )
    assert ok_bio_pass is True

    # Engage cosmic quarantine
    governor.engage_cosmic_quarantine("Suspected non-terrestrial microbial spore detection.")
    assert governor.is_quarantine_engaged is True

    # Action blocked while quarantine active
    blocked, b_msg = governor.verify_celestial_action(
        action_name="Routine probe relay",
        target_location=CelestialNodeLocation.LUNAR_GATEWAY,
        estimated_environmental_impact=0.01,
    )
    assert blocked is False
    assert "Cosmic Quarantine is ACTIVE" in b_msg

    # Lift quarantine with verified human auth token
    lift_ok, _ = governor.lift_cosmic_quarantine("human-sovereign-cosmic-override-998877")
    assert lift_ok is True
    assert governor.is_quarantine_engaged is False


def test_infinite_horizon_mission_orchestrator():
    mesh = CosmicOperatingIntelligenceMesh()
    orchestrator = InfiniteHorizonMissionOrchestrator(mesh=mesh)

    mission = orchestrator.synthesize_cosmic_mission(
        objective=CosmicMissionObjective.EXOPLANET_BIOSIGNATURE_SURVEY,
        macro_vision="Map exoplanetary atmospheres in the habitable zone of Proxima Centauri.",
    )

    assert mission.mission_id.startswith("cosmic-mission-")
    assert len(mission.subtasks) == 4
    assert mission.overall_progress == 0.0

    # Execute stage under verified exobiology conditions
    res = orchestrator.execute_governed_mission_stage(
        mission_id=mission.mission_id,
        biosignature_detected=False,
    )
    assert res["success"] is True
    assert res["dispatched_subtasks"] == 4
    assert res["current_progress"] == 1.0
    assert res["mission_status"] == "COMPLETED"


def test_cosmic_ops_tool_gateway():
    tool = AurixCosmicOpsTool()

    # Dry-run
    dry_req = ToolRequest(tool_name=tool.name, arguments={"action": "synthesize_cosmic_mission"}, dry_run=True)
    res_dry = tool.execute(request=dry_req)
    assert res_dry.success is True
    assert res_dry.dry_run is True

    # Get cosmic telemetry
    res_telem = tool.execute(action="get_cosmic_telemetry")
    assert res_telem.success is True
    assert res_telem.output["total_celestial_nodes"] >= 500000
    assert res_telem.output["dyson_harvest_exawatts"] > 100.0

    # Dispatch deep space bundle
    res_bundle = tool.execute(
        action="dispatch_deep_space_bundle",
        source="earth_orbital_ring",
        destination="mars_colony_relay",
        payload={"data": "test_ping"},
        velocity_ratio=0.1,
    )
    assert res_bundle.success is True
    assert res_bundle.output["status"] == "DELIVERED_AND_VERIFIED"

    # Solve post-scarcity allocation
    res_alloc = tool.execute(action="solve_post_scarcity_allocation")
    assert res_alloc.success is True
    assert res_alloc.output["equilibrium_achieved"] is True

    # Verify exobiology preservation
    res_bio = tool.execute(
        action="verify_exobiology_preservation",
        action_name="survey_alpha_cen",
        target_location="alpha_centauri_expedition",
        estimated_environmental_impact=0.2,
        biosignature_detected=False,
    )
    assert res_bio.success is True
    assert res_bio.output["aligned"] is True

    # Full cosmic ops cycle fallback
    res_full = tool.execute()
    assert res_full.success is True
    assert res_full.output["cycle"] == "FULL_COSMIC_OPS_CYCLE"
