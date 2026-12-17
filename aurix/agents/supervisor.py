"""Supervisor Agent - Master Coordinator of Specialized Agent Swarms for Aurix.

Decomposes complex multi-agent goals, delegates subtasks to specialist agents
via structured AgentMessageBus RPC, supervises progress, and aggregates results.
"""

import time
import logging
from typing import Dict, Any, List, Optional, Set
from pydantic import BaseModel, Field

from aurix.agent_runtime.base_agent import BaseAgent
from aurix.agent_runtime.state import AgentStatus
from aurix.models.router import ModelRouter
from aurix.tools.registry import ToolRegistry
from aurix.security.policy_engine import PolicyEngine
from aurix.sandbox.base import BaseSandbox
from aurix.memory.base import BaseMemory
from aurix.agents.communication import AgentMessageBus, AgentMessage, MessageType

logger = logging.getLogger("aurix.agents.supervisor")


class SubtaskDelegation(BaseModel):
    """Subtask delegated by the supervisor to a worker agent."""
    subtask_id: str
    target_agent_id: str
    role_description: str
    payload: Dict[str, Any]
    status: str = "PENDING"
    result: Optional[Any] = None


class MissionReport(BaseModel):
    """Consolidated outcome of a multi-agent swarm mission."""
    mission_id: str
    supervisor_id: str
    goal: str
    success: bool
    delegations: List[SubtaskDelegation]
    summary: str
    execution_time_ms: float = 0.0


class SupervisorAgent(BaseAgent):
    """Coordinates and supervises multi-agent teams."""

    def __init__(
        self,
        agent_id: str = "supervisor-agent-01",
        message_bus: Optional[AgentMessageBus] = None,
        model_router: Optional[ModelRouter] = None,
        tool_registry: Optional[ToolRegistry] = None,
        policy_engine: Optional[PolicyEngine] = None,
        sandbox: Optional[BaseSandbox] = None,
        memory: Optional[BaseMemory] = None,
    ) -> None:
        super().__init__(
            agent_id=agent_id,
            role_name="Swarm Supervisor",
            system_prompt=(
                "You are Aurix's Swarm Supervisor. You coordinate teams of specialized agents, "
                "delegate work according to agent strengths, and aggregate verified results."
            ),
            allowed_tools={"read_file", "list_directory"},
            model_router=model_router or ModelRouter(),
            tool_registry=tool_registry or ToolRegistry(),
            policy_engine=policy_engine or PolicyEngine(),
            sandbox=sandbox,
            memory=memory,
        )
        self.message_bus = message_bus or AgentMessageBus()
        self.message_bus.register_agent(self.agent_id)
        self.delegations: Dict[str, SubtaskDelegation] = {}

    def delegate_task(
        self,
        subtask_id: str,
        target_agent_id: str,
        role_description: str,
        payload: Dict[str, Any],
        conversation_id: str = "conv-mission",
    ) -> SubtaskDelegation:
        """Dispatches a delegation message to a worker agent."""
        delegation = SubtaskDelegation(
            subtask_id=subtask_id,
            target_agent_id=target_agent_id,
            role_description=role_description,
            payload=payload,
            status="DELEGATED",
        )
        self.delegations[subtask_id] = delegation

        # Dispatch through message bus
        msg = AgentMessage(
            sender_id=self.agent_id,
            recipient_id=target_agent_id,
            message_type=MessageType.DELEGATION,
            conversation_id=conversation_id,
            payload={"subtask_id": subtask_id, **payload},
        )
        self.message_bus.send_message(msg)
        return delegation

    def record_worker_result(self, subtask_id: str, result: Any, success: bool = True) -> None:
        """Records the completion of a delegated subtask."""
        if subtask_id in self.delegations:
            d = self.delegations[subtask_id]
            d.status = "COMPLETED" if success else "FAILED"
            d.result = result

    def finalize_mission(self, mission_id: str, goal: str) -> MissionReport:
        """Aggregates all delegations into a comprehensive mission report."""
        delegations_list = list(self.delegations.values())
        all_success = all(d.status == "COMPLETED" for d in delegations_list) if delegations_list else False

        summary = (
            f"Mission '{mission_id}' completed with {len(delegations_list)} subtasks. "
            f"Overall Status: {'SUCCESS' if all_success else 'PARTIAL_OR_FAILED'}."
        )

        return MissionReport(
            mission_id=mission_id,
            supervisor_id=self.agent_id,
            goal=goal,
            success=all_success,
            delegations=delegations_list,
            summary=summary,
        )

    def run_goal(self, goal: str) -> Dict[str, Any]:
        """Runs supervisor goal."""
        report = self.finalize_mission("goal-direct", goal)
        return report.model_dump()
