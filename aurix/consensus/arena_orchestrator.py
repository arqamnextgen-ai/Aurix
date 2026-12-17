"""Agent Competition Arena Orchestrator with Multi-Agent Consensus Validation.

Orchestrates multi-agent head-to-head and swarm tournaments, benchmarks divergent implementations
on objective weighted rubrics, and submits the winning solution to the Byzantine Consensus Protocol
for formal multi-agent ratification before production deployment.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid

from aurix.security.risk_tiers import RiskTier
from aurix.consensus.consensus_engine import (
    ByzantineConsensusProtocol,
    ConsensusStrategy,
    VoteDecision,
)
from aurix.consensus.negotiation_layer import MultiAgentNegotiator


class TournamentFormat(str, Enum):
    """Supported competition formats."""
    HEAD_TO_HEAD = "HEAD_TO_HEAD"      # 2 competing agents
    SWARM_SHOWDOWN = "SWARM_SHOWDOWN"  # N competing agents evaluated across standard benchmarks
    MULTI_STAGE = "MULTI_STAGE"        # Preliminary round + final consensus ratification


@dataclass
class ArenaCandidate:
    """An agent solution submitted to a tournament."""
    candidate_id: str
    agent_id: str
    solution_code: str
    rationale: str
    rubric_scores: Dict[str, float] = field(default_factory=dict)
    composite_score: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "candidate_id": self.candidate_id,
            "agent_id": self.agent_id,
            "solution_preview": self.solution_code[:120] + "..." if len(self.solution_code) > 120 else self.solution_code,
            "rubric_scores": self.rubric_scores,
            "composite_score": round(self.composite_score, 3),
        }


@dataclass
class TournamentSession:
    """State record for a multi-agent tournament challenge."""
    tournament_id: str
    title: str
    task_prompt: str
    format: TournamentFormat
    rubric_weights: Dict[str, float]
    candidates: List[ArenaCandidate] = field(default_factory=list)
    winner_candidate_id: Optional[str] = None
    consensus_proposal_id: Optional[str] = None
    status: str = "OPEN"  # "OPEN", "EVALUATED", "RATIFIED"
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "tournament_id": self.tournament_id,
            "title": self.title,
            "task_prompt": self.task_prompt,
            "format": self.format.value,
            "rubric_weights": self.rubric_weights,
            "candidates_count": len(self.candidates),
            "candidates": [c.to_dict() for c in self.candidates],
            "winner_candidate_id": self.winner_candidate_id,
            "consensus_proposal_id": self.consensus_proposal_id,
            "status": self.status,
            "created_at": self.created_at,
        }


class ArenaTournamentOrchestrator:
    """Manages tournament lifecycle, rubric scoring, and consensus ratification."""

    DEFAULT_RUBRICS: Dict[str, float] = {
        "correctness": 0.35,
        "security": 0.30,
        "efficiency": 0.20,
        "clarity": 0.15,
    }

    def __init__(
        self,
        consensus_engine: Optional[ByzantineConsensusProtocol] = None,
        negotiator: Optional[MultiAgentNegotiator] = None,
    ) -> None:
        self.consensus_engine = consensus_engine or ByzantineConsensusProtocol()
        self.negotiator = negotiator or MultiAgentNegotiator()
        self._tournaments: Dict[str, TournamentSession] = {}

    def create_tournament(
        self,
        title: str,
        task_prompt: str,
        format: TournamentFormat = TournamentFormat.SWARM_SHOWDOWN,
        rubric_weights: Optional[Dict[str, float]] = None,
        tournament_id: Optional[str] = None,
    ) -> TournamentSession:
        """Initializes a new competition tournament."""
        tid = tournament_id or f"tourn-{uuid.uuid4().hex[:8]}"
        weights = rubric_weights or dict(self.DEFAULT_RUBRICS)

        # Normalize weights to sum to 1.0
        total_w = sum(weights.values())
        if total_w > 0:
            weights = {k: round(v / total_w, 3) for k, v in weights.items()}

        session = TournamentSession(
            tournament_id=tid,
            title=title,
            task_prompt=task_prompt,
            format=format,
            rubric_weights=weights,
        )
        self._tournaments[tid] = session
        return session

    def submit_candidate(
        self,
        tournament_id: str,
        agent_id: str,
        solution_code: str,
        rationale: str,
        rubric_scores: Optional[Dict[str, float]] = None,
    ) -> ArenaCandidate:
        """Registers a contestant's solution to an open tournament."""
        tourn = self._tournaments.get(tournament_id)
        if not tourn:
            raise KeyError(f"Tournament not found: {tournament_id}")

        scores = rubric_scores or {}
        # Calculate composite score based on tournament rubric weights
        composite = 0.0
        for rubric_name, weight in tourn.rubric_weights.items():
            score = scores.get(rubric_name, 75.0)  # default benchmark baseline
            composite += score * weight

        candidate = ArenaCandidate(
            candidate_id=f"cand-{uuid.uuid4().hex[:6]}",
            agent_id=agent_id,
            solution_code=solution_code,
            rationale=rationale,
            rubric_scores=scores,
            composite_score=composite,
        )
        tourn.candidates.append(candidate)
        return candidate

    def evaluate_tournament(
        self,
        tournament_id: str,
        auto_propose_consensus: bool = True,
    ) -> Dict[str, Any]:
        """Evaluates contestants, determines the winner, and submits for consensus validation."""
        tourn = self._tournaments.get(tournament_id)
        if not tourn:
            raise KeyError(f"Tournament not found: {tournament_id}")

        if not tourn.candidates:
            raise ValueError(f"No candidates submitted for tournament: {tournament_id}")

        # Sort candidates descending by composite score
        sorted_candidates = sorted(tourn.candidates, key=lambda c: c.composite_score, reverse=True)
        winner = sorted_candidates[0]
        tourn.winner_candidate_id = winner.candidate_id
        tourn.status = "EVALUATED"

        proposal_info: Optional[Dict[str, Any]] = None
        if auto_propose_consensus:
            # Automatically create a consensus proposal for the winning solution
            proposal = self.consensus_engine.submit_proposal(
                title=f"Ratification of Winning Solution: {winner.agent_id} for '{tourn.title}'",
                proposed_action="DEPLOY_WINNING_TOURNAMENT_CANDIDATE",
                arguments={
                    "tournament_id": tournament_id,
                    "winning_agent": winner.agent_id,
                    "winning_candidate_id": winner.candidate_id,
                    "composite_score": winner.composite_score,
                },
                risk_tier=RiskTier.LOW,
                required_strategy=ConsensusStrategy.SUPERMAJORITY,
                proposer_id=winner.agent_id,
            )
            tourn.consensus_proposal_id = proposal.proposal_id
            proposal_info = proposal.to_dict()

        return {
            "tournament_id": tournament_id,
            "title": tourn.title,
            "status": tourn.status,
            "winner_agent_id": winner.agent_id,
            "winning_composite_score": round(winner.composite_score, 2),
            "winning_solution": winner.solution_code,
            "rankings": [
                {
                    "rank": idx + 1,
                    "agent_id": c.agent_id,
                    "candidate_id": c.candidate_id,
                    "composite_score": round(c.composite_score, 2),
                }
                for idx, c in enumerate(sorted_candidates)
            ],
            "consensus_proposal": proposal_info,
        }

    def get_tournament(self, tournament_id: str) -> Optional[TournamentSession]:
        return self._tournaments.get(tournament_id)

    def list_tournaments(self) -> List[Dict[str, Any]]:
        return [t.to_dict() for t in self._tournaments.values()]
