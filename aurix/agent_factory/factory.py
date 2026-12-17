"""Agent Factory - Dynamic Agent Synthesizer for Aurix."""

import logging
from typing import Optional, Dict, Any, Type
from aurix.agent_factory.spec import AgentSpec
from aurix.agent_runtime.base_agent import BaseAgent
from aurix.agents.code_agent import CodeAgent
from aurix.agents.bug_hunter import BugHunterAgent
from aurix.agents.research_agent import ResearchAgent
from aurix.models.router import ModelRouter
from aurix.tools.registry import ToolRegistry
from aurix.security.policy_engine import PolicyEngine
from aurix.sandbox.base import BaseSandbox

logger = logging.getLogger("aurix.agent_factory.factory")


class AgentFactory:
    """Instantiates configured, least-privilege specialized agents."""

    ROLE_MAP: Dict[str, Type[BaseAgent]] = {
        "CodeAgent": CodeAgent,
        "BugHunterAgent": BugHunterAgent,
        "ResearchAgent": ResearchAgent,
    }

    def __init__(
        self,
        model_router: ModelRouter,
        tool_registry: ToolRegistry,
        policy_engine: PolicyEngine,
        sandbox: Optional[BaseSandbox] = None,
    ) -> None:
        self.model_router = model_router
        self.tool_registry = tool_registry
        self.policy_engine = policy_engine
        self.sandbox = sandbox

    def create_agent(self, spec: AgentSpec) -> BaseAgent:
        """Instantiates an agent strictly adhering to the provided AgentSpec."""
        logger.info("AgentFactory creating agent: %s (%s)", spec.agent_id, spec.role_name)

        agent_cls = self.ROLE_MAP.get(spec.role_name)
        if agent_cls:
            return agent_cls(
                agent_id=spec.agent_id,
                model_router=self.model_router,
                tool_registry=self.tool_registry,
                policy_engine=self.policy_engine,
                sandbox=self.sandbox,
                allowed_tools=spec.allowed_tools,
                max_iterations=spec.max_iterations,
            )

        # Fallback to dynamic generic agent if role is custom
        class GenericSpecializedAgent(BaseAgent):
            def run_goal(self, goal: str) -> Dict[str, Any]:
                resp = self.think(f"Execute task: {goal}")
                return {"output": resp.content}

        return GenericSpecializedAgent(
            agent_id=spec.agent_id,
            role_name=spec.role_name,
            system_prompt=spec.system_prompt,
            allowed_tools=spec.allowed_tools,
            model_router=self.model_router,
            tool_registry=self.tool_registry,
            policy_engine=self.policy_engine,
            sandbox=self.sandbox,
            max_iterations=spec.max_iterations,
        )
