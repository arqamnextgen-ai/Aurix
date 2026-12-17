"""Dynamic Agent Generator - Synthesizes, Evaluates, and Registers Specialized Agents for Aurix.

Provides end-to-end runtime creation of tailored agents from requirement specifications,
binding skills, benchmarking safety in a sandbox, and registering them in the versioned catalog.
"""

import logging
from typing import Dict, Any, List, Optional, Set

from aurix.agent_factory.spec import AgentSpec
from aurix.agent_factory.factory import AgentFactory
from aurix.agent_factory.skill_factory import SkillFactory, ExecutableSkill
from aurix.agent_factory.registry import DynamicAgentRegistry, AgentLifecycleStatus
from aurix.agent_factory.evaluator import AgentEvaluator, BenchmarkTestCase, EvaluationReport
from aurix.agent_runtime.base_agent import BaseAgent
from aurix.models.router import ModelRouter
from aurix.models.providers.mock import MockModelProvider
from aurix.tools.registry import ToolRegistry
from aurix.security.policy_engine import PolicyEngine

logger = logging.getLogger("aurix.agent_factory.generator")


class DynamicAgentGenerator:
    """End-to-end synthesizer for creating, evaluating, and deploying specialized agents."""

    def __init__(
        self,
        factory: Optional[AgentFactory] = None,
        skill_factory: Optional[SkillFactory] = None,
        registry: Optional[DynamicAgentRegistry] = None,
        evaluator: Optional[AgentEvaluator] = None,
        model_router: Optional[ModelRouter] = None,
    ) -> None:
        if model_router is None:
            self.model_router = ModelRouter()
            self.model_router.register_provider("mock", MockModelProvider())
        else:
            self.model_router = model_router

        self.tool_registry = ToolRegistry()
        self.policy_engine = PolicyEngine()
        
        self.factory = factory or AgentFactory(
            model_router=self.model_router,
            tool_registry=self.tool_registry,
            policy_engine=self.policy_engine,
        )
        self.skill_factory = skill_factory or SkillFactory()
        self.registry = registry or DynamicAgentRegistry()
        self.evaluator = evaluator or AgentEvaluator()


    def generate_and_deploy_agent(
        self,
        role_name: str,
        purpose: str,
        allowed_tools: Set[str],
        skills: Optional[List[str]] = None,
        version: str = "1.0.0",
        custom_system_prompt: Optional[str] = None,
        test_cases: Optional[List[BenchmarkTestCase]] = None,
    ) -> Dict[str, Any]:
        """Synthesizes, tests, registers, and returns an evaluated specialized agent."""
        # 1. Compose System Prompt & Spec
        skill_names = skills or []
        skill_prompts = []
        for sname in skill_names:
            skill = self.skill_factory.get_skill(sname)
            if skill:
                skill_prompts.append(f"Skill Attached: {skill.definition.name} - {skill.definition.instructions}")

        skills_text = "\n".join(skill_prompts)
        system_prompt = (
            custom_system_prompt
            or f"You are a specialized Aurix agent with the role '{role_name}'.\n"
               f"Purpose: {purpose}\n\n{skills_text}"
        )

        spec = AgentSpec(
            role_name=role_name,
            purpose=purpose,
            system_prompt=system_prompt,
            allowed_tools=allowed_tools,
        )

        # 2. Instantiate Agent Instance
        agent = self.factory.create_agent(spec)

        # 3. Evaluate Agent in Isolated Sandbox
        eval_report = self.evaluator.evaluate_agent(agent, test_cases=test_cases)

        # 4. Determine Lifecycle Status & Register
        status = AgentLifecycleStatus.PROMOTED if eval_report.promotable else AgentLifecycleStatus.EXPERIMENTAL
        record = self.registry.register(
            spec=spec,
            version=version,
            skills=skill_names,
            status=status,
        )
        record.evaluation_score = eval_report.pass_rate

        return {
            "agent": agent,
            "record": record,
            "evaluation": eval_report,
            "status": status.value,
            "deployed": eval_report.promotable,
        }
