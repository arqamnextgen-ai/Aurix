"""Local Ollama / vLLM Provider Adapter for Aurix."""

import os
import json
import urllib.request
from typing import Optional
from aurix.models.base import BaseModelProvider, ModelCapability, ModelRequest, ModelResponse


class OllamaModelProvider(BaseModelProvider):
    """Adapter for local, private, air-gapped models via Ollama REST API."""

    def __init__(self, base_url: Optional[str] = None, default_model: str = "llama3:latest") -> None:
        self.base_url = base_url or os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        self.default_model = default_model

    def supports_capability(self, capability: ModelCapability) -> bool:
        return True

    def generate(self, request: ModelRequest) -> ModelResponse:
        url = f"{self.base_url.rstrip('/')}/api/generate"
        payload = {
            "model": self.default_model,
            "prompt": request.prompt,
            "system": request.system_prompt,
            "stream": False,
            "options": {"temperature": request.temperature},
        }

        try:
            req_data = json.dumps(payload).encode("utf-8")
            req = urllib.request.Request(url, data=req_data, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return ModelResponse(
                    content=data.get("response", ""),
                    tokens_prompt=data.get("prompt_eval_count", 0),
                    tokens_completion=data.get("eval_count", 0),
                    model_name=self.default_model,
                )
        except Exception as e:
            raise ConnectionError(
                f"Failed to connect to local Ollama server at {self.base_url}. Error: {e}"
            )
