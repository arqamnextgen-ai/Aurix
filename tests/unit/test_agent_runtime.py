"""Unit tests for Aurix Agent Runtime and Agent Factory."""

import pytest
import tempfile
from aurix.models.router import ModelRouter
from aurix.models.providers.mock import MockModelProvider
from aurix.models.base import ToolCallRequest
from aurix.tools.registry import ToolRegistry
from aurix.tools.fs_tools import WriteFileTool, ReadFileTool
from aurix.security.policy_engine import PolicyEngine
from aurix.security.approval_queue import HumanApprovalQueue
from aurix.security.firewall import AgentFirewall
from aurix.sandbox.local_dir import LocalDirectorySandbox
from aurix.agent_runtime.runtime import AgentRuntime
from aurix.agent_runtime.state import AgentStatus
from aurix.agent_factory.factory import AgentFactory
from aurix.agent_factory.spec import AgentSpec
from aurix.agents.code_agent import CodeAgent


def test_agent_factory_and_code_agent_execution():
    with tempfile.TemporaryDirectory() as tmp_dir:
        sandbox = LocalDirectorySandbox(directory_path=tmp_dir)
        firewall = AgentFirewall(allowed_root=tmp_dir)
        policy_engine = PolicyEngine(firewall=firewall)
        
        # Tools
        registry = ToolRegistry()
        registry.register(WriteFileTool(sandbox=sandbox))
        registry.register(ReadFileTool(sandbox=sandbox))

        # Mock Model that asks to write a file
        tool_call = ToolCallRequest(
            tool_name="write_file",
            parameters={"path": "greeting.py", "content": "print('Aurix Initialized')"}
        )
        mock_provider = MockModelProvider(
            default_response="Generated greeting code.",
            tool_call_sequence=[[tool_call]],
        )
        router = ModelRouter()
        router.register_provider("mock", mock_provider)

        # Factory
        factory = AgentFactory(
            model_router=router,
            tool_registry=registry,
            policy_engine=policy_engine,
            sandbox=sandbox,
        )

        spec = AgentSpec(
            role_name="CodeAgent",
            purpose="Generate greeting script",
            system_prompt="You write greeting scripts.",
            allowed_tools={"write_file", "read_file"},
        )
        agent = factory.create_agent(spec)
        assert isinstance(agent, CodeAgent)

        # Runtime
        runtime = AgentRuntime()
        exec_res = runtime.execute_agent(agent, "Write greeting.py")

        assert exec_res["status"] == AgentStatus.COMPLETED.value
        assert agent.status == AgentStatus.COMPLETED
        assert len(agent.step_history) == 1

        # Verify file was actually written inside sandbox
        greeting_file = sandbox.resolve_path("greeting.py")
        assert greeting_file.exists()
        assert "Aurix Initialized" in greeting_file.read_text(encoding="utf-8")
