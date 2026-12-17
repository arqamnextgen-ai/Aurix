"""End-to-end demonstration script for Milestone 37: AGI Core: General Problem Solving.

Demonstrates the 5 core stages of the M37 engine:
1. Domain-Agnostic Recursive Problem Decomposition into a Topological DAG
2. Cross-Domain Structural Analogy Reasoning (Fluid Dynamics -> API Gateway Bottlenecks)
3. Structural Analogy Mapping for Zero-Trust Defense (Biological Immunity -> Threat Neutralization)
4. Bayesian Hypothesis Induction, Shannon Entropy & Epistemic Uncertainty Calibration
5. Universal Tool Gateway Execution with Complete Solution Synthesis
"""

import json
import os
import sys
import time

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from aurix.agicore.problem_decomposer import (
    DomainAgnosticDecomposer,
    ProblemDimension,
    HierarchicalProblemDAG,
)
from aurix.agicore.analogy_reasoner import (
    CrossDomainAnalogyReasoner,
)
from aurix.agicore.uncertainty_calibrator import (
    UncertaintyCalibrator,
)
from aurix.tools.agicore_tool import AurixAGICoreTool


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
    print_banner("AURIX MILESTONE 37: AGI CORE: GENERAL PROBLEM SOLVING")
    start_total = time.perf_counter()

    # -------------------------------------------------------------------------
    # STAGE 1: Domain-Agnostic Recursive Problem Decomposition
    # -------------------------------------------------------------------------
    print_section(1, "Domain-Agnostic Recursive Problem Decomposition into DAG")
    decomposer = DomainAgnosticDecomposer()
    complex_problem = (
        "Resolve distributed database replication lag and write amplification "
        "under high concurrent multi-tenant transactional spikes."
    )
    print(f"[*] Ingesting Abstract Complex Problem:")
    print(f"    '{complex_problem}'\n")

    inferred_dim = decomposer.detect_dimension(complex_problem)
    print(f"    Detected Cognitive Dimension: [{inferred_dim.value}]")

    print("[*] Recursively decomposing problem statement (max_depth=2)...")
    dag = decomposer.decompose(complex_problem, max_depth=2)
    print(f"    Total Sub-Goal Nodes Synthesized : {len(dag.nodes)}")
    print(f"    Hierarchy Maximum Depth          : {dag.max_depth()}")
    print(f"    Total Inter-Goal Dependency Edges: {len(dag.edges)}")

    print("\n[*] Computed Topological Execution Sequence:")
    topo = dag.topological_order()
    for idx, nid in enumerate(topo, 1):
        node = dag.nodes[nid]
        deps = f" (depends on: {', '.join(node.dependencies)})" if node.dependencies else " (Root/Independent)"
        print(f"    {idx}. [{node.dimension.value}] {node.node_id}: '{node.title}'{deps}")
        print(f"       Invariants: {node.expected_invariants}")

    # -------------------------------------------------------------------------
    # STAGE 2: Cross-Domain Structural Analogy (Fluid Dynamics -> API Throttle)
    # -------------------------------------------------------------------------
    print_section(2, "Cross-Domain Structural Analogy: Fluid Dynamics -> Flow Control")
    reasoner = CrossDomainAnalogyReasoner()
    target_traffic_issue = (
        "Bursty API traffic causes message queue head-of-line blocking and catastrophic buffer bloat."
    )
    print(f"[*] Target Problem: '{target_traffic_issue}'")

    source_domain = reasoner.find_analogous_domain(target_traffic_issue)
    print(f"    Identified Isomorphic Source Domain: [{source_domain.name}]")

    analogy_result = reasoner.synthesize_transductive_solution(target_traffic_issue)
    print(f"    Overall Analogy Confidence Score   : {analogy_result.analogy_confidence:.1%}")
    print("\n    Mapped Relational Isomorphisms:")
    for m in analogy_result.structural_mappings:
        print(f"      - [{m.correspondence_type}] {m.source_relation}")
        print(f"        ==> {m.target_relation} (isomorphism weight: {m.isomorphism_weight:.2f})")

    print("\n    Transferred Solution Principles:")
    for princ in analogy_result.transferred_solution_principles:
        print(f"      * {princ}")
    print(f"\n    Inferred Transductive Hypothesis:\n      \"{analogy_result.inferred_hypothesis}\"")

    # -------------------------------------------------------------------------
    # STAGE 3: Structural Analogy for Cyber Defense (Biological Immunity)
    # -------------------------------------------------------------------------
    print_section(3, "Cross-Domain Structural Analogy: Immunology -> Threat Defense")
    cyber_threat_issue = (
        "Zero-day tamper threat in distributed agent swarm requiring adaptive antibody quarantine."
    )
    print(f"[*] Target Problem: '{cyber_threat_issue}'")
    immune_analogy = reasoner.synthesize_transductive_solution(cyber_threat_issue)
    print(f"    Identified Isomorphic Source Domain: [{immune_analogy.source_domain_name}]")
    print(f"    Transferred Immunity Principles:")
    for princ in immune_analogy.transferred_solution_principles:
        print(f"      * {princ}")

    # -------------------------------------------------------------------------
    # STAGE 4: Bayesian Uncertainty Calibration & Shannon Entropy Gating
    # -------------------------------------------------------------------------
    print_section(4, "Bayesian Uncertainty Calibration & Shannon Entropy Gating")
    calibrator = UncertaintyCalibrator(confidence_threshold=0.60, max_entropy_ratio_threshold=0.75)

    candidate_hypotheses = [
        "Hypothesis 1: Hydraulic surge accumulator (message buffer) resolves burst bloat.",
        "Hypothesis 2: Exponential backpressure flow throttling eliminates head-of-line blocking.",
        "Hypothesis 3: Worker thread pool saturation is solely an OS kernel thread issue.",
    ]

    print("[*] Case A: Observed Strong Empirical Evidence for Hypothesis 2:")
    evidence_a = [
        {"hypothesis_idx": 1, "weight": 3.5, "is_supporting": True},
        {"hypothesis_idx": 1, "weight": 2.8, "is_supporting": True},
        {"hypothesis_idx": 2, "weight": 1.5, "is_supporting": False},
    ]
    belief_a = calibrator.calibrate_hypotheses(candidate_hypotheses, evidence_a)
    print(f"    Dominant Hypothesis        : '{belief_a.dominant_hypothesis.statement[:65]}...'")
    print(f"    Calibrated Confidence      : {belief_a.dominant_hypothesis.calibrated_confidence:.1%}")
    print(f"    Shannon Information Entropy: {belief_a.shannon_entropy_bits:.3f} bits (Max: {belief_a.max_entropy_bits:.3f})")
    print(f"    Relative Entropy Ratio     : {belief_a.relative_entropy_ratio:.1%}")
    print(f"    Epistemic Uncertainty Score: {belief_a.epistemic_uncertainty_score:.3f}")
    print(f"    Confidence Gated           : {belief_a.is_confidence_gated}")
    print(f"    Decision Status            : {belief_a.decision_recommendation}")

    print("\n[*] Case B: Sparse / Highly Ambiguous Observations:")
    evidence_b = [
        {"hypothesis_idx": 0, "weight": 0.4, "is_supporting": True},
        {"hypothesis_idx": 1, "weight": 0.4, "is_supporting": True},
        {"hypothesis_idx": 2, "weight": 0.4, "is_supporting": True},
    ]
    belief_b = calibrator.calibrate_hypotheses(candidate_hypotheses, evidence_b)
    print(f"    Shannon Information Entropy: {belief_b.shannon_entropy_bits:.3f} bits")
    print(f"    Relative Entropy Ratio     : {belief_b.relative_entropy_ratio:.1%}")
    print(f"    Confidence Gated           : {belief_b.is_confidence_gated}")
    print(f"    Decision Status            : {belief_b.decision_recommendation}")

    # -------------------------------------------------------------------------
    # STAGE 5: Universal Tool Gateway & General Problem Solver Invocation
    # -------------------------------------------------------------------------
    print_section(5, "Universal Tool Gateway: General Problem Solver Full Cycle")
    tool = AurixAGICoreTool()
    print(f"[*] Initialized AurixAGICoreTool:")
    print(f"    Tool Identifier   : {tool.name}")
    print(f"    Security Risk Tier: {tool.risk_tier.value}")
    print(f"    Supports Dry Run  : {tool.supports_dry_run}")

    print("\n[*] Executing governed 'solve_general_problem' pipeline...")
    tool_result = tool.execute(
        action="solve_general_problem",
        problem_statement="Mitigate cascading tail latency and lock contention in high throughput microservice grid.",
        max_depth=2,
    )
    print(f"    Gateway Tool Execution Status: {'SUCCESS' if tool_result.success else 'FAILED'}")
    out = tool_result.output
    print(f"    Resolution Summary           : {out['resolution_summary']}")
    print(f"    Decomposition Nodes          : {out['decomposition_dag']['node_count']}")
    print(f"    Analogous Domain Applied     : {out['analogy_inference']['source_domain_name']}")
    print(f"    Calibrated Confidence        : {out['calibrated_solution']['dominant_hypothesis']['calibrated_confidence']:.1%}")

    elapsed = (time.perf_counter() - start_total) * 1000
    print_banner(f"MILESTONE 37 COMPLETED SUCCESSFULLY IN {elapsed:.2f} ms")


if __name__ == "__main__":
    run_demo()
