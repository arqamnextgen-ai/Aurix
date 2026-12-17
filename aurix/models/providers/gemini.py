"""Google Gemini Model Provider Adapter for Aurix."""

import os
from typing import Optional
from aurix.models.base import BaseModelProvider, ModelCapability, ModelRequest, ModelResponse


class GeminiModelProvider(BaseModelProvider):
    """Adapter for Google Gemini models via google-generativeai."""

    def __init__(self, api_key: Optional[str] = None, default_model: str = "gemini-1.5-flash") -> None:
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        self.default_model = default_model
        if self.api_key:
            try:
                import google.generativeai as genai
                genai.configure(api_key=self.api_key)
            except Exception:
                pass

    def supports_capability(self, capability: ModelCapability) -> bool:
        return True

    def generate(self, request: ModelRequest) -> ModelResponse:
        """Invokes Gemini API."""
        if not self.api_key:
            raise ValueError(
                "GEMINI_API_KEY environment variable is not configured. "
                "Provide an API key or use CognitiveResponseEngine."
            )
        
        try:
            import google.generativeai as genai
            genai.configure(api_key=self.api_key)
            model_name = self.default_model or "gemini-1.5-flash"
            model = genai.GenerativeModel(model_name)
            system = request.system_prompt or ""
            prompt_content = f"{system}\n\n{request.prompt}" if system else request.prompt
            resp = model.generate_content(prompt_content)
            content = resp.text if hasattr(resp, "text") and resp.text else ""
            return ModelResponse(
                content=content,
                tokens_prompt=max(1, len(request.prompt.split()) * 2),
                tokens_completion=max(1, len(content.split()) * 2),
                model_name=model_name,
            )
        except Exception as e:
            raise RuntimeError(f"Gemini API invocation error: {e}")
