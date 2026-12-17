"""Unit tests for aurix.agents.swarm."""

from aurix.agents.swarm import AgentSwarm
from aurix.agents.supervisor import SupervisorAgent
from aurix.agents.critic_agent import CriticAgent
from aurix.agents.consensus import ConsensusStrategy, ConsensusVote, VoteDecision


def test_swarm_enrollment_and_members():
    swarm = AgentSwarm(name="engineering-swarm")
    supervisor = SupervisorAgent(agent_id="sup-1")
    critic = CriticAgent(agent_id="critic-1")

    swarm.add_agent(supervisor)
    swarm.add_agent(critic)

    assert len(swarm.list_members()) == 2
    assert "sup-1" in swarm.list_members()
    assert "critic-1" in swarm.list_members()


def test_swarm_consensus_voting_flow():
    swarm = AgentSwarm()
    critic = CriticAgent(agent_id="critic-1")
    supervisor = SupervisorAgent(agent_id="sup-1")

    swarm.add_agent(supervisor)
    swarm.add_agent(critic)

    clean_patch = """
    - if count > max_limit:
    + if count >= max_limit:
          return False
    """

    # Automated consensus vote on clean patch
    result = swarm.conduct_consensus_vote(
        proposal_id="patch-001",
        proposal_description=clean_patch,
        strategy=ConsensusStrategy.SUPERMAJORITY,
    )

    assert result.passed is True
    assert result.approvals == 2
    assert result.rejections == 0
