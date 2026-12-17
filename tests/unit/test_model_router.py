"""Unit tests for Aurix Model Router and Mock Provider."""

import pytest
from aurix.models.base import ModelCapability, ModelRequest, ModelResponse, ToolCallRequest
from aurix.models.router import ModelRouter
from aurix.models.providers.mock import MockModelProvider


def test_mock_model_provider_simple():
    provider = MockModelProvider(default_response="Task completed.")
    req = ModelRequest(prompt="Hello", capability=ModelCapability.REASONING)
    res = provider.generate(req)

    assert res.content == "Task completed."
    assert res.tokens_prompt == 1
    assert len(provider.call_history) == 1


def test_mock_model_provider_tool_sequence():
    tool_sequence = [
        [ToolCallRequest(tool_name="read_file", parameters={"path": "main.py"})],
        [],  # second call emits no tool calls
    ]
    provider = MockModelProvider(default_response="Done", tool_call_sequence=tool_sequence)
    
    # First call
    res1 = provider.generate(ModelRequest(prompt="Step 1", capability=ModelCapability.CODE_GENERATION))
    assert len(res1.tool_calls) == 1
    assert res1.tool_calls[0].tool_name == "read_file"

    # Second call
    res2 = provider.generate(ModelRequest(prompt="Step 2", capability=ModelCapability.CODE_GENERATION))
    assert len(res2.tool_calls) == 0


def test_model_router_capability_dispatch():
    router = ModelRouter()
    mock_fast = MockModelProvider(default_response="Fast classification")
    mock_reason = MockModelProvider(default_response="Deep reasoning plan")

    router.register_provider("mock_fast", mock_fast)
    router.register_provider("mock_reason", mock_reason)

    router.set_route(ModelCapability.FAST_INFERENCE, "mock_fast")
    router.set_route(ModelCapability.REASONING, "mock_reason")

    res_fast = router.route(ModelRequest(prompt="Triage", capability=ModelCapability.FAST_INFERENCE))
    assert res_fast.content == "Fast classification"

    res_reason = router.route(ModelRequest(prompt="Architecture design", capability=ModelCapability.REASONING))
    assert res_reason.content == "Deep reasoning plan"

    assert router.total_prompt_tokens > 0
