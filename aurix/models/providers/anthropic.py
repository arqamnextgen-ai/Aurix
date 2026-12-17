"""Anthropic Claude Model Provider Adapter for Aurix."""

import os
from typing import Optional
from aurix.models.base import BaseModelProvider, ModelCapability, ModelRequest, ModelResponse


class AnthropicModelProvider(BaseModelProvider):
    """Adapter for Anthropic Claude models (Claude 3.7 Sonnet, Claude 3.5 Haiku)."""

    def __init__(self, api_key: Optional[str] = None, default_model: str = "claude-3-7-sonnet-20250219") -> None:
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        self.default_model = default_model

    def supports_capability(self, capability: ModelCapability) -> bool:
        return True

    def generate(self, request: ModelRequest) -> ModelResponse:
        if not self.api_key:
            raise ValueError(
                "ANTHROPIC_API_KEY is not configured. "
                "Set the ANTHROPIC_API_KEY environment variable or use MockModelProvider."
            )

        try:
            import anthropic
            client = anthropic.Anthropic(api_key=self.api_key)
            msg = client.messages.create(
                model=self.default_model,
                max_tokens=request.max_tokens,
                system=request.system_prompt or "You are Aurix.",
                messages=[{"role": "user", "content": request.prompt}],
                temperature=request.temperature,
            )
            content = msg.content[0].text if msg.content else ""
            return ModelResponse(
                content=content,
                tokens_prompt=msg.usage.input_tokens,
                tokens_completion=msg.usage.output_tokens,
                model_name=self.default_model,
            )
        except ImportError:
            raise NotImplementedError(
                "The 'anthropic' Python package is not installed. Run 'pip install anthropic' to activate live Claude calls."
            )
