#!/usr/bin/env python3
"""Milestone 45 Demonstration Script: Meta-Cognitive Introspection & Quantum/Neuromorphic Bridge.

Demonstrates meta-cognitive uncertainty calibration, automated probe experiments,
event-driven neuromorphic spiking neural network (SNN) simulation, and
quantum combinatorial optimization (QUBO) acceleration.
"""

from __future__ import annotations

import os
import sys
import time

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from aurix.metacog.uncertainty_calibrator import MetaCognitiveUncertaintyCalibrator
from aurix.metacog.quantum_neuromorphic import (
    SpikingNeuralNetworkBridge,
    QuantumOptimizationBridge,
    HeterogeneousComputeRouter,
)
from aurix.tools.metacog_tool import AurixMetaCogTool
from aurix.tools.base import ToolRequest


def run_demo() -> None:
    start_time = time.perf_counter()
    print("\n" + "=" * 80)
    print(" AURIX MILESTONE 45: META-COGNITIVE INTROSPECTION & QUANTUM BRIDGE")
    print("=" * 80 + "\n")

    # STAGE 1: High-Confidence Epistemic Calibration
    print("#" * 70)
    print(" [STAGE 1] Meta-Cognitive Introspection: Peaked Decisive Prediction")
    print("#" * 70 + "\n")

    calibrator = MetaCognitiveUncertaintyCalibrator("planetary-metacog-01")
    rep_high = calibrator.calibrate_prediction(
        query_topic="deterministic_type_safety_verification",
        sampled_probabilities=[0.97, 0.02, 0.01],
    )
    print(f"[*] Audited Query Topic      : {rep_high.query_topic}")
    print(f"    - Calibrated Confidence  : {rep_high.calibrated_confidence * 100:.2f}%")
    print(f"    - Total Shannon Entropy  : {rep_high.total_entropy:.4f} nats")
    print(f"    - Primary Uncertainty    : {rep_high.primary_uncertainty_source.value}")
    print(f"    - Exceeds Threshold      : {rep_high.uncertainty_exceeds_threshold}")
    print(f"    - Recommended Action     : {rep_high.recommended_action}")

    # STAGE 2: Ambiguous Knowledge Gap & Probe Experiment Generation
    print("\n" + "#" * 70)
    print(" [STAGE 2] Epistemic Uncertainty Gap & Autonomous Probe Experiment")
    print("#" * 70 + "\n")

    rep_low = calibrator.calibrate_prediction(
        query_topic="novel_unseen_protocol_negotiation",
        sampled_probabilities=[0.35, 0.33, 0.32],
    )
    print(f"[*] Audited Query Topic      : {rep_low.query_topic}")
    print(f"    - Calibrated Confidence  : {rep_low.calibrated_confidence * 100:.2f}% (Action Floor: 80.0%)")
    print(f"    - Total Shannon Entropy  : {rep_low.total_entropy:.4f} nats")
    print(f"    - Primary Uncertainty    : {rep_low.primary_uncertainty_source.value}")
    print(f"    - Exceeds Threshold      : {rep_low.uncertainty_exceeds_threshold}")
    print(f"    - Recommended Action     : {rep_low.recommended_action}")
    if rep_low.probe_experiment_spec:
        print(f"    [+] Autonomous Probe Spec: {rep_low.probe_experiment_spec['hypothesis']}")
        print(f"        - Temperature Sweep  : {rep_low.probe_experiment_spec['sampling_temperature_sweep']}")
        print(f"        - Target Epistemic Drop: {rep_low.probe_experiment_spec['target_epistemic_reduction_pct']}%")

    # STAGE 3: Neuromorphic Spiking Neural Network (SNN) Simulation
    print("\n" + "#" * 70)
    print(" [STAGE 3] Neuromorphic LIF Spiking Simulation (Edge Anomaly Detection)")
    print("#" * 70 + "\n")

    snn_bridge = SpikingNeuralNetworkBridge(v_threshold=1.0, v_decay=0.85)
    event_currents = [0.3, 0.8, 1.2, 0.1, 0.5, 1.9, 0.2, 0.4, 1.4, 0.1]
    snn_res = snn_bridge.simulate_temporal_spikes(event_currents)
    print(f"[*] Simulation Identifier    : {snn_res.simulation_id}")
    print(f"    - Input Timesteps Ingested: {snn_res.input_timesteps}")
    print(f"    - Total Action Spikes    : {snn_res.total_spikes_emitted}")
    print(f"    - Mean Firing Rate       : {snn_res.mean_firing_rate_hz} Hz")
    print(f"    - Energy Dissipation     : {snn_res.energy_dissipation_microjoules:.4f} microjoules (uJ)")
    print(f"    - Edge Anomaly Triggered : {snn_res.anomaly_detected}")

    # STAGE 4: Quantum Optimization Bridge (QUBO)
    print("\n" + "#" * 70)
    print(" [STAGE 4] Quantum Annealing & QUBO Combinatorial Optimization")
    print("#" * 70 + "\n")

    q_bridge = QuantumOptimizationBridge()
    # 4-variable assignment cost matrix
    cost_matrix = [
        [-4.0,  1.5,  2.0,  0.5],
        [ 1.5, -5.0,  1.2,  0.8],
        [ 2.0,  1.2, -6.0,  1.1],
        [ 0.5,  0.8,  1.1, -4.5],
    ]
    q_res = q_bridge.solve_qubo_combinatorial(cost_matrix, num_qubits=4)
    print(f"[*] Quantum Job Identifier   : {q_res.job_id}")
    print(f"    - Qubits Allocated       : {q_res.qubits_allocated} qubits (Circuit Depth: {q_res.circuit_depth})")
    print(f"    - Optimal Binary Vector  : {q_res.optimal_binary_vector}")
    print(f"    - Minimum Energy Ground  : {q_res.minimum_energy:.4f}")
    print(f"    - Superposition Entropy  : {q_res.superposition_entropy:.4f}")
    print(f"    - Classical Speedup Ratio: {q_res.classical_speedup_factor}x acceleration")

    # STAGE 5: Universal Tool Gateway Integration
    print("\n" + "#" * 70)
    print(" [STAGE 5] Universal Tool Gateway Invocation & Heterogeneous Router")
    print("#" * 70 + "\n")

    router = HeterogeneousComputeRouter()
    tool = AurixMetaCogTool(calibrator=calibrator, router=router)

    req = ToolRequest(
        tool_name="metacog_core",
        arguments={
            "action": "dispatch_heterogeneous_job",
            "workload_type": "QUANTUM_ROUTING",
            "payload": {"cost_matrix": cost_matrix, "num_qubits": 4},
        },
    )
    t_res = tool.execute(req)
    print(f"    Gateway Tool Execution   : {'SUCCESS' if t_res.success else 'FAILED'}")
    print(f"    Tool Identifier          : {tool.name}")
    print(f"    Risk Tier                : {tool.risk_tier.value}")
    print(f"    Dispatched Backend       : {t_res.output['dispatched_backend']}")
    print(f"    Optimal Ground State     : {t_res.output['result']['optimal_binary_vector']}")
    print(f"    Execution Latency        : {t_res.execution_time_ms:.2f} ms")

    elapsed = (time.perf_counter() - start_time) * 1000.0
    print("\n" + "=" * 80)
    print(f" MILESTONE 45 DEMONSTRATION COMPLETED SUCCESSFULLY IN {elapsed:.2f} ms")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    run_demo()
