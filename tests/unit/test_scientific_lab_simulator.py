"""Unit tests for Milestone 46: Open-Ended Scientific Discovery & Autonomous Laboratory Simulator."""

import pytest

from aurix.scilab.hypothesis_generator import (
    AutonomousHypothesisGenerator,
    ScientificDomain,
    ScientificHypothesis,
)
from aurix.scilab.lab_simulator import (
    DigitalWetLabSimulator,
    LabActionType,
    RoboticProtocolSpecification,
    SimulatedExperimentResult,
)
from aurix.tools.scilab_tool import AurixSciLabTool
from aurix.tools.base import ToolRequest


def test_hypothesis_generation_and_matrix_design():
    """Verifies autonomous scientific hypothesis synthesis and parameter sweep design."""
    gen = AutonomousHypothesisGenerator("test-generator")
    hyp = gen.generate_hypothesis(
        domain=ScientificDomain.MOLECULAR_PHARMACOLOGY,
        target_entity="Kinase-Receptor-XR7",
        observed_anomaly="Allosteric stabilization",
    )

    assert hyp.hypothesis_id.startswith("hyp-mole-")
    assert hyp.domain == ScientificDomain.MOLECULAR_PHARMACOLOGY
    assert "Kinase-Receptor-XR7" in hyp.core_conjecture
    assert len(hyp.independent_variables) == 3
    assert len(hyp.dependent_variables) == 3
    assert len(hyp.experimental_matrix) == 4
    assert hyp.novelty_score >= 0.85


def test_robotic_protocol_compilation():
    """Verifies compilation from hypothesis to discrete robotic liquid handling steps."""
    gen = AutonomousHypothesisGenerator("test-generator")
    hyp = gen.generate_hypothesis()
    sim = DigitalWetLabSimulator("test-simulator")

    proto = sim.compile_robotic_protocol(hyp)

    assert proto.protocol_id.startswith("proto-hyp-")
    assert len(proto.steps) >= 4
    assert proto.steps[0].action == LabActionType.LIQUID_ASPIRATE
    assert proto.steps[1].action == LabActionType.LIQUID_DISPENSE
    assert proto.estimated_runtime_min > 0.0
    assert len(proto.required_reagents) >= 3


def test_digital_wetlab_reaction_simulation_supported():
    """Verifies that favorable experimental conditions yield statistically significant support."""
    gen = AutonomousHypothesisGenerator("test-generator")
    hyp = gen.generate_hypothesis()
    sim = DigitalWetLabSimulator("test-simulator")
    proto = sim.compile_robotic_protocol(hyp)

    res = sim.simulate_experiment(hyp, proto)

    assert res.verdict == "SUPPORTED"
    assert res.p_value < 0.05
    assert res.effect_size > 1.0
    assert len(res.condition_results) == len(hyp.experimental_matrix)
    # Check that highest dose achieved significant inhibition
    high_dose = res.condition_results[-1]
    assert high_dose["inhibition_pct"] >= 60.0


def test_digital_wetlab_reaction_simulation_falsified():
    """Verifies that an ineffective drug candidate properly triggers FALSIFIED verdict."""
    hyp = ScientificHypothesis(
        hypothesis_id="hyp-ineffective-01",
        domain=ScientificDomain.BIOCHEMISTRY,
        core_conjecture="Inert compound causes phosphorylation inhibition.",
        independent_variables=["dose"],
        dependent_variables=["inhibition"],
        falsification_criteria="Inhibition < 25%",
        prior_citations=[],
        novelty_score=0.5,
        experimental_matrix=[
            {"condition_id": "C1", "ligand_uM": 0.001, "temp_c": 37.0},
            {"condition_id": "C2", "ligand_uM": 0.002, "temp_c": 37.0},
        ],
    )
    sim = DigitalWetLabSimulator("test-simulator")
    proto = sim.compile_robotic_protocol(hyp)

    res = sim.simulate_experiment(hyp, proto)

    assert res.verdict == "FALSIFIED"
    assert res.p_value >= 0.05


def test_universal_tool_gateway_scilab_adapter():
    """Verifies Universal Tool Gateway execution for scilab_core."""
    tool = AurixSciLabTool()

    # Dry-run
    dry_req = ToolRequest(tool_name="scilab_core", arguments={"action": "full_discovery_cycle"}, dry_run=True)
    dry_res = tool.execute(dry_req)
    assert dry_res.success is True
    assert dry_res.output["status"] == "DRY_RUN_PERMITTED"

    # Full discovery cycle
    full_req = ToolRequest(tool_name="scilab_core", arguments={"action": "full_discovery_cycle"})
    full_res = tool.execute(full_req)
    assert full_res.success is True
    assert full_res.output["cycle_status"] == "SCIENTIFIC_DISCOVERY_CYCLE_COMPLETE"
    assert full_res.output["verdict"] == "SUPPORTED"
    assert full_res.output["statistical_p_value"] < 0.05
