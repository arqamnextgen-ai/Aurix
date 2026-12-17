"""AURIX Developer API Platform Package."""

from aurix.api.models import (
    ChatMessage,
    ChatCompletionRequest,
    ChatCompletionResponse,
    ChatCompletionChoice,
    UsageStats,
    ModelObject,
    ModelListResponse,
    ApiKeyCreateRequest,
    ApiKeyResponse,
    ApiKeyMetadata,
    UsageResponse,
)
from aurix.api.key_manager import ApiKeyManager, global_api_key_manager
from aurix.api.auth import authenticate_api_key
from aurix.api.v1_router import router as v1_router

__all__ = [
    "ChatMessage",
    "ChatCompletionRequest",
    "ChatCompletionResponse",
    "ChatCompletionChoice",
    "UsageStats",
    "ModelObject",
    "ModelListResponse",
    "ApiKeyCreateRequest",
    "ApiKeyResponse",
    "ApiKeyMetadata",
    "UsageResponse",
    "ApiKeyManager",
    "global_api_key_manager",
    "authenticate_api_key",
    "v1_router",
]
