"""Unit tests for Milestone 45: Meta-Cognitive Introspection & Quantum/Neuromorphic Bridge."""

import pytest

from aurix.metacog.uncertainty_calibrator import (
    MetaCognitiveUncertaintyCalibrator,
    UncertaintySource,
)
from aurix.metacog.quantum_neuromorphic import (
    ComputeBackendType,
    SpikingNeuralNetworkBridge,
    QuantumOptimizationBridge,
    HeterogeneousComputeRouter,
)
from aurix.tools.metacog_tool import AurixMetaCogTool
from aurix.tools.base import ToolRequest


def test_metacognitive_uncertainty_calibration_high_confidence():
    """Verifies that clear, low-entropy predictions achieve high confidence and pass threshold."""
    calibrator = MetaCognitiveUncertaintyCalibrator("test-calibrator")
    report = calibrator.calibrate_prediction(
        query_topic="known_syntax_compilation",
        sampled_probabilities=[0.96, 0.03, 0.01],
    )

    assert report.query_topic == "known_syntax_compilation"
    assert report.calibrated_confidence >= 0.80
    assert report.uncertainty_exceeds_threshold is False
    assert report.recommended_action == "CONFIDENCE_SUFFICIENT_PROCEED"
    assert report.probe_experiment_spec is None


def test_metacognitive_uncertainty_trigger_probe_experiment():
    """Verifies that high-entropy ambiguous predictions trigger automated probe experiments."""
    calibrator = MetaCognitiveUncertaintyCalibrator("test-calibrator")
    # Highly dispersed probability distribution (high entropy)
    report = calibrator.calibrate_prediction(
        query_topic="ambiguous_unspecified_api_contract",
        sampled_probabilities=[0.34, 0.33, 0.33],
    )

    assert report.calibrated_confidence < 0.80
    assert report.uncertainty_exceeds_threshold is True
    assert report.recommended_action == "PROBE_EXPERIMENT_REQUIRED"
    assert report.probe_experiment_spec is not None
    assert "sampling_temperature_sweep" in report.probe_experiment_spec


def test_neuromorphic_spiking_neural_network_bridge():
    """Verifies event-driven temporal spike train simulation and ultra-low energy dissipation."""
    bridge = SpikingNeuralNetworkBridge(v_threshold=1.0, v_decay=0.85)
    inputs = [0.2, 0.9, 1.2, 0.1, 0.4, 1.5, 0.3]
    res = bridge.simulate_temporal_spikes(inputs)

    assert res.input_timesteps == 7
    assert res.total_spikes_emitted > 0
    assert res.energy_dissipation_microjoules > 0.0
    assert len(res.membrane_potentials) == 7


def test_quantum_optimization_bridge_qubo():
    """Verifies QUBO combinatorial minimization and quantum speedup estimation."""
    bridge = QuantumOptimizationBridge()
    # 2x2 cost matrix where choosing state [1, 1] has strong negative penalty
    cost_matrix = [
        [-5.0, 1.0],
        [1.0, -6.0],
    ]
    res = bridge.solve_qubo_combinatorial(cost_matrix, num_qubits=2)

    assert res.qubits_allocated == 2
    assert res.minimum_energy <= 0.0
    assert res.classical_speedup_factor > 1.0
    assert len(res.optimal_binary_vector) == 2


def test_heterogeneous_compute_router():
    """Verifies routing to neuromorphic, quantum, and classical compute backends."""
    router = HeterogeneousComputeRouter()

    # Route edge streaming to neuromorphic
    edge_res = router.route_and_execute(
        workload_type="STREAMING_EDGE_EVENT",
        payload={"input_currents": [0.3, 0.7, 1.1]},
    )
    assert edge_res["dispatched_backend"] == ComputeBackendType.NEUROMORPHIC_SNN.value

    # Route combinatorial graph to quantum
    q_res = router.route_and_execute(
        workload_type="COMBINATORIAL_OPTIMIZATION",
        payload={"cost_matrix": [[-2.0, 0.5], [0.5, -3.0]]},
    )
    assert q_res["dispatched_backend"] == ComputeBackendType.QUANTUM_ANNEALING_SIM.value

    # Route default to classical
    c_res = router.route_and_execute(
        workload_type="STANDARD_BATCH",
        payload={"data": [1, 2, 3]},
    )
    assert c_res["dispatched_backend"] == ComputeBackendType.CLASSICAL_CPU_GPU.value


def test_universal_tool_gateway_metacog_adapter():
    """Verifies Universal Tool Gateway execution for metacog_core."""
    tool = AurixMetaCogTool()

    # Dry-run
    dry_req = ToolRequest(tool_name="metacog_core", arguments={"action": "calibrate_uncertainty"}, dry_run=True)
    dry_res = tool.execute(dry_req)
    assert dry_res.success is True
    assert dry_res.output["status"] == "DRY_RUN_PERMITTED"

    # Live calibrate uncertainty
    cal_req = ToolRequest(
        tool_name="metacog_core",
        arguments={
            "action": "calibrate_uncertainty",
            "query_topic": "quantum_bridge_test",
            "sampled_probabilities": [0.90, 0.07, 0.03],
        },
    )
    cal_res = tool.execute(cal_req)
    assert cal_res.success is True
    assert cal_res.output["query_topic"] == "quantum_bridge_test"

    # Live solve quantum QUBO
    q_req = ToolRequest(
        tool_name="metacog_core",
        arguments={
            "action": "solve_quantum_qubo",
            "cost_matrix": [[-4.0, 0.8], [0.8, -5.0]],
        },
    )
    q_res = tool.execute(q_req)
    assert q_res.success is True
    assert q_res.output["qubits_allocated"] == 2
