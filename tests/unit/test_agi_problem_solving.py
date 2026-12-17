"""Unit tests for AURIX AGI Core: General Problem Solving (Milestone 37).

Verifies domain-agnostic recursive problem decomposition, topological DAG ordering,
cross-domain structural analogy reasoning, Bayesian uncertainty calibration,
Shannon entropy gating, and Universal Tool Gateway execution.
"""

import math
import pytest

from aurix.agicore.problem_decomposer import (
    DomainAgnosticDecomposer,
    ProblemDimension,
    HierarchicalProblemDAG,
)
from aurix.agicore.analogy_reasoner import (
    CrossDomainAnalogyReasoner,
    AnalogySourceDomain,
)
from aurix.agicore.uncertainty_calibrator import (
    UncertaintyCalibrator,
    UncertaintyType,
)
from aurix.tools.agicore_tool import AurixAGICoreTool
from aurix.security.risk_tiers import RiskTier


def test_domain_agnostic_problem_decomposer():
    """Verifies recursive decomposition into topological DAG with dimension tagging."""
    decomposer = DomainAgnosticDecomposer()
    statement = "Optimize distributed multi-region database latency under high write concurrency."

    dag = decomposer.decompose(statement, max_depth=2)
    assert isinstance(dag, HierarchicalProblemDAG)
    assert dag.root_problem == statement
    assert len(dag.nodes) >= 4
    assert dag.max_depth() == 2

    # Check topological sort ordering
    topo_order = dag.topological_order()
    assert len(topo_order) == len(dag.nodes)
    assert topo_order[0] in ["goal_root", "goal_analysis"]

    # Verify dependencies are respected: goal_mechanism depends on goal_analysis
    assert "goal_analysis" in dag.nodes["goal_mechanism"].dependencies
    assert len(dag.nodes["goal_root"].expected_invariants) > 0
    assert dag.dimension_summary.get(ProblemDimension.SOFTWARE_SYSTEMS.value, 0) > 0


def test_cross_domain_analogy_reasoner_fluid_mechanics():
    """Verifies isomorphic structural mapping from fluid dynamics to network queue bottlenecks."""
    reasoner = CrossDomainAnalogyReasoner()
    target = "High burst traffic causes queue head-of-line blocking and buffer bloat in API gateway."

    source_domain = reasoner.find_analogous_domain(target)
    assert source_domain.domain_id == "fluid_dynamics"

    res = reasoner.synthesize_transductive_solution(target)
    assert res.source_domain_name == "Fluid Mechanics & Hydrodynamic Flow"
    assert len(res.structural_mappings) >= 3
    assert res.analogy_confidence > 0.80
    assert any("hydraulic" in p.lower() or "surge" in p.lower() for p in res.transferred_solution_principles)
    assert "backpressure" in res.inferred_hypothesis.lower()


def test_cross_domain_analogy_reasoner_biological_immunity():
    """Verifies isomorphic structural mapping from biological immune system to cyber defense."""
    reasoner = CrossDomainAnalogyReasoner()
    target = "Rapid anomaly detection and zero-day threat quarantine across distributed agent mesh."

    source_domain = reasoner.find_analogous_domain(target)
    assert source_domain.domain_id == "biological_immunity"

    res = reasoner.synthesize_transductive_solution(target)
    assert "Immunology" in res.source_domain_name
    assert len(res.structural_mappings) >= 2
    assert any("quarantine" in p.lower() or "cryptographic" in p.lower() for p in res.transferred_solution_principles)


def test_bayesian_uncertainty_calibrator_entropy_and_gating():
    """Verifies Bayesian updating, Shannon entropy calculation, epistemic discounts, and gating."""
    calibrator = UncertaintyCalibrator(confidence_threshold=0.60, max_entropy_ratio_threshold=0.75)

    statements = [
        "Hypothesis 1: Memory leak in worker processes",
        "Hypothesis 2: Upstream database connection starvation",
        "Hypothesis 3: DNS resolution lookup latency",
    ]

    # Case A: Strong evidence pointing to Hypothesis 2
    strong_evidence = [
        {"hypothesis_idx": 1, "weight": 4.0, "is_supporting": True},
        {"hypothesis_idx": 1, "weight": 3.0, "is_supporting": True},
        {"hypothesis_idx": 0, "weight": 1.0, "is_supporting": False},
    ]

    belief_a = calibrator.calibrate_hypotheses(statements, strong_evidence)
    assert belief_a.dominant_hypothesis.hypothesis_id == "hyp_2"
    assert belief_a.dominant_hypothesis.calibrated_confidence > 0.50
    assert belief_a.shannon_entropy_bits >= 0.0
    assert belief_a.is_confidence_gated is False
    assert "DECISION_CONFIRMED" in belief_a.decision_recommendation

    # Case B: Highly ambiguous evidence with high entropy triggers uncertainty gate
    ambiguous_evidence = [
        {"hypothesis_idx": 0, "weight": 0.5, "is_supporting": True},
        {"hypothesis_idx": 1, "weight": 0.5, "is_supporting": True},
        {"hypothesis_idx": 2, "weight": 0.5, "is_supporting": True},
    ]

    belief_b = calibrator.calibrate_hypotheses(statements, ambiguous_evidence)
    assert belief_b.relative_entropy_ratio > 0.75
    assert belief_b.is_confidence_gated is True
    assert "UNCERTAINTY_GATE_ACTIVE" in belief_b.decision_recommendation


def test_universal_tool_gateway_agicore_adapter():
    """Verifies AurixAGICoreTool execution, dry-run safety, and solve_general_problem action."""
    tool = AurixAGICoreTool()
    assert tool.name == "agi_core"
    assert tool.risk_tier == RiskTier.MEDIUM
    assert tool.supports_dry_run is True

    # 1. Test dry-run safety
    dry_run = tool.execute(
        action="decompose_problem",
        problem_statement="Synthesize proof for distributed consensus liveness",
        dry_run=True,
    )
    assert dry_run.success is True
    assert dry_run.output["dry_run"] is True

    # 2. Test problem decomposition action
    decomp = tool.execute(
        action="decompose_problem",
        problem_statement="Mitigate cascading failure in distributed event loop",
        max_depth=2,
    )
    assert decomp.success is True
    assert "node_count" in decomp.output
    assert decomp.output["node_count"] >= 4

    # 3. Test reason_by_analogy action
    analogy = tool.execute(
        action="reason_by_analogy",
        problem_statement="Buffer overflow and traffic spike in event queue",
    )
    assert analogy.success is True
    assert "source_domain_name" in analogy.output
    assert len(analogy.output["structural_mappings"]) > 0

    # 4. Test solve_general_problem full pipeline
    solve = tool.execute(
        action="solve_general_problem",
        problem_statement="High throughput microservice backpressure regulation",
    )
    assert solve.success is True
    out = solve.output
    assert "decomposition_dag" in out
    assert "analogy_inference" in out
    assert "calibrated_solution" in out
    assert "resolution_summary" in out
