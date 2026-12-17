#!/usr/bin/env python3
"""Milestone 46 Demonstration Script: Open-Ended Scientific Discovery & Autonomous Lab Simulator.

Demonstrates autonomous scientific hypothesis generation, multi-variable experimental matrix design,
robotic liquid handling protocol compilation, digital wet-lab reaction kinetics simulation,
and hypothesis falsification verification.
"""

from __future__ import annotations

import os
import sys
import time

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from aurix.scilab.hypothesis_generator import (
    AutonomousHypothesisGenerator,
    ScientificDomain,
)
from aurix.scilab.lab_simulator import DigitalWetLabSimulator
from aurix.tools.scilab_tool import AurixSciLabTool
from aurix.tools.base import ToolRequest


def run_demo() -> None:
    start_time = time.perf_counter()
    print("\n" + "=" * 80)
    print(" AURIX MILESTONE 46: OPEN-ENDED SCIENTIFIC DISCOVERY & LAB SIMULATOR")
    print("=" * 80 + "\n")

    # STAGE 1: Scientific Hypothesis Formulation
    print("#" * 70)
    print(" [STAGE 1] Cross-Disciplinary Literature Ingestion & Hypothesis Synthesis")
    print("#" * 70 + "\n")

    generator = AutonomousHypothesisGenerator("planetary-scilab-01")
    hyp = generator.generate_hypothesis(
        domain=ScientificDomain.MOLECULAR_PHARMACOLOGY,
        target_entity="Kinase-Receptor-XR7",
        observed_anomaly="Allosteric conformational stabilization under thermal stress",
    )
    print(f"[*] Generated Hypothesis ID : {hyp.hypothesis_id} | Domain: {hyp.domain.value}")
    print(f"    - Core Conjecture       : {hyp.core_conjecture}")
    print(f"    - Novelty Metric Score  : {hyp.novelty_score * 100:.1f}%")
    print(f"    - Independent Variables : {hyp.independent_variables}")
    print(f"    - Dependent Variables   : {hyp.dependent_variables}")
    print(f"    - Falsification Bound   : {hyp.falsification_criteria}")

    # STAGE 2: Experimental Sweep Matrix Design
    print("\n" + "#" * 70)
    print(" [STAGE 2] Multi-Variable Experimental Sweep Matrix")
    print("#" * 70 + "\n")

    print(f"[*] Designed Experimental Sweep Matrix ({len(hyp.experimental_matrix)} conditions):")
    for cond in hyp.experimental_matrix:
        print(f"    - Condition [{cond['condition_id']:<12}] -> Ligand: {cond['ligand_uM']:<5} uM | Temp: {cond['temp_c']} C | pH: {cond['ph']}")

    # STAGE 3: Robotic Protocol Compilation
    print("\n" + "#" * 70)
    print(" [STAGE 3] Robotic Protocol Compilation (Liquid Handler & Instrument Deck)")
    print("#" * 70 + "\n")

    simulator = DigitalWetLabSimulator("planetary-wetlab-01")
    protocol = simulator.compile_robotic_protocol(hyp)
    print(f"[*] Compiled Robotic Protocol : {protocol.protocol_id}")
    print(f"    - Protocol Name           : {protocol.name}")
    print(f"    - Total Hardware Steps    : {len(protocol.steps)} steps")
    print(f"    - Estimated Assay Runtime : {protocol.estimated_runtime_min} minutes")
    print(f"    - Reagent Manifest        : {protocol.required_reagents}")

    for s in protocol.steps:
        detail = f"{s.volume_ul} uL -> {s.target_vial_id}" if s.volume_ul > 0 else f"{s.duration_sec}s @ {s.temperature_c} C"
        print(f"      Step {s.step_index}: [{s.action.value:<18}] {detail}")

    # STAGE 4: Digital Wet-Lab Reaction Simulation
    print("\n" + "#" * 70)
    print(" [STAGE 4] Sandbox Biochemical Reaction Kinetics & Falsification Check")
    print("#" * 70 + "\n")

    exp_res = simulator.simulate_experiment(hyp, protocol)
    print(f"[*] Experiment Execution ID  : {exp_res.experiment_id}")
    print(f"    - Verdict Reached        : {exp_res.verdict}")
    print(f"    - Statistical p-value    : {exp_res.p_value} (Threshold p < 0.05)")
    print(f"    - Effect Size (Cohen's d): {exp_res.effect_size}")
    print(f"    - Summary Findings       : {exp_res.summary_findings}")

    print("\n    Assay Optical Readouts across Sweep:")
    for cr in exp_res.condition_results:
        print(f"      Condition {cr['condition_id']:<12} | Inhibition: {cr['inhibition_pct']:>5}% | OD450: {cr['optical_absorbance_od450']} | Rate: {cr['kinetic_rate_umol_sec']} umol/s")

    # STAGE 5: Universal Tool Gateway Integration
    print("\n" + "#" * 70)
    print(" [STAGE 5] Universal Tool Gateway Invocation: Full Discovery Cycle")
    print("#" * 70 + "\n")

    tool = AurixSciLabTool(generator=generator, simulator=simulator)
    req = ToolRequest(tool_name="scilab_core", arguments={"action": "full_discovery_cycle"})
    tool_res = tool.execute(req)

    print(f"    Gateway Tool Execution   : {'SUCCESS' if tool_res.success else 'FAILED'}")
    print(f"    Tool Identifier          : {tool.name}")
    print(f"    Risk Tier                : {tool.risk_tier.value}")
    print(f"    Discovered Hypothesis    : {tool_res.output['hypothesis_id']}")
    print(f"    Validation Verdict       : {tool_res.output['verdict']}")
    print(f"    Execution Latency        : {tool_res.execution_time_ms:.2f} ms")

    elapsed = (time.perf_counter() - start_time) * 1000.0
    print("\n" + "=" * 80)
    print(f" MILESTONE 46 DEMONSTRATION COMPLETED SUCCESSFULLY IN {elapsed:.2f} ms")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    run_demo()
