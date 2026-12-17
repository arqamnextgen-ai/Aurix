"""End-to-end demonstration script for Milestone 40: Advanced Intelligence Research Core.

Demonstrates the 5 core stages of the M40 engine:
1. Automated Algorithmic Discovery & AST Program Synthesis
2. Theoretical Deep Architecture Synthesis (Sparse MoE with Top-2 Expert Swarm)
3. Inter-Layer Dimensional Compatibility & MAC Computational Complexity Verification
4. Formal Symbolic Mathematical Theorem Proving & Deductive Soundness Verification (Q.E.D.)
5. Universal Tool Gateway Invocation & Verifiable Research Synthesis
"""

import json
import os
import sys
import time

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from aurix.research.algorithm_discoverer import (
    AutomatedAlgorithmDiscoverer,
    AlgorithmicParadigm,
)
from aurix.research.architecture_designer import (
    TheoreticalArchitectureDesigner,
    ArchitectureType,
)
from aurix.research.theorem_prover import (
    SymbolicTheoremProver,
    ProofSystem,
)
from aurix.tools.research_tool import AurixResearchTool


def print_banner(text: str) -> None:
    border = "=" * 80
    print(f"\n{border}")
    print(f" {text}")
    print(f"{border}\n")


def print_section(stage: int, title: str) -> None:
    print(f"\n{'#' * 70}")
    print(f" [STAGE {stage}] {title}")
    print(f"{'#' * 70}\n")


def run_demo() -> None:
    print_banner("AURIX MILESTONE 40: ADVANCED INTELLIGENCE RESEARCH CORE")
    start_total = time.perf_counter()

    # -------------------------------------------------------------------------
    # STAGE 1: Automated Algorithmic Discovery & Program Synthesis
    # -------------------------------------------------------------------------
    print_section(1, "Automated Algorithmic Discovery & Program Synthesis")
    discoverer = AutomatedAlgorithmDiscoverer()

    problem_spec = "Multi-tenant Pareto resource frontier optimization under capacity budgets"
    print(f"[*] Discovering optimal algorithm for: '{problem_spec}'...")

    algo = discoverer.discover_algorithm(
        problem_specification=problem_spec,
        target_paradigm=AlgorithmicParadigm.DYNAMIC_PROGRAMMING,
    )

    print(f"    Candidate Algorithm ID   : {algo.candidate_id}")
    print(f"    Discovered Algorithm Name: {algo.name}")
    print(f"    Algorithmic Paradigm     : [{algo.paradigm.value}]")
    print(f"    Asymptotic Complexity    : Time {algo.time_complexity} | Space {algo.space_complexity}")
    print(f"    Empirical Speedup Ratio  : {algo.empirical_speedup_ratio}x vs unoptimized baseline")
    print(f"    AST Syntax Verification  : {'PASSED (Valid Python AST)' if algo.is_ast_verified else 'FAILED'}")
    print("\n    Synthesized Implementation Snippet:")
    for line in algo.python_source.splitlines()[:10]:
        print(f"      {line}")
    print("      ...")

    # -------------------------------------------------------------------------
    # STAGE 2: Theoretical AI Model Architecture Synthesis
    # -------------------------------------------------------------------------
    print_section(2, "Theoretical AI Architecture Synthesis: Sparse MoE")
    designer = TheoreticalArchitectureDesigner()

    task_desc = "High-throughput sparse mixture-of-experts model for distributed cluster scheduling"
    print(f"[*] Designing custom deep neural topology for: '{task_desc}'...")

    arch = designer.design_architecture(
        target_task=task_desc,
        preferred_type=ArchitectureType.SPARSE_MIXTURE_OF_EXPERTS,
        base_hidden_dim=1024,
    )

    print(f"    Architecture Blueprint ID: {arch.arch_id}")
    print(f"    Architecture Name        : {arch.name}")
    print(f"    Architectural Family     : [{arch.architecture_type.value}]")
    print(f"    Estimated Parameter Scale: {arch.estimated_parameters:,} parameters")
    print(f"    Computational Complexity : {arch.computational_complexity_macs}")
    print(f"    Estimated Memory Footprint: {arch.memory_footprint_mb:.1f} MB")
    print("\n    Theoretical Inductive Biases:")
    for bias in arch.inductive_biases:
        print(f"      * {bias}")

    # -------------------------------------------------------------------------
    # STAGE 3: Dimensional Matrix Compatibility Verification
    # -------------------------------------------------------------------------
    print_section(3, "Inter-Layer Dimensional Compatibility Audit")
    print("[*] Auditing feed-forward matrix multiplication dimensions (M x K x N):")
    for layer in arch.topology:
        sparsity_info = f" (Sparsity: {layer.sparsity_ratio:.0%})" if layer.sparsity_ratio > 0 else ""
        print(f"    - [{layer.layer_type}] {layer.layer_id}: dim {layer.input_dim} -> {layer.output_dim} | Act: {layer.activation}{sparsity_info}")

    print(f"\n    Dimensional Compatibility Status: {'STRICTLY CONSISTENT' if arch.is_dimensionally_consistent else 'DIMENSIONAL MISMATCH'}")
    for note in arch.dimensional_audit_notes:
        print(f"    Audit Note: {note}")

    # -------------------------------------------------------------------------
    # STAGE 4: Formal Mathematical Theorem Proving (Q.E.D.)
    # -------------------------------------------------------------------------
    print_section(4, "Symbolic Mathematical Theorem Proving & Deduction")
    prover = SymbolicTheoremProver()

    theorem = "Byzantine Quorum Intersection Safety & Liveness Invariance"
    print(f"[*] Constructing formal deductive proof for theorem: '{theorem}'...")

    proof = prover.prove_theorem(theorem, proof_system=ProofSystem.INDUCTIVE_INVARIANTS)
    print(f"    Proof System Framework   : [{proof.proof_system.value}]")
    print(f"    Total Deductive Steps    : {proof.proof_length}")
    print(f"    Proof Soundness Status   : {'VALID & SOUND' if proof.is_valid_proof else 'INVALID'}")
    print(f"    Q.E.D. Guarantee         : {'ACHIEVED (Formal Invariant Proven)' if proof.qed else 'INCOMPLETE'}")

    print("\n    Step-by-Step Formal Deductions:")
    for step in proof.steps:
        premises_str = f" [from Step {step.premises}]" if step.premises else " [Axiomatic]"
        print(f"      Step {step.step_number}. ({step.rule.value}){premises_str}:")
        print(f"         \"{step.statement}\"")

    # -------------------------------------------------------------------------
    # STAGE 5: Universal Tool Gateway Invocation & Research Synthesis
    # -------------------------------------------------------------------------
    print_section(5, "Universal Tool Gateway Invocation: Full Research Cycle")
    tool = AurixResearchTool()
    tool_result = tool.execute(action="execute_research_synthesis_cycle")

    print(f"    Gateway Tool Execution   : {'SUCCESS' if tool_result.success else 'FAILED'}")
    print(f"    Tool Identifier          : {tool.name}")
    print(f"    Security Risk Tier       : {tool.risk_tier.value}")
    print(f"    Synthesis Verdict        : [{tool_result.output['research_synthesis_verdict']}]")
    print(f"    Discovered Algorithm     : {tool_result.output['algorithm_discovery']['name']}")
    print(f"    Synthesized Architecture : {tool_result.output['model_architecture']['name']}")
    print(f"    Proven Theorem           : {tool_result.output['formal_proof']['theorem_name']} (Q.E.D.: {tool_result.output['formal_proof']['qed']})")

    elapsed = (time.perf_counter() - start_total) * 1000
    print_banner(f"MILESTONE 40 COMPLETED SUCCESSFULLY IN {elapsed:.2f} ms")


if __name__ == "__main__":
    run_demo()
