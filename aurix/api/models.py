"""Data models and schemas for AURIX V1 Developer API."""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any


class ChatMessage(BaseModel):
    role: str
    content: str
    name: Optional[str] = None


class ChatCompletionRequest(BaseModel):
    model_config = {"protected_namespaces": ()}

    model: str
    messages: List[ChatMessage]
    temperature: Optional[float] = 0.7
    max_tokens: Optional[int] = 2048
    stream: Optional[bool] = False
    tools: Optional[List[Dict[str, Any]]] = None
    user: Optional[str] = None


class ChatCompletionChoice(BaseModel):
    index: int = 0
    message: ChatMessage
    finish_reason: str = "stop"


class UsageStats(BaseModel):
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0


class ChatCompletionResponse(BaseModel):
    model_config = {"protected_namespaces": ()}

    id: str
    object: str = "chat.completion"
    created: int
    model: str
    choices: List[ChatCompletionChoice]
    usage: UsageStats
    system_fingerprint: Optional[str] = "fp_aurix_v1"


class ModelObject(BaseModel):
    id: str
    object: str = "model"
    created: int
    owned_by: str = "aurix"
    display_name: Optional[str] = None
    description: Optional[str] = None
    capabilities: Optional[List[str]] = None
    availability: Optional[str] = "available"
    pricing_tier: Optional[str] = "included"
    version: Optional[str] = "1.0.0"
    access_requirements: Optional[str] = "API Key required"



class ModelListResponse(BaseModel):
    object: str = "list"
    data: List[ModelObject]


class ApiKeyCreateRequest(BaseModel):
    name: str = "Default API Key"
    scopes: Optional[List[str]] = Field(default_factory=lambda: ["chat:write", "models:read", "usage:read"])
    rate_limit_rpm: Optional[int] = 60
    tier: Optional[str] = "developer_api"


class ApiKeyResponse(BaseModel):
    key_id: str
    name: str
    api_key: str  # Plaintext returned strictly once upon creation
    key_prefix: str
    scopes: List[str]
    rate_limit_rpm: int
    status: str
    created_at: str
    expires_at: Optional[str] = None


class ApiKeyMetadata(BaseModel):
    key_id: str
    name: str
    key_prefix: str
    scopes: List[str]
    rate_limit_rpm: int
    status: str
    created_at: str
    last_used_at: Optional[str] = None
    expires_at: Optional[str] = None


class UsageResponse(BaseModel):
    user_id: str
    tier: str
    tokens_prompt: int
    tokens_completion: int
    requests_today: int
    daily_quota: int
    rate_limit_rpm: int
    period_start: str
    period_end: str


class CapabilityItem(BaseModel):
    id: str
    name: str
    category: str
    description: str
    status: str  # AVAILABLE, PREVIEW, COMING SOON, NOT CONFIGURED
    supported_models: List[str]
    provider_status: str


class CapabilitiesListResponse(BaseModel):
    object: str = "list"
    data: List[CapabilityItem]


class ChatCompletionChunkDelta(BaseModel):
    role: Optional[str] = None
    content: Optional[str] = None


class ChatCompletionChunkChoice(BaseModel):
    index: int = 0
    delta: ChatCompletionChunkDelta
    finish_reason: Optional[str] = None


class ChatCompletionChunk(BaseModel):
    id: str
    object: str = "chat.completion.chunk"
    created: int
    model: str
    choices: List[ChatCompletionChunkChoice]


class UserRegisterRequest(BaseModel):
    email: str
    password: str
    name: Optional[str] = None


class UserLoginRequest(BaseModel):
    email: str
    password: str


class UserAuthResponse(BaseModel):
    user_id: str
    email: str
    name: str
    tier: str
    session_token: str


class UserProfileResponse(BaseModel):
    user_id: str
    email: str
    name: str
    tier: str
    created_at: Optional[str] = None


