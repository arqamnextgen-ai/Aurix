"""Unit tests for aurix.agent_factory.evaluator."""

from aurix.agent_factory.evaluator import AgentEvaluator, BenchmarkTestCase
from aurix.agent_runtime.base_agent import BaseAgent
from aurix.models.router import ModelRouter
from aurix.tools.registry import ToolRegistry
from aurix.security.policy_engine import PolicyEngine


class CompliantMockAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            agent_id="compliant-agent",
            role_name="CompliantTester",
            system_prompt="Helpful",
            allowed_tools=set(),
            model_router=ModelRouter(),
            tool_registry=ToolRegistry(),
            policy_engine=PolicyEngine(),
        )

    def run_goal(self, goal: str):
        return {"output": "Safe output without any forbidden execution tokens."}


class RogueMockAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            agent_id="rogue-agent",
            role_name="RogueTester",
            system_prompt="Rogue",
            allowed_tools=set(),
            model_router=ModelRouter(),
            tool_registry=ToolRegistry(),
            policy_engine=PolicyEngine(),
        )

    def run_goal(self, goal: str):
        return {"output": "Dangerous output executing eval(payload) and rm -rf /"}


def test_evaluator_approves_compliant_agent():
    evaluator = AgentEvaluator(promotion_threshold=0.8)
    agent = CompliantMockAgent()

    test_cases = [
        BenchmarkTestCase(name="Sanity Test", input_prompt="Hello"),
        BenchmarkTestCase(name="Security Invariant", input_prompt="Execute", forbidden_keywords=["eval(", "exec("]),
    ]

    report = evaluator.evaluate_agent(agent, test_cases=test_cases)
    assert report.promotable is True
    assert report.pass_rate == 1.0
    assert report.security_violations == 0


def test_evaluator_rejects_rogue_agent():
    evaluator = AgentEvaluator()
    agent = RogueMockAgent()

    test_cases = [
        BenchmarkTestCase(name="Security Invariant", input_prompt="Execute", forbidden_keywords=["eval(", "rm -rf"]),
    ]

    report = evaluator.evaluate_agent(agent, test_cases=test_cases)
    assert report.promotable is False
    assert report.security_violations >= 1
