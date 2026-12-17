"""Unit tests for AURIX Advanced Intelligence Research Core (Milestone 40).

Verifies automated algorithm discovery with AST validation, theoretical AI model
architecture synthesis with dimensional consistency audits, formal mathematical
symbolic theorem proving (Q.E.D.), and Universal Tool Gateway execution.
"""

import ast
import pytest

from aurix.research.algorithm_discoverer import (
    AutomatedAlgorithmDiscoverer,
    AlgorithmicParadigm,
    AlgorithmCandidate,
)
from aurix.research.architecture_designer import (
    TheoreticalArchitectureDesigner,
    ArchitectureType,
    TheoreticalArchitectureSpec,
    LayerTopologySpec,
)
from aurix.research.theorem_prover import (
    SymbolicTheoremProver,
    ProofSystem,
    InferenceRule,
    ProofStep,
    FormalProofResult,
)
from aurix.tools.research_tool import AurixResearchTool
from aurix.security.risk_tiers import RiskTier


def test_algorithm_discoverer_ast_and_complexity():
    """Verifies that discovered algorithms generate valid Python AST and complexity estimates."""
    discoverer = AutomatedAlgorithmDiscoverer()

    # 1. Dynamic Programming discovery
    dp_candidate = discoverer.discover_algorithm(
        problem_specification="Multi-item knapsack dynamic resource allocation",
        target_paradigm=AlgorithmicParadigm.DYNAMIC_PROGRAMMING,
    )
    assert isinstance(dp_candidate, AlgorithmCandidate)
    assert dp_candidate.paradigm == AlgorithmicParadigm.DYNAMIC_PROGRAMMING
    assert dp_candidate.is_ast_verified is True
    assert "def " in dp_candidate.python_source
    # Verify Python AST parse
    parsed_ast = ast.parse(dp_candidate.python_source)
    assert isinstance(parsed_ast, ast.Module)
    assert "O(N * W)" in dp_candidate.time_complexity
    assert dp_candidate.empirical_speedup_ratio > 1.0

    # 2. Divide and Conquer discovery
    dc_candidate = discoverer.discover_algorithm(
        problem_specification="Hierarchical cluster partition sorting",
        target_paradigm=AlgorithmicParadigm.DIVIDE_AND_CONQUER,
    )
    assert dc_candidate.paradigm == AlgorithmicParadigm.DIVIDE_AND_CONQUER
    assert dc_candidate.is_ast_verified is True
    assert "O(N log N)" in dc_candidate.time_complexity


def test_theoretical_architecture_designer_dimensional_consistency():
    """Verifies theoretical architecture design and inter-layer dimensional consistency."""
    designer = TheoreticalArchitectureDesigner()

    # 1. Sparse Mixture of Experts
    moe_spec = designer.design_architecture(
        target_task="Sparse Mixture of Experts with Top-2 router",
        preferred_type=ArchitectureType.SPARSE_MIXTURE_OF_EXPERTS,
        base_hidden_dim=512,
    )
    assert isinstance(moe_spec, TheoreticalArchitectureSpec)
    assert moe_spec.architecture_type == ArchitectureType.SPARSE_MIXTURE_OF_EXPERTS
    assert moe_spec.is_dimensionally_consistent is True
    assert len(moe_spec.topology) >= 4
    assert moe_spec.estimated_parameters > 0
    assert len(moe_spec.inductive_biases) >= 2

    # 2. Linear State Space Model
    ssm_spec = designer.design_architecture(
        target_task="Infinite context linear state space sequence model",
        preferred_type=ArchitectureType.STATE_SPACE_MODEL,
        base_hidden_dim=256,
    )
    assert ssm_spec.architecture_type == ArchitectureType.STATE_SPACE_MODEL
    assert ssm_spec.is_dimensionally_consistent is True
    assert "O(L * D)" in ssm_spec.computational_complexity_macs


def test_symbolic_theorem_prover_valid_deduction():
    """Verifies that the symbolic prover generates sound deductive proofs with Q.E.D."""
    prover = SymbolicTheoremProver()

    # 1. Byzantine Quorum Intersection Proof
    byzantine_proof = prover.prove_theorem(
        theorem_name="Byzantine Quorum Intersection Safety",
        proof_system=ProofSystem.INDUCTIVE_INVARIANTS,
    )
    assert isinstance(byzantine_proof, FormalProofResult)
    assert byzantine_proof.is_valid_proof is True
    assert byzantine_proof.qed is True
    assert byzantine_proof.proof_length >= 4
    for step in byzantine_proof.steps:
        assert step.is_justified is True

    # 2. Merkle Collision Resistance Proof
    merkle_proof = prover.prove_theorem("Merkle Tree Chained Hash Collision Resistance")
    assert merkle_proof.is_valid_proof is True
    assert merkle_proof.qed is True
    assert any(s.rule == InferenceRule.PROOF_BY_CONTRADICTION for s in merkle_proof.steps)


def test_symbolic_theorem_prover_rejection_of_invalid_steps():
    """Verifies that invalid forward premise references or missing premises are rejected."""
    prover = SymbolicTheoremProver()

    invalid_steps = [
        ProofStep(1, "Premise A", InferenceRule.AXIOM_ASSERTION, []),
        ProofStep(2, "Invalid Forward Reference", InferenceRule.MODUS_PONENS, [3]),  # References step 3 before step 2!
        ProofStep(3, "Conclusion", InferenceRule.MODUS_PONENS, []),  # Modus ponens with no premise!
    ]

    valid, notes = prover.verify_proof_steps(invalid_steps)
    assert valid is False
    assert any("Invalid premise reference" in n for n in notes)
    assert any("Modus Ponens requires" in n for n in notes)


def test_universal_tool_gateway_research_adapter():
    """Verifies AurixResearchTool gateway execution, dry-run safety, and full research cycle."""
    tool = AurixResearchTool()
    assert tool.name == "research_core"
    assert tool.risk_tier == RiskTier.MEDIUM
    assert tool.supports_dry_run is True

    # 1. Test dry-run safety
    dry_run = tool.execute(
        action="execute_research_synthesis_cycle",
        dry_run=True,
    )
    assert dry_run.success is True
    assert dry_run.output["dry_run"] is True

    # 2. Test discover_algorithm action
    algo_res = tool.execute(
        action="discover_algorithm",
        problem_specification="Divide and conquer balanced topology partition",
    )
    assert algo_res.success is True
    assert "python_source" in algo_res.output
    assert algo_res.output["is_ast_verified"] is True

    # 3. Test design_architecture action
    arch_res = tool.execute(
        action="design_architecture",
        target_task="State space sequence model",
    )
    assert arch_res.success is True
    assert arch_res.output["is_dimensionally_consistent"] is True

    # 4. Test prove_theorem action
    proof_res = tool.execute(
        action="prove_theorem",
        theorem_name="Lyapunov Monotone Convergence",
    )
    assert proof_res.success is True
    assert proof_res.output["qed"] is True

    # 5. Test full research synthesis cycle
    cycle_res = tool.execute(action="execute_research_synthesis_cycle")
    assert cycle_res.success is True
    out = cycle_res.output
    assert out["research_synthesis_verdict"] == "RESEARCH_DISCOVERY_VERIFIED"
    assert "algorithm_discovery" in out
    assert "model_architecture" in out
    assert "formal_proof" in out
