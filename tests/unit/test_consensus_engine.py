"""Unit tests for aurix.agents.consensus."""

from aurix.agents.consensus import (
    MultiAgentConsensusEngine,
    ConsensusVote,
    VoteDecision,
    ConsensusStrategy,
)


def test_consensus_supermajority_passed():
    engine = MultiAgentConsensusEngine()
    votes = [
        ConsensusVote(agent_id="agent-1", decision=VoteDecision.APPROVE, rationale="Passes tests"),
        ConsensusVote(agent_id="agent-2", decision=VoteDecision.APPROVE, rationale="Clean diff"),
        ConsensusVote(agent_id="agent-3", decision=VoteDecision.REJECT, rationale="Style issue"),
    ]

    # 2 out of 3 = 66.7% -> Passes SUPERMAJORITY
    result = engine.evaluate(proposal_id="prop-01", votes=votes, strategy=ConsensusStrategy.SUPERMAJORITY)
    assert result.passed is True
    assert result.approvals == 2
    assert result.rejections == 1


def test_consensus_unanimous_rejection():
    engine = MultiAgentConsensusEngine()
    votes = [
        ConsensusVote(agent_id="agent-1", decision=VoteDecision.APPROVE),
        ConsensusVote(agent_id="agent-2", decision=VoteDecision.REJECT),
    ]

    result = engine.evaluate(proposal_id="prop-02", votes=votes, strategy=ConsensusStrategy.UNANIMOUS)
    assert result.passed is False


def test_consensus_majority():
    engine = MultiAgentConsensusEngine()
    votes = [
        ConsensusVote(agent_id="agent-1", decision=VoteDecision.APPROVE),
        ConsensusVote(agent_id="agent-2", decision=VoteDecision.APPROVE),
        ConsensusVote(agent_id="agent-3", decision=VoteDecision.REJECT),
    ]

    result = engine.evaluate(proposal_id="prop-03", votes=votes, strategy=ConsensusStrategy.MAJORITY)
    assert result.passed is True
