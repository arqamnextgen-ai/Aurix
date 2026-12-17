import uuid
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
from pydantic import BaseModel, Field

from aurix.security.risk_tiers import RiskTier


class VerificationResult(BaseModel):
    """Independent verification result for tool actions."""
    verified: bool
    proof: Dict[str, Any] = Field(default_factory=dict)
    verifier_name: str = "default_verifier"
    error: Optional[str] = None


class ToolRequest(BaseModel):
    """Standardized request contract passed to the Universal Tool Gateway."""
    request_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    tool_name: str
    arguments: Dict[str, Any] = Field(default_factory=dict)
    caller_agent_id: str = "aurix-agent"
    session_id: Optional[str] = None
    dry_run: bool = False
    timeout_seconds: float = 30.0
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ToolResult(BaseModel):
    """Standardized result returned by any tool execution."""
    success: bool
    output: Any
    error: Optional[str] = None
    execution_time_ms: float = 0.0
    dry_run: bool = False
    verification_result: Optional[VerificationResult] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ToolMetadata(BaseModel):
    """Rich metadata describing a tool's capabilities and safety characteristics."""
    name: str
    description: str
    risk_tier: RiskTier
    input_schema: Dict[str, Any] = Field(default_factory=dict)
    output_schema: Dict[str, Any] = Field(default_factory=dict)
    required_permissions: List[str] = Field(default_factory=list)
    supports_dry_run: bool = True
    verification_strategy: str = "file_hash_or_execution"


class BaseTool(ABC):
    """Abstract Base Class for all Aurix tools."""

    name: str
    description: str
    risk_tier: RiskTier = RiskTier.MEDIUM
    supports_dry_run: bool = True
    required_permissions: List[str] = []

    @abstractmethod
    def execute(self, **kwargs: Any) -> ToolResult:
        """Executes the tool with given validated arguments."""
        pass

    def dry_run(self, **kwargs: Any) -> ToolResult:
        """Simulates tool execution without side effects."""
        return ToolResult(
            success=True,
            output=f"[DRY_RUN_SIMULATION] Would execute tool '{self.name}' with args: {list(kwargs.keys())}",
            dry_run=True,
            metadata={"simulated": True, "tool_name": self.name},
        )

    def get_metadata(self) -> ToolMetadata:
        """Returns standard metadata for Universal Tool Gateway."""
        return ToolMetadata(
            name=self.name,
            description=self.description,
            risk_tier=self.risk_tier,
            supports_dry_run=self.supports_dry_run,
            required_permissions=self.required_permissions,
        )

    def get_schema(self) -> Dict[str, Any]:
        """Returns JSON schema representation for model tool-use."""
        return {
            "name": self.name,
            "description": self.description,
            "risk_tier": self.risk_tier.value,
            "supports_dry_run": self.supports_dry_run,
        }

