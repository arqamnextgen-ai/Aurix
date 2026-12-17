"""Agent Lifecycle States and Context."""

from enum import Enum
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from pydantic import BaseModel, Field


class AgentStatus(str, Enum):
    CREATED = "CREATED"
    INITIALIZING = "INITIALIZING"
    THINKING = "THINKING"
    PROPOSING_ACTION = "PROPOSING_ACTION"
    WAITING_APPROVAL = "WAITING_APPROVAL"
    EXECUTING_TOOL = "EXECUTING_TOOL"
    VERIFYING = "VERIFYING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    TERMINATED = "TERMINATED"


class AgentStepRecord(BaseModel):
    """Encapsulates a single iteration of an agent's execution loop."""
    step_number: int
    status: AgentStatus
    thought: Optional[str] = None
    tool_name: Optional[str] = None
    tool_parameters: Dict[str, Any] = Field(default_factory=dict)
    tool_result: Optional[Any] = None
    verification_passed: Optional[bool] = None
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
