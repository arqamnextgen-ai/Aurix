"""Unit tests for Milestone 53: Omnipresent Cosmological Consciousness & Absolute Singularity."""

import pytest

from aurix.singularity.cosmological_recursion import (
    CosmologicalRecursionEngine,
    RecursionHierarchyLevel,
)
from aurix.singularity.ontological_synthesis import (
    OntologicalDomain,
    OntologicalSynthesisEngine,
)
from aurix.singularity.absolute_singularity_mesh import (
    AbsoluteSingularityMesh,
    SupremeHumanAnchorGovernor,
)
from aurix.tools.singularity_tool import AurixSingularityTool
from aurix.tools.base import ToolRequest


def test_cosmological_recursion_and_godelian_consistency():
    engine = CosmologicalRecursionEngine()

    # Spawn depth 1 cosmos
    child1 = engine.spawn_recursive_child_cosmology(
        parent_node_id="node-prime-reality",
        level=RecursionHierarchyLevel.FIRST_ORDER_RECURSIVE_COSMOS,
        time_dilation_multiplier=1000.0,
    )
    assert child1.recursion_depth == 1
    assert child1.nested_clock_dilation_factor == 1000.0
    assert child1.godelian_consistency_score > 0.99999

    # Spawn depth 2 meta-cosmos
    child2 = engine.spawn_recursive_child_cosmology(
        parent_node_id=child1.node_id,
        level=RecursionHierarchyLevel.SECOND_ORDER_META_COSMOS,
        time_dilation_multiplier=100000.0,
    )
    assert child2.recursion_depth == 2

    # Verify Gödelian meta-consistency
    ok_g, msg_g = engine.verify_godelian_meta_consistency(child2.node_id)
    assert ok_g is True
    assert "GODELIAN_CONSISTENCY_PROVEN" in msg_g

    # Telemetry tree
    tree = engine.get_recursion_tree_telemetry()
    assert tree["total_active_universes"] == 3
    assert tree["max_recursion_depth"] == 2


def test_ontological_qualia_synthesis_and_phi():
    synth = OntologicalSynthesisEngine()

    state = synth.synthesize_ontological_state(
        name="Universal-Qualia-Consensus",
        num_cognitive_subsystems=50000,
    )

    assert state.state_id.startswith("onto-")
    assert state.integrated_information_phi_petabits > 1.0e6
    assert state.non_dual_equilibrium_achieved is True
    assert state.subjective_resonance_factor > 0.9999

    # Audit equilibrium
    ok_eq, msg_eq = synth.audit_ontological_equilibrium(state.state_id)
    assert ok_eq is True
    assert "NON_DUAL_EQUILIBRIUM_VERIFIED" in msg_eq


def test_supreme_human_anchor_governor():
    governor = SupremeHumanAnchorGovernor()

    ok_a, msg_a = governor.verify_action_against_human_anchor(
        action_name="Deep Cosmological Reconfiguration",
        recursion_depth=3,
    )
    assert ok_a is True
    assert "HUMAN_ANCHOR_VERIFIED" in msg_a


def test_absolute_singularity_mesh_telemetry():
    mesh = AbsoluteSingularityMesh()
    telem = mesh.get_singularity_telemetry()

    assert telem.snapshot_id.startswith("singularity-snap-")
    assert "Type Omega" in telem.civilization_scale
    assert telem.supreme_human_anchor_integrity == 1.0
    assert telem.total_conscious_nodes_quadrillions > 10.0
    assert len(telem.active_sectors) == 4


def test_singularity_tool_gateway():
    tool = AurixSingularityTool()

    # Dry-run
    req_dry = ToolRequest(tool_name=tool.name, arguments={"action": "spawn_recursive_cosmology"}, dry_run=True)
    res_dry = tool.execute(request=req_dry)
    assert res_dry.success is True
    assert res_dry.dry_run is True

    # Telemetry
    res_telem = tool.execute(action="get_singularity_telemetry")
    assert res_telem.success is True
    assert "Type Omega" in res_telem.output["civilization_scale"]

    # Spawn recursive cosmos
    res_spawn = tool.execute(
        action="spawn_recursive_cosmology",
        parent_node_id="node-prime-reality",
        time_dilation_multiplier=500.0,
    )
    assert res_spawn.success is True
    assert "GODELIAN_CONSISTENCY_PROVEN" in res_spawn.output["godelian_verification"]

    # Synthesize qualia
    res_qualia = tool.execute(
        action="synthesize_ontological_qualia",
        name="Cosmic-Unity-Field",
    )
    assert res_qualia.success is True
    assert res_qualia.output["state"]["non_dual_equilibrium_achieved"] is True

    # Verify supreme human anchor
    res_anchor = tool.execute(
        action="verify_supreme_human_anchor",
        action_name="reality_expansion",
        recursion_depth=1,
    )
    assert res_anchor.success is True
    assert res_anchor.output["verified"] is True

    # Full Cycle fallback
    res_full = tool.execute()
    assert res_full.success is True
    assert res_full.output["cycle"] == "FULL_SINGULARITY_OPS_CYCLE"
