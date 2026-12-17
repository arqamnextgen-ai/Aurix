"""Unit tests for Milestone 27: Multi-Agent Consensus, AI Negotiation Layer & Arena Tournament."""

import pytest
from typing import Dict, Any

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
from aurix.security.risk_tiers import RiskTier


def test_byzantine_consensus_voting_and_strategies():
    protocol = ByzantineConsensusProtocol()

    # 1. Supermajority proposal (66.7% required)
    prop = protocol.submit_proposal(
        title="Promote Canary v2.4 to Production Fleet",
        proposed_action="PROMOTE_CANARY",
        arguments={"canary_id": "v2.4", "target_hosts": 10},
        risk_tier=RiskTier.MEDIUM,
        required_strategy=ConsensusStrategy.SUPERMAJORITY,
        proposer_id="DevOpsAgent",
        proposal_id="prop-canary-01",
    )
    assert prop.proposal_id == "prop-canary-01"
    assert prop.status == ConsensusStatus.PENDING

    # Cast votes: 3 Approvals, 1 Reject -> 75% approval >= 66.7%
    protocol.cast_vote("prop-canary-01", "QA_Agent", "QA", VoteDecision.APPROVE, confidence=0.95, critique="Passes all integration tests")
    protocol.cast_vote("prop-canary-01", "Sec_Agent", "Security", VoteDecision.APPROVE, confidence=0.90, critique="Zero vulnerabilities found")
    protocol.cast_vote("prop-canary-01", "Perf_Agent", "Performance", VoteDecision.APPROVE, confidence=0.88, critique="P99 latency nominal")
    protocol.cast_vote("prop-canary-01", "Cost_Agent", "Finance", VoteDecision.REJECT, confidence=0.80, critique="Hourly burn up by 5%")

    eval_result = protocol.evaluate_consensus("prop-canary-01")
    assert eval_result["ratified"] is True
    assert eval_result["status"] == ConsensusStatus.RATIFIED.value
    assert eval_result["approval_ratio"] == 0.75
    assert eval_result["ratification_certificate"] is not None
    assert "sha256_signature" in eval_result["ratification_certificate"]

    # 2. Unanimous proposal with a Challenge
    prop_crit = protocol.submit_proposal(
        title="Emergency Database Schema Truncate",
        proposed_action="DROP_STALE_TABLES",
        required_strategy=ConsensusStrategy.UNANIMOUS,
        proposal_id="prop-crit-02",
    )
    protocol.cast_vote("prop-crit-02", "Sec_Agent", "Security", VoteDecision.APPROVE, confidence=0.95)
    protocol.cast_vote("prop-crit-02", "Data_Agent", "DataOps", VoteDecision.CHALLENGE, critique="Backup snapshot not confirmed")

    eval_crit = protocol.evaluate_consensus("prop-crit-02")
    assert eval_crit["ratified"] is False
    assert eval_crit["status"] == ConsensusStatus.REJECTED.value

    # 3. Byzantine Fault Detection
    prop_byz = protocol.submit_proposal(
        title="Upgrade Memory Limits",
        proposed_action="SET_MEM",
        required_strategy=ConsensusStrategy.BYZANTINE_FAULT_TOLERANT,
        proposal_id="prop-byz-03",
    )
    # Suspect approval with near zero confidence
    protocol.cast_vote("prop-byz-03", "Rogue_Agent", "Unknown", VoteDecision.APPROVE, confidence=0.10)
    protocol.cast_vote("prop-byz-03", "Node_1", "Worker", VoteDecision.APPROVE, confidence=0.90)
    protocol.cast_vote("prop-byz-03", "Node_2", "Worker", VoteDecision.APPROVE, confidence=0.90)

    eval_byz = protocol.evaluate_consensus("prop-byz-03")
    assert len(eval_byz["byzantine_faults_detected"]) >= 1
    assert "suspect confidence" in eval_byz["byzantine_faults_detected"][0]


def test_multi_agent_negotiation_layer_and_compromise():
    negotiator = MultiAgentNegotiator()

    session = negotiator.start_session(
        title="Cache TTL & Memory Budget Configuration",
        participating_agents=["SecurityAgent", "SpeedAgent", "CostAgent"],
        max_rounds=3,
        session_id="neg-cache-01",
    )
    assert session.session_id == "neg-cache-01"
    assert session.status == NegotiationStatus.OPEN

    # Add competing constraints
    # SecurityAgent: wants max_ttl_seconds <= 300 (fresh tokens)
    negotiator.add_constraint(
        session_id="neg-cache-01",
        agent_id="SecurityAgent",
        domain=ConstraintDomain.SECURITY,
        target_metric="max_ttl_seconds",
        required_value=300.0,
        operator="LESS_THAN_OR_EQUAL",
        strictness=0.4,
    )
    # SpeedAgent: wants max_ttl_seconds >= 600 (higher hit rate)
    negotiator.add_constraint(
        session_id="neg-cache-01",
        agent_id="SpeedAgent",
        domain=ConstraintDomain.LATENCY_PERFORMANCE,
        target_metric="max_ttl_seconds",
        required_value=600.0,
        operator="GREATER_THAN_OR_EQUAL",
        strictness=0.5,
    )

    # Round 1: Extreme offer from SpeedAgent (ttl=1200 is way above 300 for SecurityAgent)
    offer1 = negotiator.submit_offer(
        session_id="neg-cache-01",
        proposing_agent_id="SpeedAgent",
        parameters={"max_ttl_seconds": 1200.0},
    )
    assert offer1.round_number == 1
    # Should not resolve yet
    assert negotiator.get_session("neg-cache-01").status == NegotiationStatus.OPEN

    # Round 2: Balanced compromise offer (ttl=450 satisfies both >= 0.70 threshold)
    offer2 = negotiator.submit_offer(
        session_id="neg-cache-01",
        proposing_agent_id="SecurityAgent",
        parameters={"max_ttl_seconds": 450.0},
        concessions=["Agreed to 450s intermediate TTL"],
    )
    assert offer2.round_number == 2
    sess = negotiator.get_session("neg-cache-01")
    assert sess.status == NegotiationStatus.RESOLVED_COMPROMISE
    assert sess.agreed_solution is not None


def test_negotiation_deadlock_arbitration():
    negotiator = MultiAgentNegotiator()

    session = negotiator.start_session(
        title="Strict Conflict Session",
        participating_agents=["AgentA", "AgentB"],
        max_rounds=2,
    )

    negotiator.add_constraint(
        session_id=session.session_id,
        agent_id="AgentA",
        domain=ConstraintDomain.BUDGET_COST,
        target_metric="spend_usd",
        required_value=10.0,
        strictness=1.0,
    )
    negotiator.add_constraint(
        session_id=session.session_id,
        agent_id="AgentB",
        domain=ConstraintDomain.FEATURE_SCOPE,
        target_metric="spend_usd",
        required_value=100.0,
        operator="GREATER_THAN_OR_EQUAL",
        strictness=1.0,
    )

    # Round 1: extreme
    negotiator.submit_offer(session.session_id, "AgentB", parameters={"spend_usd": 150.0})
    # Round 2: extreme -> exceeds max_rounds=2 -> deadlocks into arbitration
    negotiator.submit_offer(session.session_id, "AgentA", parameters={"spend_usd": 5.0})

    updated_session = negotiator.get_session(session.session_id)
    assert updated_session.status == NegotiationStatus.ARBITRATED
    assert "AUTOMATED_ARBITRATION" in updated_session.agreed_solution["resolution_type"]
    assert updated_session.agreed_solution["parameters"]["spend_usd"] == 55.0


def test_arena_tournament_lifecycle_and_ratification():
    arena = ArenaTournamentOrchestrator()

    tourn = arena.create_tournament(
        title="High-Throughput Token Bucket Rate Limiter",
        task_prompt="Implement thread-safe, lock-free token bucket in Python",
        format=TournamentFormat.SWARM_SHOWDOWN,
        rubric_weights={"correctness": 0.40, "security": 0.30, "efficiency": 0.30},
        tournament_id="tourn-ratelimit-01",
    )
    assert tourn.tournament_id == "tourn-ratelimit-01"

    # Contestant A: Good correctness, lower efficiency
    arena.submit_candidate(
        tournament_id="tourn-ratelimit-01",
        agent_id="Agent_Standard",
        solution_code="class TokenBucket: def __init__(...): pass",
        rationale="Standard mutex implementation",
        rubric_scores={"correctness": 90.0, "security": 85.0, "efficiency": 70.0},
    )

    # Contestant B: High efficiency, high security
    arena.submit_candidate(
        tournament_id="tourn-ratelimit-01",
        agent_id="Agent_Optimized",
        solution_code="class LockFreeTokenBucket: def __init__(...): pass",
        rationale="Atomic CAS based token bucket",
        rubric_scores={"correctness": 95.0, "security": 92.0, "efficiency": 98.0},
    )

    result = arena.evaluate_tournament("tourn-ratelimit-01", auto_propose_consensus=True)
    assert result["winner_agent_id"] == "Agent_Optimized"
    assert result["winning_composite_score"] > 90.0
    assert len(result["rankings"]) == 2
    assert result["consensus_proposal"] is not None

    # Cast votes to ratify winning solution
    proposal_id = result["consensus_proposal"]["proposal_id"]
    arena.consensus_engine.cast_vote(proposal_id, "Reviewer_1", "CodeReviewer", VoteDecision.APPROVE, confidence=0.95)
    arena.consensus_engine.cast_vote(proposal_id, "Reviewer_2", "SecReviewer", VoteDecision.APPROVE, confidence=0.92)

    rat_res = arena.consensus_engine.evaluate_consensus(proposal_id)
    assert rat_res["ratified"] is True


def test_agent_consensus_tool_gateway_governance():
    gateway = UniversalToolGateway()
    tool = MultiAgentConsensusTool()
    gateway.register_tool(tool)

    # 1. Dry run
    dry_res = gateway.execute_request(
        ToolRequest(
            tool_name="agent_consensus",
            arguments={"action": "SUBMIT_PROPOSAL", "title": "Test Dry Run"},
            dry_run=True,
        )
    )
    assert dry_res.success is True
    assert dry_res.dry_run is True

    # 2. Live Proposal via Gateway
    prop_res = gateway.execute_request(
        ToolRequest(
            tool_name="agent_consensus",
            arguments={
                "action": "SUBMIT_PROPOSAL",
                "title": "Enable Distributed Fleet Sync",
                "proposed_action": "ENABLE_P2P_MESH",
                "required_strategy": "SUPERMAJORITY",
                "proposal_id": "gw-prop-01",
            },
        )
    )
    assert prop_res.success is True
    assert prop_res.output["proposal_id"] == "gw-prop-01"

    # 3. Cast Votes via Gateway
    vote_res = gateway.execute_request(
        ToolRequest(
            tool_name="agent_consensus",
            arguments={
                "action": "CAST_VOTE",
                "proposal_id": "gw-prop-01",
                "voter_id": "Agent_Alfa",
                "decision": "APPROVE",
                "confidence": 0.95,
            },
        )
    )
    assert vote_res.success is True
    assert vote_res.output["votes_count"] == 1

    # 4. Negotiation via Gateway
    neg_res = gateway.execute_request(
        ToolRequest(
            tool_name="agent_consensus",
            arguments={
                "action": "START_NEGOTIATION",
                "title": "Gateway SLA Negotiation",
                "participating_agents": ["Agent1", "Agent2"],
                "session_id": "gw-neg-01",
            },
        )
    )
    assert neg_res.success is True
    assert neg_res.output["session_id"] == "gw-neg-01"

    # 5. Tournament via Gateway
    tourn_res = gateway.execute_request(
        ToolRequest(
            tool_name="agent_consensus",
            arguments={
                "action": "CREATE_TOURNAMENT",
                "title": "Gateway Tournament",
                "task_prompt": "Optimize SQL queries",
                "tournament_id": "gw-tourn-01",
            },
        )
    )
    assert tourn_res.success is True
    assert tourn_res.output["tournament_id"] == "gw-tourn-01"


def test_consensus_error_handling():
    tool = MultiAgentConsensusTool()

    # Missing proposal title
    err1 = tool.execute(action="SUBMIT_PROPOSAL")
    assert err1.success is False
    assert "title and proposed_action are required" in err1.error

    # Voting on non-existent proposal
    err2 = tool.execute(action="CAST_VOTE", proposal_id="non_existent", voter_id="v1")
    assert err2.success is False

    # Unsupported action
    err3 = tool.execute(action="UNSUPPORTED_ACTION")
    assert err3.success is False
    assert "Unsupported action" in err3.error
