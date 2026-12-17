"""Session and Execution Context Tracking for Aurix."""

import uuid
from datetime import datetime, timezone
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field

from aurix.memory.session_memory import SessionMemory


class AurixSession(BaseModel):
    """Tracks a user interaction session with Aurix."""
    session_id: str = Field(default_factory=lambda: f"sess-{uuid.uuid4().hex[:8]}")
    user_id: str = "founder"
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    active_goal: Optional[str] = None
    is_active: bool = True
    metadata: Dict[str, Any] = Field(default_factory=dict)
