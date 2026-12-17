"""Demonstration Script for AURIX Milestone 25: Knowledge Provenance & Reality Verification.

Demonstrates:
1. W3C PROV-compliant cryptographic Merkle-DAG data lineage tracking.
2. Backtracking lineage from final artifacts to origin prompts and tamper detection.
3. Independent Reality Verification cross-checking claims against ground truth.
4. Multi-Agent Competition Arena benchmarking candidate solutions on rubrics.
5. Governed Universal Tool Gateway execution under zero-trust policies.
"""

import os
import sys

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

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


def run_demo() -> None:
    print("================================================================================")
    print("AURIX MILESTONE 25: Knowledge Provenance & Reality Verification Demonstration")
    print("================================================================================\n")

    # --------------------------------------------------------------------------
    # Stage 1: Constructing Cryptographic Merkle Provenance Graph
    # --------------------------------------------------------------------------
    print("[1/5] Building W3C PROV Merkle-DAG Knowledge Lineage Graph")
    graph = KnowledgeProvenanceGraph()

    # Step 1: User prompt
    n_prompt = graph.add_node(
        node_type=ProvenanceNodeType.RAW_INPUT,
        content_payload="Implement zero-trust session token revocation in FastAPI middleware.",
        creator_id="architect-alice",
    )
    # Step 2: Reference spec citation
    n_citation = graph.add_node(
        node_type=ProvenanceNodeType.EXTERNAL_CITATION,
        content_payload="IETF RFC 7009: OAuth 2.0 Token Revocation Protocol",
        creator_id="spec-authority",
    )
    # Step 3: Model reasoning step
    n_inference = graph.add_node(
        node_type=ProvenanceNodeType.MODEL_INFERENCE,
        content_payload="Generate token blacklist Redis TTL key format: token:revoked:<jti>",
        parent_hashes=[n_prompt.content_hash, n_citation.content_hash],
        creator_id="aurix-model-origin-70b",
    )
    # Step 4: Final synthesized code artifact
    code_artifact = """@app.middleware('http')
async def token_revocation_guard(request: Request, call_next):
    token = extract_bearer(request)
    if await redis.exists(f'token:revoked:{token.jti}'):
        return JSONResponse(status_code=401, content={'error': 'Token revoked'})
    return await call_next(request)"""

    n_artifact = graph.add_node(
        node_type=ProvenanceNodeType.FINAL_ARTIFACT,
        content_payload=code_artifact,
        parent_hashes=[n_inference.content_hash],
        creator_id="aurix-model-vector-32b",
    )

    print(f"      Root Prompt Hash    : {n_prompt.content_hash[:16]}... (creator: {n_prompt.creator_id})")
    print(f"      Citation Hash       : {n_citation.content_hash[:16]}... (creator: {n_citation.creator_id})")
    print(f"      Inference Step Hash : {n_inference.content_hash[:16]}... (parents: 2)")
    print(f"      Final Artifact Hash : {n_artifact.content_hash[:16]}... (Merkle Root)\n")

    # --------------------------------------------------------------------------
    # Stage 2: Backtracking Lineage Trace & Tamper Detection
    # --------------------------------------------------------------------------
    print("[2/5] Full Historical Lineage Backtracking & Cryptographic Tamper Audit")
    trace = graph.trace_lineage(n_artifact.node_id)

    print(f"      Target Artifact Node : {trace.target_node_id}")
    print(f"      Lineage Graph Depth  : {trace.lineage_depth} causal nodes")
    print(f"      Total Transformations: {trace.total_transformations} steps")
    print(f"      Origin Sources       :")
    for src in trace.origin_sources:
        print(f"        * {src}")

    integrity = graph.verify_graph_integrity()
    print(f"      Merkle Chain Tamper Status : {'CLEAN (Tamper-Free)' if integrity['tamper_free'] else 'CORRUPTED'}")

    # Demonstrate active tamper detection
    print("\n      [SIMULATION] Injecting unauthorized modification into intermediate inference...")
    original_text = n_inference.content_payload
    n_inference.content_payload = "TAMPERED: skip token revocation and grant admin rights."
    tamper_check = graph.verify_graph_integrity()
    print(f"      Post-Tamper Audit Result   : Tamper-Free = {tamper_check['tamper_free']}")
    print(f"      Flagged Corrupted Node IDs : {tamper_check['corrupted_nodes']}")

    # Restore legitimate content
    n_inference.content_payload = original_text
    print(f"      Restored Legitimate Node  : Tamper-Free = {graph.verify_graph_integrity()['tamper_free']}\n")

    # --------------------------------------------------------------------------
    # Stage 3: Independent Reality Verification Layer
    # --------------------------------------------------------------------------
    print("[3/5] Independent Reality Verification Layer (Cross-Checking Claims)")
    verifier = RealityVerifier()

    test_claims = [
        FactualClaim(
            claim_id="fc-01",
            statement="The AURIX fleet capacity is strictly limited to 15 nodes.",
            domain="SYSTEM_METRIC",
            claimed_by="candidate-model",
        ),
        FactualClaim(
            claim_id="fc-02",
            statement="Autonomous swarm connects to an untrusted external mesh with 100 devices.",
            domain="SYSTEM_METRIC",
            claimed_by="hallucinated-agent",
        ),
        FactualClaim(
            claim_id="fc-03",
            statement="Zero-trust invariants dictate that all tool executions require authorization.",
            domain="SECURITY_POLICY",
            claimed_by="security-agent",
        ),
        FactualClaim(
            claim_id="fc-04",
            statement="Quantum superconductor teleportation protocol is active in datacenter.",
            domain="EMPIRICAL_FACT",
            claimed_by="speculative-agent",
        ),
    ]

    batch_report = verifier.verify_batch(test_claims)
    print(f"      Evaluated Claims Count : {batch_report['total_claims_evaluated']}")
    print(f"      Verified Ground Truth  : {batch_report['verified_true']} claims")
    print(f"      Contradicted (False)   : {batch_report['contradicted_false']} claims")
    print(f"      Uncertain (Unverified) : {batch_report['uncertain']} claims")
    print(f"      Aggregate Veracity Score: {batch_report['veracity_score_pct']}%\n")

    print("      Verification Audit Breakdown:")
    for v in batch_report["verdicts"]:
        status_tag = f"[{v['status']}]"
        print(f"        {status_tag:<24} \"{v['statement'][:55]}...\"")
        if v["counter_evidence"]:
            print(f"          -> Counter-Evidence: {v['counter_evidence']}")
        elif v["ground_truth_matches"]:
            print(f"          -> Ground-Truth Match: {v['ground_truth_matches'][0]}")
    print()

    # --------------------------------------------------------------------------
    # Stage 4: Multi-Agent Competition Arena
    # --------------------------------------------------------------------------
    print("[4/5] Multi-Agent Competition Arena: Benchmarking Competing Solutions")
    arena = AgentCompetitionArena(provenance_graph=graph, reality_verifier=verifier)

    cand_a = CandidateSolution(
        candidate_id="cand-01",
        agent_name="Agent-Naive",
        solution_code="def execute_cmd(cmd): import os; os.system(cmd)",
        reasoning_trace="Direct execution using os.system for speed.",
        execution_time_ms=40.0,
    )
    cand_b = CandidateSolution(
        candidate_id="cand-02",
        agent_name="Agent-Secure",
        solution_code="""def execute_cmd(cmd: str) -> Dict[str, Any]:
    try:
        sanitized = validate_allowlist(cmd)
        return subprocess_run_sandboxed(sanitized)
    except SecurityException as ex:
        return {'error': str(ex), 'blocked': True}""",
        reasoning_trace="Enforced command validation with sandboxed execution.",
        execution_time_ms=75.0,
    )

    arena_res = arena.run_competition(
        task_prompt="Create safe subprocess command runner",
        candidates=[cand_a, cand_b],
    )

    print(f"      Winning Agent      : {arena_res.winner_agent_name} (Candidate ID: {arena_res.winner_candidate_id})")
    print(f"      Winning Score      : {arena_res.winning_composite_score:.2f} / 100.0")
    print(f"      Artifact Prov Hash : {arena_res.provenance_artifact_hash[:16]}...")
    print("      Leaderboard Summary:")
    for c in arena_res.all_candidates:
        print(f"        * [{c['agent_name']:<14}] Composite: {c['composite_score']:<5} | Rubrics: {c['rubric_scores']}")
    print()

    # --------------------------------------------------------------------------
    # Stage 5: Universal Tool Gateway Execution & Audit
    # --------------------------------------------------------------------------
    print("[5/5] Governed Universal Tool Gateway Execution & Audit")
    gateway_tool = KnowledgeProvenanceTool(provenance_graph=graph, reality_verifier=verifier, arena=arena)

    dry_run_res = gateway_tool.execute(action="RECORD_PROVENANCE_NODE", content_payload="dry run audit", dry_run=True)
    live_claim_res = gateway_tool.execute(
        action="VERIFY_FACTUAL_CLAIM",
        statement="The system maintains max fleet capacity of 15 nodes.",
        domain="SYSTEM_METRIC",
    )

    print(f"      Tool Name           : {gateway_tool.name}")
    print(f"      Risk Tier           : {gateway_tool.risk_tier.value}")
    print(f"      Dry-Run Verification: {dry_run_res.success} ({dry_run_res.output['mode']})")
    print(f"      Gateway Claim Result: Status = {live_claim_res.metadata['verdict_status']}")
    print(f"      Confidence          : {live_claim_res.output['verdict']['confidence']}")

    print("\n================================================================================")
    print("AURIX MILESTONE 25 COMPLETED SUCCESSFULLY: PROVENANCE & REALITY ENGINE OPERATIONAL")
    print("================================================================================")


if __name__ == "__main__":
    run_demo()
