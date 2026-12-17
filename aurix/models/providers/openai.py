"""OpenAI Foundation Model Provider Adapter for Aurix."""

import os
from typing import Optional
from aurix.models.base import BaseModelProvider, ModelCapability, ModelRequest, ModelResponse


class OpenAIModelProvider(BaseModelProvider):
    """Adapter for OpenAI models (GPT-4o, GPT-4o-mini, o3-mini)."""

    def __init__(self, api_key: Optional[str] = None, default_model: str = "gpt-4o") -> None:
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.default_model = default_model

    def supports_capability(self, capability: ModelCapability) -> bool:
        return True

    def generate(self, request: ModelRequest) -> ModelResponse:
        if not self.api_key:
            raise ValueError(
                "OPENAI_API_KEY is not configured. "
                "Set the OPENAI_API_KEY environment variable or use MockModelProvider."
            )
        
        # When openai library is installed, use OpenAI client
        try:
            from openai import OpenAI
            client = OpenAI(api_key=self.api_key)
            completion = client.chat.completions.create(
                model=self.default_model,
                messages=[
                    {"role": "system", "content": request.system_prompt or "You are Aurix."},
                    {"role": "user", "content": request.prompt},
                ],
                temperature=request.temperature,
                max_tokens=request.max_tokens,
            )
            content = completion.choices[0].message.content or ""
            return ModelResponse(
                content=content,
                tokens_prompt=completion.usage.prompt_tokens if completion.usage else 0,
                tokens_completion=completion.usage.completion_tokens if completion.usage else 0,
                model_name=self.default_model,
            )
        except ImportError:
            raise NotImplementedError(
                "The 'openai' Python package is not installed. Run 'pip install openai' to activate live OpenAI calls."
            )
