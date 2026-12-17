"""Specialized Code Agent for Aurix."""

from typing import Dict, Any, Optional, Set
from aurix.agent_runtime.base_agent import BaseAgent
from aurix.agent_runtime.state import AgentStatus, AgentStepRecord
from aurix.models.base import ModelCapability


class CodeAgent(BaseAgent):
    """Specialized in reading, synthesizing, refactoring, and writing code."""

    def __init__(
        self,
        agent_id: str,
        model_router,
        tool_registry,
        policy_engine,
        sandbox=None,
        allowed_tools: Optional[Set[str]] = None,
        max_iterations: int = 15,
    ) -> None:
        tools = allowed_tools or {"read_file", "write_file", "list_directory", "run_terminal_command"}
        super().__init__(
            agent_id=agent_id,
            role_name="CodeAgent",
            system_prompt=(
                "You are the Aurix Code Agent. You write robust, maintainable, verified code. "
                "Always adhere to project style and conventions."
            ),
            allowed_tools=tools,
            model_router=model_router,
            tool_registry=tool_registry,
            policy_engine=policy_engine,
            sandbox=sandbox,
            max_iterations=max_iterations,
        )

    def run_goal(self, goal: str) -> Dict[str, Any]:
        """Executes a coding goal."""
        self.current_step += 1
        resp = self.think(f"Goal: {goal}", capability=ModelCapability.CODE_GENERATION)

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
            "summary": resp.content,
            "actions_performed": tool_outputs,
        }
