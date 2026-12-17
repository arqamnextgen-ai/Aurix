"""Specialized Research Agent for Aurix."""

from typing import Dict, Any, Optional, Set
from aurix.agent_runtime.base_agent import BaseAgent
from aurix.agent_runtime.state import AgentStatus, AgentStepRecord
from aurix.models.base import ModelCapability


class ResearchAgent(BaseAgent):
    """Specialized in analyzing documentation, specifications, and architecture dependencies."""

    def __init__(
        self,
        agent_id: str,
        model_router,
        tool_registry,
        policy_engine,
        sandbox=None,
        allowed_tools: Optional[Set[str]] = None,
        max_iterations: int = 10,
    ) -> None:
        tools = allowed_tools or {"read_file", "list_directory"}
        super().__init__(
            agent_id=agent_id,
            role_name="ResearchAgent",
            system_prompt=(
                "You are the Aurix Research Agent. You read specifications, documentation, and dependencies "
                "to provide factual, synthesized technical summaries."
            ),
            allowed_tools=tools,
            model_router=model_router,
            tool_registry=tool_registry,
            policy_engine=policy_engine,
            sandbox=sandbox,
            max_iterations=max_iterations,
        )

    def run_goal(self, goal: str) -> Dict[str, Any]:
        """Executes a research goal."""
        self.current_step += 1
        resp = self.think(f"Research Query: {goal}", capability=ModelCapability.REASONING)

        tool_outputs = []
        for call in resp.tool_calls:
            res = self.execute_tool_intent(call.tool_name, call.parameters)
            tool_outputs.append({
                "tool": call.tool_name,
                "success": res.success,
                "output": str(res.output)[:300],
            })

        self.step_history.append(
            AgentStepRecord(
                step_number=self.current_step,
                status=AgentStatus.COMPLETED,
                thought=resp.content,
                tool_result=tool_outputs,
            )
        )

        return {
            "synthesis": resp.content,
            "sources_consulted": tool_outputs,
        }
