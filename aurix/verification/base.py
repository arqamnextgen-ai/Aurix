"""Base Verification Interfaces and Schemas for Aurix."""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from datetime import datetime, timezone
from pydantic import BaseModel, Field


class VerificationResult(BaseModel):
    """Encapsulates the empirical outcome of a verification check."""
    verifier_name: str
    passed: bool
    details: Dict[str, Any] = Field(default_factory=dict)
    failure_reason: Optional[str] = None
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class BaseVerifier(ABC):
    """Abstract Base Class for empirical verifiers."""

    name: str

    @abstractmethod
    def verify(self, **kwargs: Any) -> VerificationResult:
        """Runs empirical verification check and returns a structured result."""
        pass
