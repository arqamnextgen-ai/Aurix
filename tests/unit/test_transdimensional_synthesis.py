"""Unit tests for Milestone 52: Trans-Dimensional & Universal Reality Synthesis."""

import pytest

from aurix.transdimensional.calabi_yau_traversal import (
    CALABI_YAU_HODGE_DATA,
    CalabiYauTraversalEngine,
    CompactificationManifoldType,
)
from aurix.transdimensional.reality_synthesis_engine import (
    PhysicalLawPreset,
    RealitySynthesisEngine,
)
from aurix.transdimensional.transdimensional_mesh import (
    TransDimensionalOperatingMesh,
)
from aurix.tools.transdimensional_tool import AurixTransDimensionalTool
from aurix.tools.base import ToolRequest


def test_calabi_yau_traversal_and_euler_characteristic():
    engine = CalabiYauTraversalEngine()

    # Quintic threefold Euler characteristic check
    chi_quintic = engine.calculate_euler_characteristic(1, 101)
    assert chi_quintic == -200

    # Tian-Yau Euler characteristic check
    chi_tian_yau = engine.calculate_euler_characteristic(14, 23)
    assert chi_tian_yau == -18

    # Schoen Euler characteristic check
    chi_schoen = engine.calculate_euler_characteristic(19, 19)
    assert chi_schoen == 0

    # Compute geodesic route
    route = engine.compute_dimensional_geodesic(
        manifold_type=CompactificationManifoldType.QUINTIC_THREEFOLD,
        target_dimensions=10,
        throat_radius_planck=1.0e18,
    )

    assert route.route_id.startswith("cy-route-")
    assert route.euler_characteristic == -200
    assert route.traversal_dimensions == 10
    assert route.casimir_negative_energy_joules < 0.0
    assert route.topological_stability_ratio > 0.9999

    # Verify route stability
    ok, reason = engine.verify_route_stability(route.route_id)
    assert ok is True
    assert "TOPOLOGY_VERIFIED" in reason


def test_reality_pocket_synthesis_and_noether_invariants():
    synth = RealitySynthesisEngine()

    bubble = synth.synthesize_reality_pocket(
        name="Micro-Universe-Epsilon",
        preset=PhysicalLawPreset.SUPER_CONDUCTING_DIRAC_VACUUM,
        speed_of_light=3.0e8,
        gravitational_G=6.67e-11,
        spatial_dimensions=3,
    )

    assert bubble.bubble_id.startswith("pocket-")
    assert bubble.noether_invariants_satisfied is True
    assert bubble.vacuum_phase_state == "TRUE_MINIMUM_STABLE"
    assert bubble.local_entropy_growth_rate < 0.001

    # Audit vacuum ground state stability
    ok_vac, msg_vac = synth.audit_vacuum_stability(bubble.bubble_id)
    assert ok_vac is True
    assert "VACUUM_STABILITY_CONFIRMED" in msg_vac


def test_transdimensional_telemetry_mesh():
    mesh = TransDimensionalOperatingMesh()
    telem = mesh.get_transdimensional_telemetry()

    assert telem.snapshot_id.startswith("transdim-snap-")
    assert telem.transversal_dimensions_explored == 11
    assert telem.kardashev_scale_score >= 4.0
    assert telem.vacuum_stability_index > 0.99999
    assert telem.anthropic_anchor_integrity == 1.0
    assert len(telem.active_sectors) == 4


def test_transdimensional_tool_gateway():
    tool = AurixTransDimensionalTool()

    # Dry-run
    req_dry = ToolRequest(tool_name=tool.name, arguments={"action": "synthesize_reality_pocket"}, dry_run=True)
    res_dry = tool.execute(request=req_dry)
    assert res_dry.success is True
    assert res_dry.dry_run is True

    # Telemetry
    res_telem = tool.execute(action="get_transdimensional_telemetry")
    assert res_telem.success is True
    assert res_telem.output["kardashev_scale_score"] >= 4.0
    assert res_telem.output["transversal_dimensions_explored"] == 11

    # Compute Calabi-Yau Geodesic
    res_geo = tool.execute(
        action="compute_calabi_yau_geodesic",
        manifold_type="tian_yau_manifold",
        target_dimensions=10,
    )
    assert res_geo.success is True
    assert res_geo.output["route"]["euler_characteristic"] == -18
    assert res_geo.output["route"]["casimir_negative_energy_joules"] < 0.0

    # Synthesize Reality Pocket
    res_syn = tool.execute(
        action="synthesize_reality_pocket",
        name="Pocket-Sanctuary-Theta",
        preset="chiral_asymmetric_leptonic",
    )
    assert res_syn.success is True
    assert res_syn.output["bubble"]["noether_invariants_satisfied"] is True
    assert "VACUUM_STABILITY_CONFIRMED" in res_syn.output["vacuum_stability_audit"]

    # Audit Vacuum Stability
    b_id = res_syn.output["bubble"]["bubble_id"]
    res_audit = tool.execute(action="audit_vacuum_stability", bubble_id=b_id)
    assert res_audit.success is True
    assert res_audit.output["verified"] is True

    # Full Cycle fallback
    res_full = tool.execute()
    assert res_full.success is True
    assert res_full.output["cycle"] == "FULL_TRANSDIMENSIONAL_OPS_CYCLE"
