"""Deterministic Mock Model Provider for Offline Testing."""

from typing import List, Optional, Callable, Dict, Any
from aurix.models.base import BaseModelProvider, ModelCapability, ModelRequest, ModelResponse, ToolCallRequest


class MockModelProvider(BaseModelProvider):
    """Zero-cost deterministic model provider for unit tests and local mock runs."""

    def __init__(
        self,
        default_response: str = "Mock model response",
        tool_call_sequence: Optional[List[List[ToolCallRequest]]] = None,
        custom_handler: Optional[Callable[[ModelRequest], ModelResponse]] = None,
    ) -> None:
        self.default_response = default_response
        self.tool_call_sequence = tool_call_sequence or []
        self.custom_handler = custom_handler
        self.call_history: List[ModelRequest] = []
        self._call_count = 0

    def supports_capability(self, capability: ModelCapability) -> bool:
        """Supports all capabilities in mock mode."""
        return True

    def generate(self, request: ModelRequest) -> ModelResponse:
        """Generates mock response, advancing through pre-programmed tool calls if configured."""
        self.call_history.append(request)
        self._call_count += 1

        if self.custom_handler:
            return self.custom_handler(request)

        tool_calls = []
        if self.tool_call_sequence and len(self.tool_call_sequence) >= self._call_count:
            tool_calls = self.tool_call_sequence[self._call_count - 1]

        return ModelResponse(
            content=self.default_response,
            tool_calls=tool_calls,
            tokens_prompt=len(request.prompt.split()),
            tokens_completion=len(self.default_response.split()),
            model_name="aurix-mock-v1",
            finish_reason="tool_calls" if tool_calls else "stop",
        )
