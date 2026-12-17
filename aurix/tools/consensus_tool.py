"""Universal Tool Gateway adapter for Multi-Agent Consensus, Negotiation & Tournament Arena.

Provides governed access to Byzantine fault tolerant voting, multi-agent constraint negotiation,
and tournament challenges with cryptographic consensus ratification.
"""

from typing import Any, Dict, List, Optional
import uuid

from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier
from aurix.consensus.consensus_engine import (
    ByzantineConsensusProtocol,
    ConsensusStrategy,
    VoteDecision,
)
from aurix.consensus.negotiation_layer import (
    MultiAgentNegotiator,
    ConstraintDomain,
)
from aurix.consensus.arena_orchestrator import (
    ArenaTournamentOrchestrator,
    TournamentFormat,
)


class MultiAgentConsensusTool(BaseTool):
    """Tool adapter for Byzantine consensus voting, conflict negotiation, and tournament evaluation."""

    name = "agent_consensus"
    description = (
        "Orchestrates multi-agent Byzantine consensus voting, automated AI constraint negotiation, "
        "and parallel tournament competitions with cryptographically ratified consensus certificates."
    )
    risk_tier = RiskTier.LOW
    supports_dry_run = True

    def __init__(
        self,
        consensus_protocol: Optional[ByzantineConsensusProtocol] = None,
        negotiator: Optional[MultiAgentNegotiator] = None,
        tournament_orchestrator: Optional[ArenaTournamentOrchestrator] = None,
    ) -> None:
        self.consensus = consensus_protocol or ByzantineConsensusProtocol()
        self.negotiator = negotiator or MultiAgentNegotiator()
        self.arena = tournament_orchestrator or ArenaTournamentOrchestrator(
            consensus_engine=self.consensus,
            negotiator=self.negotiator,
        )

    def execute(
        self,
        action: str,
        # Proposal & Voting parameters
        title: Optional[str] = None,
        proposed_action: Optional[str] = None,
        arguments: Optional[Dict[str, Any]] = None,
        required_strategy: str = "SUPERMAJORITY",
        proposer_id: str = "lead_agent",
        proposal_id: Optional[str] = None,
        voter_id: Optional[str] = None,
        agent_role: str = "ReviewerAgent",
        decision: str = "APPROVE",
        confidence: float = 1.0,
        evidence_hash: str = "",
        critique: str = "",
        # Negotiation parameters
        session_id: Optional[str] = None,
        participating_agents: Optional[List[str]] = None,
        max_rounds: int = 5,
        agent_id: Optional[str] = None,
        domain: str = "SECURITY",
        target_metric: Optional[str] = None,
        required_value: float = 0.0,
        operator: str = "LESS_THAN_OR_EQUAL",
        strictness: float = 0.8,
        description: str = "",
        proposing_agent_id: Optional[str] = None,
        parameters: Optional[Dict[str, float]] = None,
        concessions: Optional[List[str]] = None,
        # Tournament parameters
        task_prompt: Optional[str] = None,
        tournament_format: str = "SWARM_SHOWDOWN",
        rubric_weights: Optional[Dict[str, float]] = None,
        tournament_id: Optional[str] = None,
        solution_code: Optional[str] = None,
        rationale: str = "",
        rubric_scores: Optional[Dict[str, float]] = None,
        auto_propose_consensus: bool = True,
        dry_run: bool = False,
        **kwargs: Any,
    ) -> ToolResult:
        act = action.upper().strip()

        if dry_run:
            return ToolResult(
                success=True,
                output={
                    "dry_run": True,
                    "action": act,
                    "simulated_outcome": f"Dry-run simulation for agent consensus action '{act}' passed.",
                    "params": {
                        "proposal_id": proposal_id,
                        "session_id": session_id,
                        "tournament_id": tournament_id,
                    },
                },
                dry_run=True,
            )

        try:
            if act == "SUBMIT_PROPOSAL":
                if not title or not proposed_action:
                    return ToolResult(success=False, output=None, error="title and proposed_action are required")
                try:
                    strat = ConsensusStrategy(required_strategy.upper())
                except ValueError:
                    strat = ConsensusStrategy.SUPERMAJORITY
                prop = self.consensus.submit_proposal(
                    title=title,
                    proposed_action=proposed_action,
                    arguments=arguments or {},
                    risk_tier=RiskTier.LOW,
                    required_strategy=strat,
                    proposer_id=proposer_id,
                    proposal_id=proposal_id,
                )
                return ToolResult(success=True, output=prop.to_dict())

            elif act == "CAST_VOTE":
                if not proposal_id or not voter_id:
                    return ToolResult(success=False, output=None, error="proposal_id and voter_id are required")
                try:
                    vote_dec = VoteDecision(decision.upper())
                except ValueError:
                    vote_dec = VoteDecision.APPROVE
                prop = self.consensus.cast_vote(
                    proposal_id=proposal_id,
                    voter_id=voter_id,
                    agent_role=agent_role,
                    decision=vote_dec,
                    confidence=confidence,
                    evidence_hash=evidence_hash,
                    critique=critique,
                )
                return ToolResult(success=True, output=prop.to_dict())

            elif act == "EVALUATE_CONSENSUS":
                if not proposal_id:
                    return ToolResult(success=False, output=None, error="proposal_id is required")
                res = self.consensus.evaluate_consensus(proposal_id=proposal_id)
                return ToolResult(success=True, output=res)

            elif act == "GET_PROPOSAL":
                if not proposal_id:
                    return ToolResult(success=False, output=None, error="proposal_id is required")
                p = self.consensus.get_proposal(proposal_id=proposal_id)
                if not p:
                    return ToolResult(success=False, output=None, error=f"Proposal not found: {proposal_id}")
                return ToolResult(success=True, output=p.to_dict())

            elif act == "START_NEGOTIATION":
                if not title or not participating_agents:
                    return ToolResult(success=False, output=None, error="title and participating_agents are required")
                sess = self.negotiator.start_session(
                    title=title,
                    participating_agents=participating_agents,
                    max_rounds=max_rounds,
                    session_id=session_id,
                )
                return ToolResult(success=True, output=sess.to_dict())

            elif act == "ADD_CONSTRAINT":
                if not session_id or not agent_id or not target_metric:
                    return ToolResult(success=False, output=None, error="session_id, agent_id, and target_metric are required")
                try:
                    c_domain = ConstraintDomain(domain.upper())
                except ValueError:
                    c_domain = ConstraintDomain.SECURITY
                cst = self.negotiator.add_constraint(
                    session_id=session_id,
                    agent_id=agent_id,
                    domain=c_domain,
                    target_metric=target_metric,
                    required_value=required_value,
                    operator=operator,
                    strictness=strictness,
                    description=description,
                )
                return ToolResult(success=True, output=cst.to_dict())

            elif act == "SUBMIT_OFFER":
                if not session_id or not proposing_agent_id or not parameters:
                    return ToolResult(success=False, output=None, error="session_id, proposing_agent_id, and parameters are required")
                offer = self.negotiator.submit_offer(
                    session_id=session_id,
                    proposing_agent_id=proposing_agent_id,
                    parameters=parameters,
                    concessions=concessions,
                )
                return ToolResult(success=True, output=offer.to_dict())

            elif act == "CREATE_TOURNAMENT":
                if not title or not task_prompt:
                    return ToolResult(success=False, output=None, error="title and task_prompt are required")
                try:
                    fmt = TournamentFormat(tournament_format.upper())
                except ValueError:
                    fmt = TournamentFormat.SWARM_SHOWDOWN
                tourn = self.arena.create_tournament(
                    title=title,
                    task_prompt=task_prompt,
                    format=fmt,
                    rubric_weights=rubric_weights,
                    tournament_id=tournament_id,
                )
                return ToolResult(success=True, output=tourn.to_dict())

            elif act == "SUBMIT_CANDIDATE":
                if not tournament_id or not agent_id or not solution_code:
                    return ToolResult(success=False, output=None, error="tournament_id, agent_id, and solution_code are required")
                cand = self.arena.submit_candidate(
                    tournament_id=tournament_id,
                    agent_id=agent_id,
                    solution_code=solution_code,
                    rationale=rationale,
                    rubric_scores=rubric_scores,
                )
                return ToolResult(success=True, output=cand.to_dict())

            elif act == "EVALUATE_TOURNAMENT":
                if not tournament_id:
                    return ToolResult(success=False, output=None, error="tournament_id is required")
                t_res = self.arena.evaluate_tournament(
                    tournament_id=tournament_id,
                    auto_propose_consensus=auto_propose_consensus,
                )
                return ToolResult(success=True, output=t_res)

            else:
                return ToolResult(
                    success=False,
                    output=None,
                    error=f"Unsupported action: '{action}'. Available actions: SUBMIT_PROPOSAL, CAST_VOTE, "
                          f"EVALUATE_CONSENSUS, GET_PROPOSAL, START_NEGOTIATION, ADD_CONSTRAINT, SUBMIT_OFFER, "
                          f"CREATE_TOURNAMENT, SUBMIT_CANDIDATE, EVALUATE_TOURNAMENT.",
                )

        except Exception as e:
            return ToolResult(success=False, output=None, error=str(e))
