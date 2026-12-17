"""Multi-Agent Consensus and Voting Engine for Aurix.

Enforces structured agreement and multi-perspective verification from independent
agents before sensitive decisions, patches, or deployments can proceed.
"""

from enum import Enum
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field


class VoteDecision(str, Enum):
    APPROVE = "APPROVE"
    REJECT = "REJECT"
    ABSTAIN = "ABSTAIN"


class ConsensusStrategy(str, Enum):
    UNANIMOUS = "UNANIMOUS"            # 100% of non-abstaining votes must approve
    SUPERMAJORITY = "SUPERMAJORITY"    # >= 66.7% approvals required
    MAJORITY = "MAJORITY"              # > 50% approvals required


class ConsensusVote(BaseModel):
    """Vote cast by an participating agent."""
    agent_id: str
    decision: VoteDecision
    confidence: float = 1.0  # 0.0 to 1.0
    rationale: str = ""


class ConsensusResult(BaseModel):
    """Outcome of a consensus evaluation."""
    proposal_id: str
    passed: bool
    strategy: ConsensusStrategy
    total_votes: int
    approvals: int
    rejections: int
    abstentions: int
    votes: List[ConsensusVote]
    summary: str


class MultiAgentConsensusEngine:
    """Collects and deterministically evaluates votes across an agent swarm."""

    def evaluate(
        self,
        proposal_id: str,
        votes: List[ConsensusVote],
        strategy: ConsensusStrategy = ConsensusStrategy.SUPERMAJORITY,
    ) -> ConsensusResult:
        """Evaluates whether cast votes meet the threshold for the given strategy."""
        total = len(votes)
        if total == 0:
            return ConsensusResult(
                proposal_id=proposal_id,
                passed=False,
                strategy=strategy,
                total_votes=0,
                approvals=0,
                rejections=0,
                abstentions=0,
                votes=[],
                summary="No votes submitted. Consensus failed.",
            )

        approvals = sum(1 for v in votes if v.decision == VoteDecision.APPROVE)
        rejections = sum(1 for v in votes if v.decision == VoteDecision.REJECT)
        abstentions = sum(1 for v in votes if v.decision == VoteDecision.ABSTAIN)

        active_voters = total - abstentions
        if active_voters == 0:
            return ConsensusResult(
                proposal_id=proposal_id,
                passed=False,
                strategy=strategy,
                total_votes=total,
                approvals=0,
                rejections=0,
                abstentions=abstentions,
                votes=votes,
                summary="All agents abstained. Consensus not reached.",
            )

        approval_ratio = approvals / active_voters
        passed = False

        if strategy == ConsensusStrategy.UNANIMOUS:
            passed = (approvals == active_voters) and (rejections == 0)
        elif strategy == ConsensusStrategy.SUPERMAJORITY:
            passed = approval_ratio >= 0.666
        elif strategy == ConsensusStrategy.MAJORITY:
            passed = approval_ratio > 0.50

        status_str = "ACCEPTED" if passed else "REJECTED"
        summary = (
            f"Consensus {status_str} under {strategy.value} strategy: "
            f"{approvals}/{active_voters} approvals ({approval_ratio:.1%}), "
            f"{rejections} rejections, {abstentions} abstentions."
        )

        return ConsensusResult(
            proposal_id=proposal_id,
            passed=passed,
            strategy=strategy,
            total_votes=total,
            approvals=approvals,
            rejections=rejections,
            abstentions=abstentions,
            votes=votes,
            summary=summary,
        )
