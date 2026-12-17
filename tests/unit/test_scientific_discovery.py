"""Unit tests for Milestone 18: Scientific Discovery Engine."""

import pytest
from aurix.science.literature_synthesizer import (
    ScientificPaper,
    KnowledgeGap,
    LiteratureSynthesizer,
)
from aurix.science.hypothesis_engine import (
    ScientificHypothesis,
    HypothesisStatus,
    HypothesisEngine,
)
from aurix.science.experiment_designer import (
    ExperimentVariable,
    ExperimentProtocol,
    ExperimentDesigner,
)
from aurix.science.simulation_runner import (
    ExperimentOutcome,
    ScientificSimulationRunner,
)
from aurix.science.peer_review import (
    ReviewVerdict,
    ReviewEvaluation,
    PeerReviewReport,
    PeerReviewCommittee,
)
from aurix.tools.science_tool import ScienceDiscoveryTool
from aurix.tools.gateway import UniversalToolGateway
from aurix.tools.base import ToolRequest


def test_literature_synthesizer():
    synth = LiteratureSynthesizer()
    paper1 = synth.ingest_paper(
        title="Decentralized State Machine Replication",
        authors=["L. Lamport", "B. Liskov"],
        abstract="Formal treatment of distributed consensus over lossy channels.",
        claims=["Consensus requires 2f+1 replicas for Byzantine fault tolerance."],
    )
    assert paper1.paper_id.startswith("paper-")
    assert paper1.year == 2026

    gaps = synth.extract_knowledge_gaps()
    assert len(gaps) >= 2
    assert any("consensus" in g.description.lower() for g in gaps)

    summary = synth.get_corpus_summary()
    assert summary["total_papers"] == 1
    assert len(summary["discovered_gaps"]) >= 2


def test_hypothesis_engine_and_falsifiability():
    engine = HypothesisEngine()
    hyp = engine.formulate_hypothesis(
        statement="Asynchronous gossip compression reduces bandwidth by 40%.",
        rationale="Payload entropy analysis.",
        independent_vars=["compression_level"],
        dependent_vars=["bandwidth_mbps"],
        falsification_criteria="Bandwidth reduction is under 20% across 50 trials.",
    )
    assert hyp.status == HypothesisStatus.FORMULATED
    assert hyp.confidence_prior == 0.65

    # Valid falsifiability
    valid, msg = engine.validate_falsifiability(hyp)
    assert valid is True

    # Underspecified falsifiability fails
    hyp_bad = ScientificHypothesis(
        hypothesis_id="bad-1",
        statement="AI is good.",
        rationale="None",
        independent_variables=[],
        dependent_variables=[],
        falsification_criteria="",
    )
    valid, msg = engine.validate_falsifiability(hyp_bad)
    assert valid is False


def test_experiment_designer_power_and_protocol():
    designer = ExperimentDesigner()
    hyp = ScientificHypothesis(
        hypothesis_id="hyp-101",
        statement="Batching gossip messages decreases tail latency.",
        rationale="Reduced network syscall overhead.",
        independent_variables=["gossip_batch_size_kb"],
        dependent_variables=["consensus_p99_latency_ms"],
        falsification_criteria="Latency is greater or equal to baseline.",
    )

    protocol = designer.design_protocol(hypothesis=hyp, effect_size=0.5, alpha=0.05, power=0.80)
    assert protocol.hypothesis_id == "hyp-101"
    assert protocol.sample_size_per_group >= 30
    assert len(protocol.variables) >= 3

    p_dict = protocol.to_dict()
    assert p_dict["target_statistical_power"] == 0.80
    assert p_dict["random_seed"] == 42


def test_simulation_runner_statistical_significance():
    designer = ExperimentDesigner()
    runner = ScientificSimulationRunner(rng_seed=123)

    hyp = ScientificHypothesis(
        hypothesis_id="hyp-202",
        statement="Adaptive gossip batching reduces consensus tail latency.",
        rationale="Theoretical queuing model.",
        independent_variables=["gossip_batch_size_kb"],
        dependent_variables=["consensus_p99_latency_ms"],
        falsification_criteria="No latency reduction observed.",
    )
    protocol = designer.design_protocol(hypothesis=hyp, effect_size=0.6)

    # 1. Normal run: Treatment significantly reduces latency (65ms vs 120ms)
    outcome = runner.run_experiment(protocol=protocol, hypothesis=hyp, simulate_refutation=False)
    assert outcome.is_statistically_significant is True
    assert outcome.verdict == "CONFIRMED"
    assert outcome.p_value < 0.05
    assert outcome.treatment_mean < outcome.control_mean
    assert hyp.status == HypothesisStatus.CONFIRMED

    # 2. Refutation run
    hyp_refute = ScientificHypothesis(
        hypothesis_id="hyp-refute",
        statement="Random packet dropping improves latency.",
        rationale="Spurious assumption.",
        independent_variables=["drop_rate"],
        dependent_variables=["latency"],
        falsification_criteria="Latency increases.",
    )
    outcome_refute = runner.run_experiment(protocol=protocol, hypothesis=hyp_refute, simulate_refutation=True)
    assert outcome_refute.verdict in ("REFUTED", "INCONCLUSIVE")


def test_peer_review_committee():
    committee = PeerReviewCommittee()
    designer = ExperimentDesigner()
    runner = ScientificSimulationRunner(rng_seed=42)

    hyp = ScientificHypothesis(
        hypothesis_id="hyp-303",
        statement="Batching optimizes throughput.",
        rationale="Batch queuing.",
        independent_variables=["batch_size"],
        dependent_variables=["latency"],
        falsification_criteria="Latency does not decrease.",
    )
    protocol = designer.design_protocol(hypothesis=hyp)
    outcome = runner.run_experiment(protocol=protocol, hypothesis=hyp)

    report = committee.review_experiment(protocol=protocol, outcome=outcome)
    assert len(report.evaluations) == 3
    assert report.average_score >= 8.0
    assert report.overall_verdict == ReviewVerdict.ACCEPT
    assert report.is_publishable is True

    rep_dict = report.to_dict()
    assert rep_dict["overall_verdict"] == "ACCEPT"
    assert "ACCEPT" in rep_dict["editorial_summary"]


def test_science_discovery_tool_gateway():
    tool = ScienceDiscoveryTool()
    gateway = UniversalToolGateway()
    gateway.register_tool(tool)

    # 1. Ingest literature
    res_lit = tool.execute(action="INGEST_LITERATURE", title="Quantum Random Walk Consensus")
    assert res_lit.success is True
    assert len(res_lit.output["discovered_gaps"]) >= 1

    # 2. Synthesize hypothesis
    res_hyp = tool.execute(action="SYNTHESIZE_HYPOTHESIS")
    assert res_hyp.success is True
    assert res_hyp.output["is_falsifiable"] is True

    # 3. Design experiment
    res_exp = tool.execute(action="DESIGN_EXPERIMENT")
    assert res_exp.success is True

    # 4. Run simulation
    res_sim = tool.execute(action="RUN_SIMULATION")
    assert res_sim.success is True
    assert res_sim.output["outcome"]["is_statistically_significant"] is True

    # 5. Peer review
    res_rev = tool.execute(action="PEER_REVIEW")
    assert res_rev.success is True
    assert res_rev.output["peer_review_report"]["is_publishable"] is True

    # 6. Full end-to-end pipeline via UniversalToolGateway
    req = ToolRequest(
        tool_name="scientific_discovery",
        arguments={
            "action": "DISCOVERY_PIPELINE",
            "title": "Autonomous Verification in Multi-Agent Operating Systems",
        },
    )
    gw_res = gateway.execute_request(req)
    assert gw_res.success is True
    assert gw_res.output["pipeline_status"] == "COMPLETED"
    assert gw_res.output["peer_review"]["overall_verdict"] == "ACCEPT"
