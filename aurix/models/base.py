"""Base Model Provider Abstractions and Interfaces for Aurix."""

from abc import ABC, abstractmethod
from enum import Enum
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class ModelCapability(str, Enum):
    """Capabilities required for different cognitive tasks."""
    REASONING = "REASONING"
    CODE_GENERATION = "CODE_GENERATION"
    FAST_INFERENCE = "FAST_INFERENCE"
    VISION = "VISION"
    SAFETY = "SAFETY"


class ToolCallRequest(BaseModel):
    """Encapsulates a model's intent to execute a tool."""
    tool_name: str
    parameters: Dict[str, Any] = Field(default_factory=dict)
    call_id: Optional[str] = None


class ModelRequest(BaseModel):
    """Normalized prompt request for foundation models."""
    prompt: str
    system_prompt: Optional[str] = None
    capability: ModelCapability = ModelCapability.REASONING
    tools: Optional[List[Dict[str, Any]]] = None
    history: Optional[List[Dict[str, str]]] = None
    metadata: Optional[Dict[str, Any]] = None
    temperature: float = 0.0
    max_tokens: int = 4096


class ModelResponse(BaseModel):
    """Normalized response from any foundation model provider."""
    model_config = {"protected_namespaces": ()}

    content: str
    tool_calls: List[ToolCallRequest] = Field(default_factory=list)
    tokens_prompt: int = 0
    tokens_completion: int = 0
    model_name: str = "unknown"
    finish_reason: str = "stop"


class BaseModelProvider(ABC):
    """Abstract Base Class for model providers (Gemini, Claude, OpenAI, Ollama)."""

    @abstractmethod
    def generate(self, request: ModelRequest) -> ModelResponse:
        """Synchronously generates a response from the model."""
        pass

    @abstractmethod
    def supports_capability(self, capability: ModelCapability) -> bool:
        """Reports whether the provider supports the requested capability."""
        pass
