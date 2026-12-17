"""Demonstration Script for AURIX Milestone 27: Agent Competition Arena & Multi-Agent Consensus Protocol.

Demonstrates:
1. Multi-Agent Byzantine Consensus Protocol with Quorum & Fault Detection.
2. AI Negotiation Layer resolving conflicting constraints across specialized agents.
3. Automated deadlock arbitration synthesizing Pareto-optimal compromises.
4. Parallel tournament competition with objective weighted rubric benchmarking.
5. Governed Universal Tool Gateway execution under zero-trust policies.
"""

import os
import sys

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from aurix.consensus.consensus_engine import (
    ByzantineConsensusProtocol,
    ConsensusStrategy,
    VoteDecision,
    ConsensusStatus,
)
from aurix.consensus.negotiation_layer import (
    MultiAgentNegotiator,
    ConstraintDomain,
    NegotiationStatus,
)
from aurix.consensus.arena_orchestrator import (
    ArenaTournamentOrchestrator,
    TournamentFormat,
)
from aurix.tools.consensus_tool import MultiAgentConsensusTool
from aurix.tools.gateway import UniversalToolGateway
from aurix.tools.base import ToolRequest


def run_demo() -> None:
    print("================================================================================")
    print("AURIX MILESTONE 27: Multi-Agent Consensus, Negotiation & Arena Demo")
    print("================================================================================\n")

    # --------------------------------------------------------------------------
    # Stage 1: Byzantine Fault Tolerant Consensus Protocol
    # --------------------------------------------------------------------------
    print("[1/5] Multi-Agent Byzantine Consensus Protocol Execution")
    consensus = ByzantineConsensusProtocol()

    prop = consensus.submit_proposal(
        title="Deploy Critical Hotfix to Core Autonomous Kernel",
        proposed_action="DEPLOY_KERNEL_HOTFIX",
        arguments={"component": "kernel", "sha": "e9b207a", "replicas": 5},
        required_strategy=ConsensusStrategy.SUPERMAJORITY,
        proposer_id="DevOpsAgent",
        proposal_id="prop-hotfix-88",
    )
    print(f"  Submitted Proposal ID: {prop.proposal_id}")
    print(f"  Title: '{prop.title}'")
    print(f"  Required Strategy: {prop.required_strategy.value}")

    # Casting diverse agent votes
    consensus.cast_vote(prop.proposal_id, "SecOps_Agent", "Security", VoteDecision.APPROVE, confidence=0.98, critique="Audit passed 0 CVEs")
    consensus.cast_vote(prop.proposal_id, "QA_Agent", "QA", VoteDecision.APPROVE, confidence=0.95, critique="Passes 226/226 regression tests")
    consensus.cast_vote(prop.proposal_id, "Arch_Agent", "Architect", VoteDecision.APPROVE, confidence=0.90, critique="Interface parity verified")
    consensus.cast_vote(prop.proposal_id, "FinOps_Agent", "Cost", VoteDecision.REJECT, confidence=0.75, critique="Requires additional burst budget")

    eval_result = consensus.evaluate_consensus(prop.proposal_id)
    print(f"  Evaluation Verdict: Status = {eval_result['status']} (Ratified: {eval_result['ratified']})")
    print(f"  Approval Ratio: {eval_result['approval_ratio']:.1%} (Required: >= 66.7%)")
    print(f"  Votes Breakdown: Approves={eval_result['votes_breakdown']['approves']}, Rejects={eval_result['votes_breakdown']['rejects']}")
    cert = eval_result["ratification_certificate"]
    print(f"  Cryptographic Ratification Cert ID: {cert['certificate_id']}")
    print(f"  SHA-256 Signature: {cert['sha256_signature']}")
    print()

    # --------------------------------------------------------------------------
    # Stage 2: Multi-Agent Constraint Negotiation & Compromise
    # --------------------------------------------------------------------------
    print("[2/5] AI Negotiation Layer: Balancing Conflicting Priorities")
    negotiator = MultiAgentNegotiator()

    session = negotiator.start_session(
        title="Fleet Telemetry Sync Frequency Negotiation",
        participating_agents=["TelemetryAgent", "BatteryAgent", "NetworkAgent"],
        max_rounds=3,
        session_id="neg-telemetry-01",
    )
    print(f"  Started Session: '{session.title}' (ID: {session.session_id})")

    # Conflicting constraints
    c1 = negotiator.add_constraint(
        session_id=session.session_id,
        agent_id="TelemetryAgent",
        domain=ConstraintDomain.LATENCY_PERFORMANCE,
        target_metric="sync_interval_sec",
        required_value=10.0,
        operator="LESS_THAN_OR_EQUAL",
        strictness=0.5,
        description="Prefers low latency telemetry (<= 10s)",
    )
    c2 = negotiator.add_constraint(
        session_id=session.session_id,
        agent_id="BatteryAgent",
        domain=ConstraintDomain.FEATURE_SCOPE,
        target_metric="sync_interval_sec",
        required_value=20.0,
        operator="GREATER_THAN_OR_EQUAL",
        strictness=0.7,
        description="Preserve battery life with longer sleep intervals (>= 20s)",
    )
    print(f"  Registered {len(session.constraints)} Competing Constraints:")
    print(f"    - [{c1.agent_id}] {c1.target_metric} <= {c1.required_value} (Strictness: {c1.strictness})")
    print(f"    - [{c2.agent_id}] {c2.target_metric} >= {c2.required_value} (Strictness: {c2.strictness})")

    # Round 1: Extreme offer
    off1 = negotiator.submit_offer(session.session_id, "TelemetryAgent", parameters={"sync_interval_sec": 2.0})
    print(f"  Round 1 Offer: TelemetryAgent proposed {off1.parameters} -> Utility: {off1.utility_score:.2f} (Status: {negotiator.get_session(session.session_id).status.value})")

    # Round 2: Compromise offer
    off2 = negotiator.submit_offer(
        session.session_id,
        "NetworkAgent",
        parameters={"sync_interval_sec": 16.0},
        concessions=["Adopted 16s balanced compromise"],
    )
    updated_sess = negotiator.get_session(session.session_id)
    print(f"  Round 2 Offer: NetworkAgent proposed {off2.parameters} -> Utility: {off2.utility_score:.2f} (Status: {updated_sess.status.value})")
    print(f"  Compromise Solution: {updated_sess.agreed_solution['parameters']} ({updated_sess.agreed_solution['resolution_type']})")
    print()

    # --------------------------------------------------------------------------
    # Stage 3: Automated Deadlock Arbitration
    # --------------------------------------------------------------------------
    print("[3/5] Automated Deadlock Arbitration for Intractable Conflicts")
    deadlock_sess = negotiator.start_session(
        title="Extreme Security vs Development Speed Stalemate",
        participating_agents=["StrictSecurityAgent", "RapidDevAgent"],
        max_rounds=2,
    )
    negotiator.add_constraint(deadlock_sess.session_id, "StrictSecurityAgent", ConstraintDomain.SECURITY, "review_hours", 24.0, operator="GREATER_THAN_OR_EQUAL", strictness=1.0)
    negotiator.add_constraint(deadlock_sess.session_id, "RapidDevAgent", ConstraintDomain.LATENCY_PERFORMANCE, "review_hours", 1.0, operator="LESS_THAN_OR_EQUAL", strictness=1.0)

    # Force deadlock beyond max rounds
    negotiator.submit_offer(deadlock_sess.session_id, "RapidDevAgent", parameters={"review_hours": 0.5})
    negotiator.submit_offer(deadlock_sess.session_id, "StrictSecurityAgent", parameters={"review_hours": 48.0})

    arbi_sess = negotiator.get_session(deadlock_sess.session_id)
    print(f"  Deadlock Triggered: Session Status = {arbi_sess.status.value}")
    print(f"  Arbitration Result: {arbi_sess.agreed_solution['parameters']}")
    print(f"  Arbitration Rationale: {arbi_sess.arbitration_rationale}")
    print()

    # --------------------------------------------------------------------------
    # Stage 4: Agent Competition Arena & Consensus Ratification
    # --------------------------------------------------------------------------
    print("[4/5] Agent Competition Arena Tournament & Winning Solution Consensus")
    arena = ArenaTournamentOrchestrator(consensus_engine=consensus, negotiator=negotiator)

    tourn = arena.create_tournament(
        title="Zero-Trust RPC Authentication Interceptor Tournament",
        task_prompt="Synthesize high-performance cryptographic RPC token validator",
        format=TournamentFormat.SWARM_SHOWDOWN,
        rubric_weights={"correctness": 0.40, "security": 0.35, "efficiency": 0.25},
    )
    print(f"  Created Tournament: '{tourn.title}' (ID: {tourn.tournament_id})")

    # Candidate 1: Standard
    arena.submit_candidate(
        tournament_id=tourn.tournament_id,
        agent_id="Agent_Baseline",
        solution_code="def validate_token(t): return hmac_sha256(t)",
        rationale="Synchronous HMAC verification",
        rubric_scores={"correctness": 88.0, "security": 85.0, "efficiency": 72.0},
    )

    # Candidate 2: Apex
    arena.submit_candidate(
        tournament_id=tourn.tournament_id,
        agent_id="Agent_Apex_Specialist",
        solution_code="def validate_token_fast(t): return simd_ed25519_verify(t)",
        rationale="Vectorized zero-alloc Ed25519 verification",
        rubric_scores={"correctness": 98.0, "security": 96.0, "efficiency": 95.0},
    )

    tourn_eval = arena.evaluate_tournament(tourn.tournament_id, auto_propose_consensus=True)
    print(f"  Tournament Evaluated: Winner = {tourn_eval['winner_agent_id']} (Score: {tourn_eval['winning_composite_score']})")
    for r in tourn_eval["rankings"]:
        print(f"    Rank #{r['rank']}: {r['agent_id']} -> Score: {r['composite_score']}")

    # Consensus validation of winner
    win_prop_id = tourn_eval["consensus_proposal"]["proposal_id"]
    print(f"  Auto-Generated Consensus Proposal ID: {win_prop_id}")
    consensus.cast_vote(win_prop_id, "LeadArchitect", "Architect", VoteDecision.APPROVE, confidence=0.99)
    consensus.cast_vote(win_prop_id, "SecOfficer", "Security", VoteDecision.APPROVE, confidence=0.96)
    consensus.cast_vote(win_prop_id, "QALead", "QA", VoteDecision.APPROVE, confidence=0.95)

    tourn_consensus = consensus.evaluate_consensus(win_prop_id)
    print(f"  Winning Solution Consensus Ratification: {tourn_consensus['status']} (Ratified: {tourn_consensus['ratified']})")
    print()

    # --------------------------------------------------------------------------
    # Stage 5: Governed Universal Tool Gateway Integration
    # --------------------------------------------------------------------------
    print("[5/5] Governed Universal Tool Gateway Execution & Dry-Run")
    gateway = UniversalToolGateway()
    tool = MultiAgentConsensusTool(
        consensus_protocol=consensus,
        negotiator=negotiator,
        tournament_orchestrator=arena,
    )
    gateway.register_tool(tool)

    # Dry-run
    dry_req = ToolRequest(
        tool_name="agent_consensus",
        arguments={"action": "SUBMIT_PROPOSAL", "title": "Gateway Dry Run Test"},
        dry_run=True,
    )
    dry_res = gateway.execute_request(dry_req)
    print(f"  Dry-Run Execution: Success={dry_res.success} | Dry-Run={dry_res.dry_run}")
    print(f"  Simulated Output: {dry_res.output}")

    # Live Gateway execution: Submit Proposal & Cast vote
    submit_req = ToolRequest(
        tool_name="agent_consensus",
        arguments={
            "action": "SUBMIT_PROPOSAL",
            "title": "Gateway Production Configuration Policy",
            "proposed_action": "ENFORCE_GATEWAY_POLICY",
            "proposal_id": "gw-prop-stage5",
        },
    )
    submit_res = gateway.execute_request(submit_req)
    print(f"  Live Gateway SUBMIT_PROPOSAL Execution: Success={submit_res.success} (ID: {submit_res.output['proposal_id']})")

    live_req = ToolRequest(
        tool_name="agent_consensus",
        arguments={
            "action": "CAST_VOTE",
            "proposal_id": "gw-prop-stage5",
            "voter_id": "UniversalGatewayAgent",
            "agent_role": "GatewayMonitor",
            "decision": "APPROVE",
            "confidence": 0.99,
            "critique": "Gateway security policy compliance verified",
        },
    )
    live_res = gateway.execute_request(live_req)
    print(f"  Live Gateway CAST_VOTE Execution: Success={live_res.success}")
    print(f"  Updated Total Votes on Proposal: {live_res.output['votes_count']}")
    print()

    print("================================================================================")
    print("AURIX MILESTONE 27: Multi-Agent Consensus & Negotiation Verified!")
    print("================================================================================")


if __name__ == "__main__":
    run_demo()
