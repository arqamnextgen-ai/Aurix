"""Agent Specification Contract for Agent Factory."""

import uuid
from typing import List, Set, Optional
from pydantic import BaseModel, Field

from aurix.models.base import ModelCapability


class AgentSpec(BaseModel):
    """Specification used by AgentFactory to generate purpose-built agents."""
    agent_id: str = Field(default_factory=lambda: f"agent-{uuid.uuid4().hex[:8]}")
    role_name: str
    purpose: str
    system_prompt: str
    allowed_tools: Set[str] = Field(default_factory=set)
    preferred_capability: ModelCapability = ModelCapability.REASONING
    max_iterations: int = 15
    timeout_seconds: int = 300
    read_only: bool = False
