"""Base Agent Abstraction for Aurix Operating Intelligence."""

import logging
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Set
from aurix.agent_runtime.state import AgentStatus, AgentStepRecord
from aurix.models.router import ModelRouter
from aurix.models.base import ModelRequest, ModelResponse, ModelCapability, ToolCallRequest
from aurix.tools.registry import ToolRegistry
from aurix.security.policy_engine import PolicyEngine
from aurix.memory.base import BaseMemory
from aurix.memory.ephemeral import EphemeralMemory
from aurix.sandbox.base import BaseSandbox

logger = logging.getLogger("aurix.agent_runtime.base_agent")


class BaseAgent(ABC):
    """Abstract Base Class for autonomous specialized agents in Aurix."""

    def __init__(
        self,
        agent_id: str,
        role_name: str,
        system_prompt: str,
        allowed_tools: Set[str],
        model_router: ModelRouter,
        tool_registry: ToolRegistry,
        policy_engine: PolicyEngine,
        sandbox: Optional[BaseSandbox] = None,
        memory: Optional[BaseMemory] = None,
        max_iterations: int = 15,
    ) -> None:
        self.agent_id = agent_id
        self.role_name = role_name
        self.system_prompt = system_prompt
        self.allowed_tools = allowed_tools
        self.model_router = model_router
        self.tool_registry = tool_registry
        self.policy_engine = policy_engine
        self.sandbox = sandbox
        self.memory = memory or EphemeralMemory(owner_id=agent_id)
        self.max_iterations = max_iterations

        self.status = AgentStatus.CREATED
        self.step_history: List[AgentStepRecord] = []
        self.current_step = 0

    def think(self, context_prompt: str, capability: ModelCapability = ModelCapability.REASONING) -> ModelResponse:
        """Consults the Model Router with available tool schemas."""
        self.status = AgentStatus.THINKING
        tool_schemas = self.tool_registry.get_schemas(list(self.allowed_tools))
        
        req = ModelRequest(
            prompt=context_prompt,
            system_prompt=self.system_prompt,
            capability=capability,
            tools=tool_schemas,
        )
        return self.model_router.route(req)

    def execute_tool_intent(self, tool_name: str, parameters: Dict[str, Any]) -> Any:
        """Authorizes via PolicyEngine/AgentFirewall and executes the tool."""
        self.status = AgentStatus.PROPOSING_ACTION
        
        # Policy Engine authorization & firewall check
        sanitized_params = self.policy_engine.authorize_action(
            agent_id=self.agent_id,
            tool_name=tool_name,
            parameters=parameters,
            allowed_tools=self.allowed_tools,
        )

        self.status = AgentStatus.EXECUTING_TOOL
        tool = self.tool_registry.get(tool_name)
        if not tool:
            raise KeyError(f"Tool '{tool_name}' not found in registry.")

        result = tool.execute(**sanitized_params)
        return result

    @abstractmethod
    def run_goal(self, goal: str) -> Dict[str, Any]:
        """Executes the goal within the agent's specialization."""
        pass
