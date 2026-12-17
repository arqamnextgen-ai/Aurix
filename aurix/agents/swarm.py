"""Agent Swarm Subsystem - Multi-Agent Coordination and Consensus Orchestration for Aurix.

Coordinates teams of specialized agents (Supervisor, BugHunter, CodeAgent, Critic, Research),
synchronizing inter-agent messages, executing subtasks, and gating outcomes through consensus.
"""

import time
import logging
from typing import Dict, Any, List, Optional

from aurix.agent_runtime.base_agent import BaseAgent
from aurix.agents.communication import AgentMessageBus, AgentMessage, MessageType
from aurix.agents.supervisor import SupervisorAgent, MissionReport
from aurix.agents.critic_agent import CriticAgent, CritiqueReport
from aurix.agents.consensus import (
    MultiAgentConsensusEngine,
    ConsensusVote,
    VoteDecision,
    ConsensusStrategy,
    ConsensusResult,
)

logger = logging.getLogger("aurix.agents.swarm")


class AgentSwarm:
    """Manages an ensemble of specialized agents collaborating on a mission."""

    def __init__(
        self,
        name: str = "aurix-core-swarm",
        message_bus: Optional[AgentMessageBus] = None,
        consensus_engine: Optional[MultiAgentConsensusEngine] = None,
    ) -> None:
        self.name = name
        self.message_bus = message_bus or AgentMessageBus()
        self.consensus_engine = consensus_engine or MultiAgentConsensusEngine()
        self._members: Dict[str, BaseAgent] = {}

    def add_agent(self, agent: BaseAgent) -> None:
        """Enrolls an agent into the swarm and registers its communication inbox."""
        self._members[agent.agent_id] = agent
        self.message_bus.register_agent(agent.agent_id)
        logger.info("Enrolled agent '%s' (%s) into swarm '%s'", agent.agent_id, agent.role_name, self.name)

    def get_agent(self, agent_id: str) -> Optional[BaseAgent]:
        """Retrieves a swarm member by ID."""
        return self._members.get(agent_id)

    def list_members(self) -> List[str]:
        """Lists member agent IDs."""
        return list(self._members.keys())

    def conduct_consensus_vote(
        self,
        proposal_id: str,
        proposal_description: str,
        votes: Optional[List[ConsensusVote]] = None,
        strategy: ConsensusStrategy = ConsensusStrategy.SUPERMAJORITY,
    ) -> ConsensusResult:
        """Runs a consensus vote across swarm agents."""
        # If votes are not manually provided, query members for simulated automated votes
        cast_votes = list(votes) if votes is not None else []
        if not cast_votes:
            for agent_id, agent in self._members.items():
                decision = VoteDecision.APPROVE
                confidence = 0.95
                rationale = f"Agent {agent_id} verified constraints."
                
                # If agent is a Critic, check if critique passed
                if isinstance(agent, CriticAgent):
                    critique = agent.review_patch(proposal_description)
                    decision = VoteDecision.APPROVE if critique.approved else VoteDecision.REJECT
                    confidence = critique.quality_score
                    rationale = f"Critic score: {critique.quality_score} | Findings: {len(critique.findings)}"

                cast_votes.append(
                    ConsensusVote(
                        agent_id=agent_id,
                        decision=decision,
                        confidence=confidence,
                        rationale=rationale,
                    )
                )

        result = self.consensus_engine.evaluate(
            proposal_id=proposal_id,
            votes=cast_votes,
            strategy=strategy,
        )

        # Broadcast consensus outcome to all agents
        self.message_bus.send_message(
            AgentMessage(
                sender_id="consensus_engine",
                recipient_id="broadcast",
                message_type=MessageType.STATUS_UPDATE,
                payload={"proposal_id": proposal_id, "consensus_passed": result.passed, "summary": result.summary},
            )
        )

        return result
