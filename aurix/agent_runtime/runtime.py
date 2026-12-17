"""Agent Runtime - Coordinates execution cycles, timeouts, and state transitions."""

import logging
import time
from typing import Dict, Any, Optional
from aurix.agent_runtime.base_agent import BaseAgent
from aurix.agent_runtime.state import AgentStatus, AgentStepRecord
from aurix.observability.audit import AuditLogger

logger = logging.getLogger("aurix.agent_runtime.runtime")


class AgentRuntime:
    """Oversees agent execution cycles, imposing safety step-limits and error boundaries."""

    def __init__(self, audit_logger: Optional[AuditLogger] = None) -> None:
        self.audit_logger = audit_logger

    def execute_agent(self, agent: BaseAgent, goal: str) -> Dict[str, Any]:
        """Runs the agent on the given goal within monitored safety bounds."""
        agent.status = AgentStatus.INITIALIZING
        start_time = time.perf_counter()

        if self.audit_logger:
            self.audit_logger.log_action(
                actor_id=agent.agent_id,
                action_type="AGENT_START",
                target=agent.role_name,
                details={"goal": goal, "max_iterations": agent.max_iterations},
            )

        try:
            result = agent.run_goal(goal)
            agent.status = AgentStatus.COMPLETED
            
            if self.audit_logger:
                self.audit_logger.log_action(
                    actor_id=agent.agent_id,
                    action_type="AGENT_COMPLETE",
                    target=agent.role_name,
                    details={"result_summary": str(result)[:500], "duration_sec": time.perf_counter() - start_time},
                )
            return {
                "agent_id": agent.agent_id,
                "status": agent.status.value,
                "result": result,
                "duration_sec": time.perf_counter() - start_time,
                "steps_taken": len(agent.step_history),
            }
        except Exception as e:
            agent.status = AgentStatus.FAILED
            logger.error("Agent %s failed: %s", agent.agent_id, str(e), exc_info=True)
            
            if self.audit_logger:
                self.audit_logger.log_action(
                    actor_id=agent.agent_id,
                    action_type="AGENT_FAIL",
                    target=agent.role_name,
                    details={"error": str(e), "duration_sec": time.perf_counter() - start_time},
                )
            return {
                "agent_id": agent.agent_id,
                "status": agent.status.value,
                "error": str(e),
                "duration_sec": time.perf_counter() - start_time,
                "steps_taken": len(agent.step_history),
            }
