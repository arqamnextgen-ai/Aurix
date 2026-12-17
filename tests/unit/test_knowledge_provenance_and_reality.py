"""Unit tests for Milestone 25: Knowledge Provenance & Reality Verification Subsystem.

Verifies cryptographic Merkle-DAG data lineage, tamper detection, independent ground-truth
reality verification, multi-agent competition arena, and Universal Tool Gateway execution.
"""

import pytest

from aurix.provenance.provenance_graph import (
    KnowledgeProvenanceGraph,
    ProvenanceNodeType,
)
from aurix.provenance.reality_verifier import (
    ClaimVerificationStatus,
    FactualClaim,
    RealityVerifier,
)
from aurix.provenance.competition_arena import (
    AgentCompetitionArena,
    CandidateSolution,
)
from aurix.tools.provenance_tool import KnowledgeProvenanceTool
from aurix.security.risk_tiers import RiskTier


def test_provenance_graph_merkle_dag_and_tamper_detection():
    """Verifies SHA-256 Merkle content hashing, parent linking, and tamper detection."""
    graph = KnowledgeProvenanceGraph()

    # Step 1: Raw Prompt
    prompt_node = graph.add_node(
        node_type=ProvenanceNodeType.RAW_INPUT,
        content_payload="Refactor authentication session handler to use JWT",
        creator_id="user-operator",
    )
    assert len(prompt_node.content_hash) == 64
    assert graph.verify_node_integrity(prompt_node.node_id) is True

    # Step 2: Model Inference deriving from Prompt
    inference_node = graph.add_node(
        node_type=ProvenanceNodeType.MODEL_INFERENCE,
        content_payload="Generated patch inserting jwt.decode with signature check",
        parent_hashes=[prompt_node.content_hash],
        creator_id="aurix-model-vector",
    )
    assert len(inference_node.content_hash) == 64
    assert graph.verify_node_integrity(inference_node.node_id) is True

    # Step 3: Verify overall graph integrity
    audit_clean = graph.verify_graph_integrity()
    assert audit_clean["tamper_free"] is True
    assert audit_clean["total_nodes_audited"] == 2

    # Step 4: Simulate malicious payload tampering in memory
    prompt_node.content_payload = "MALICIOUSLY TAMPERED PROMPT INJECTION"
    audit_tampered = graph.verify_graph_integrity()
    assert audit_tampered["tamper_free"] is False
    assert prompt_node.node_id in audit_tampered["corrupted_nodes"]


def test_provenance_lineage_trace():
    """Verifies complete causal backtracking from final artifact to origin inputs."""
    graph = KnowledgeProvenanceGraph()

    n1 = graph.add_node(ProvenanceNodeType.RAW_INPUT, "Original User Requirement", creator_id="human")
    n2 = graph.add_node(ProvenanceNodeType.EXTERNAL_CITATION, "RFC 7519 JSON Web Token Spec", creator_id="ietf")
    n3 = graph.add_node(ProvenanceNodeType.MODEL_INFERENCE, "Plan Draft v1", parent_hashes=[n1.content_hash, n2.content_hash], creator_id="model-origin")
    n4 = graph.add_node(ProvenanceNodeType.FINAL_ARTIFACT, "AuthMiddleware.py Code Implementation", parent_hashes=[n3.content_hash], creator_id="model-vector")

    trace = graph.trace_lineage(n4.node_id)
    assert trace.target_node_id == n4.node_id
    assert trace.target_hash == n4.content_hash
    assert trace.lineage_depth == 4
    assert trace.chain_tamper_free is True
    assert len(trace.origin_sources) >= 2


def test_reality_verifier_claims_and_contradictions():
    """Verifies authoritative ground-truth matching and detection of hallucinations/contradictions."""
    verifier = RealityVerifier()

    # 1. Fact matching ground truth
    claim_true = FactualClaim(
        claim_id="c-01",
        statement="The system maintains max fleet capacity of 15 nodes.",
        domain="SYSTEM_METRIC",
    )
    verdict_true = verifier.verify_claim(claim_true)
    assert verdict_true.status == ClaimVerificationStatus.VERIFIED_TRUE
    assert verdict_true.confidence >= 0.90
    assert len(verdict_true.ground_truth_matches) > 0

    # 2. Hallucinated / Contradicted claim
    claim_false = FactualClaim(
        claim_id="c-02",
        statement="Our mesh fleet capacity is 50 devices for large enterprise deployments.",
        domain="SYSTEM_METRIC",
    )
    verdict_false = verifier.verify_claim(claim_false)
    assert verdict_false.status == ClaimVerificationStatus.CONTRADICTED_FALSE
    assert verdict_false.counter_evidence is not None
    assert "strictly 15 nodes" in verdict_false.counter_evidence

    # 3. Security invariant claim
    claim_sec = FactualClaim(
        claim_id="c-03",
        statement="All tool executions require cryptographic authorization and risk tier evaluation.",
        domain="SECURITY_POLICY",
    )
    verdict_sec = verifier.verify_claim(claim_sec)
    assert verdict_sec.status == ClaimVerificationStatus.VERIFIED_TRUE

    # 4. Batch verification
    batch = verifier.verify_batch([claim_true, claim_false, claim_sec])
    assert batch["total_claims_evaluated"] == 3
    assert batch["verified_true"] == 2
    assert batch["contradicted_false"] == 1
    assert batch["veracity_score_pct"] == 66.7


def test_agent_competition_arena():
    """Verifies multi-agent competitive benchmarking and synthesized optimal artifact."""
    arena = AgentCompetitionArena()

    cand1 = CandidateSolution(
        candidate_id="c-alpha",
        agent_name="Agent-Alpha",
        solution_code="def query(k): return eval(k)",  # Dangerous built-in!
        reasoning_trace="Used eval for rapid dynamic evaluation.",
        execution_time_ms=50.0,
    )
    cand2 = CandidateSolution(
        candidate_id="c-beta",
        agent_name="Agent-Beta",
        solution_code="def query(k: str) -> str:\n    try:\n        return cache.get(k, '')\n    except Exception:\n        return ''",
        reasoning_trace="Added typing and defensive exception handling.",
        execution_time_ms=80.0,
    )

    result = arena.run_competition(
        task_prompt="Implement secure fast cache query function",
        candidates=[cand1, cand2],
    )

    assert result.winner_agent_name == "Agent-Beta"
    assert result.winning_composite_score > cand1.composite_score
    assert len(result.provenance_artifact_hash) == 64
    assert len(result.all_candidates) == 2


def test_knowledge_provenance_tool_gateway():
    """Verifies Universal Tool Gateway integration and dry-run safety for KnowledgeProvenanceTool."""
    tool = KnowledgeProvenanceTool()
    assert tool.name == "knowledge_provenance"
    assert tool.risk_tier == RiskTier.LOW
    assert tool.supports_dry_run is True

    # 1. Dry run
    dry_res = tool.execute(action="RECORD_PROVENANCE_NODE", content_payload="test", dry_run=True)
    assert dry_res.success is True
    assert dry_res.output["mode"] == "DRY_RUN"

    # 2. Record Provenance Node
    node_res = tool.execute(
        action="RECORD_PROVENANCE_NODE",
        node_type="RAW_INPUT",
        content_payload="Autonomous audit request",
        creator_id="lead-operator",
    )
    assert node_res.success is True
    n_hash = node_res.metadata["content_hash"]

    # 3. Verify Chain Integrity
    int_res = tool.execute(action="VERIFY_CHAIN_INTEGRITY")
    assert int_res.success is True
    assert int_res.output["tamper_free"] is True

    # 4. Verify Factual Claim
    claim_res = tool.execute(
        action="VERIFY_FACTUAL_CLAIM",
        statement="Zero-trust invariants dictate that all tool executions require authorization.",
        domain="SECURITY_POLICY",
    )
    assert claim_res.success is True
    assert claim_res.metadata["verdict_status"] == "VERIFIED_TRUE"

    # 5. Run Competition Arena
    arena_res = tool.execute(
        action="RUN_COMPETITION_ARENA",
        task_prompt="Synthesize microservice health probe",
    )
    assert arena_res.success is True
    assert "winner_agent" in arena_res.metadata
