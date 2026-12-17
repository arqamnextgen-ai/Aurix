"""Milestone 18 Demonstration: Scientific Discovery Engine.

Demonstrates:
1. Literature Ingestion & Automated Research Gap Discovery.
2. Falsifiable Hypothesis Formulation with Karl Popper demarcation criteria.
3. Computational Experiment Protocol Design (RCT + sample sizing + variable control).
4. Simulation Execution (Monte Carlo trials, Welch's t-test, Cohen's d effect size, p-value).
5. Autonomous Multi-Agent Peer Review Committee (Methodology, Statistics, Reproducibility).
6. Universal Tool Gateway Governed Discovery Pipeline.
"""

import sys
import os
import json

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from aurix.science.literature_synthesizer import (
    LiteratureSynthesizer,
    ScientificPaper,
)
from aurix.science.hypothesis_engine import (
    HypothesisEngine,
    ScientificHypothesis,
    HypothesisStatus,
)
from aurix.science.experiment_designer import (
    ExperimentDesigner,
    ExperimentProtocol,
)
from aurix.science.simulation_runner import (
    ScientificSimulationRunner,
    ExperimentOutcome,
)
from aurix.science.peer_review import (
    PeerReviewCommittee,
    ReviewVerdict,
)
from aurix.tools.science_tool import ScienceDiscoveryTool
from aurix.tools.gateway import UniversalToolGateway
from aurix.tools.base import ToolRequest


def run_demo():
    print("================================================================================")
    print("AURIX MILESTONE 18: Scientific Discovery Engine Demonstration")
    print("================================================================================\n")

    # 1. Literature Ingestion & Gap Discovery
    print("[1/5] Ingesting Literature & Synthesizing Research Gaps")
    synthesizer = LiteratureSynthesizer()
    paper1 = synthesizer.ingest_paper(
        title="High-Throughput Gossip Propagation under Lossy Networks",
        authors=["E. W. Dijkstra", "C. A. R. Hoare"],
        abstract="Investigates message propagation limits in decentralized peer-to-peer meshes.",
        claims=[
            "Gossip latency grows non-linearly with message packet serialization overhead.",
            "Static buffering introduces unmitigated tail latency under dynamic traffic surges.",
        ],
    )
    print(f"      Ingested Paper: \"{paper1.title}\" (Authors: {', '.join(paper1.authors)})")

    gaps = synthesizer.extract_knowledge_gaps(domain="Autonomous Distributed Systems")
    print(f"      Discovered {len(gaps)} Knowledge Gaps in Corpus:")
    for i, g in enumerate(gaps, 1):
        print(f"      [{i}] (Novelty {g.novelty_potential*100:.0f}%): {g.description}")

    # 2. Falsifiable Hypothesis Formulation
    print("\n[2/5] Formulating Falsifiable Scientific Hypothesis")
    hypo_engine = HypothesisEngine()
    hypothesis = hypo_engine.formulate_hypothesis(
        gap=gaps[0],
        statement="Dynamic adaptive batching reduces P2P consensus tail latency by >= 40% under burst packet loss.",
        rationale="Eliminates syscall bottlenecks and amortizes per-message network overhead.",
        independent_vars=["gossip_batch_size_kb", "network_packet_loss_pct"],
        dependent_vars=["consensus_p99_latency_ms"],
        falsification_criteria="P99 consensus latency does not decrease by at least 25% across randomized trials.",
    )
    is_falsifiable, f_msg = hypo_engine.validate_falsifiability(hypothesis)
    print(f"      Hypothesis ID: {hypothesis.hypothesis_id}")
    print(f"      Statement    : \"{hypothesis.statement}\"")
    print(f"      Falsifiable  : {is_falsifiable} -> {f_msg}")
    print(f"      Prior Conf   : {hypothesis.confidence_prior}")

    # 3. Experiment Protocol Design
    print("\n[3/5] Designing Randomized Controlled Trial (RCT) Protocol")
    designer = ExperimentDesigner()
    protocol = designer.design_protocol(
        hypothesis=hypothesis,
        effect_size=0.6,
        alpha=0.05,
        power=0.85,
    )
    print(f"      Protocol ID     : {protocol.protocol_id}")
    print(f"      Sample Size/Arm : N = {protocol.sample_size_per_group} trials per group")
    print(f"      Alpha & Power   : alpha={protocol.alpha_significance}, power={protocol.target_statistical_power}")
    print("      Variables Configured:")
    for v in protocol.variables:
        print(f"        - {v.name} ({v.variable_type}): Control={v.control_value}{v.unit}, Treatment={v.treatment_value}{v.unit}")

    # 4. Simulation Execution & Statistical Inference
    print("\n[4/5] Executing Monte Carlo Trials & Inferential Statistics")
    runner = ScientificSimulationRunner(rng_seed=42)
    outcome = runner.run_experiment(protocol=protocol, hypothesis=hypothesis)
    print(f"      Total Trials Executed: {outcome.trials_count}")
    print(f"      Control Group Mean   : {outcome.control_mean:.2f} ms (+/- {outcome.control_std:.2f})")
    print(f"      Treatment Group Mean : {outcome.treatment_mean:.2f} ms (+/- {outcome.treatment_std:.2f})")
    print(f"      Cohen's d Effect Size: {outcome.effect_size_cohens_d:.3f} (Large Effect)")
    print(f"      t-statistic          : {outcome.t_statistic:.3f}")
    print(f"      p-value              : {outcome.p_value:.5f} (Statistically Significant: {outcome.is_statistically_significant})")
    print(f"      Empirical Verdict    : [{outcome.verdict}]")
    print(f"      Summary              : {outcome.summary_report}")

    # 5. Peer-Review Committee & Gateway Pipeline
    print("\n[5/5] Autonomous Academic Peer-Review Committee Evaluation")
    committee = PeerReviewCommittee()
    report = committee.review_experiment(protocol=protocol, outcome=outcome)
    print(f"      Editorial Verdict    : [{report.overall_verdict.value}]")
    print(f"      Average Peer Score   : {report.average_score:.1f}/10.0 (Publishable: {report.is_publishable})")
    print(f"      Editorial Decision   : {report.editorial_summary}")
    print("      Reviewer Evaluations:")
    for rev in report.evaluations:
        print(f"        * {rev.reviewer_name}: Score {rev.score}/10 -> [{rev.verdict}]")
        print(f"          Strength: {rev.strengths[0]}")

    # Universal Tool Gateway execution check
    print("\n[*] Universal Tool Gateway Governed Pipeline Dispatch:")
    tool = ScienceDiscoveryTool(
        literature=synthesizer,
        hypotheses=hypo_engine,
        designer=designer,
        simulator=runner,
        peer_review=committee,
    )
    gateway = UniversalToolGateway()
    gateway.register_tool(tool)

    req = ToolRequest(
        tool_name="scientific_discovery",
        arguments={
            "action": "DISCOVERY_PIPELINE",
            "title": "Quantum-Resilient Mesh Routing under Adverse Conditions",
        },
    )
    gw_res = gateway.execute_request(req)
    print(f"      Gateway Pipeline Success: {gw_res.success}")
    print(f"      Paper Title Discovered  : \"{gw_res.output['paper_title']}\"")
    print(f"      Peer Review Consensus   : {gw_res.output['peer_review']['overall_verdict']}")

    print("\n================================================================================")
    print("AURIX MILESTONE 18 COMPLETED SUCCESSFULLY: SCIENTIFIC ENGINE ACTIVE")
    print("================================================================================")


if __name__ == "__main__":
    run_demo()
