"""Risk Classification Tiers for Aurix Security Engine."""

from enum import Enum
from typing import Dict, Any


class RiskTier(str, Enum):
    """Four-tier risk classification system.
    
    LOW: Read-only, public data, search, local analysis, metric calculations.
    MEDIUM: Ephemeral sandbox modifications, local code builds, test executions.
    HIGH: Persistent state modifications, Git pushes, PR creation, external communication.
    CRITICAL: Financial actions, credential rotation, destructive deletes, production deployment.
    """
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"

    @property
    def requires_human_approval(self) -> bool:
        """Determines if the action requires explicit human confirmation."""
        return self in (RiskTier.HIGH, RiskTier.CRITICAL)

    @property
    def allows_autonomous_execution(self) -> bool:
        """Determines if the action may execute autonomously in an authorized sandbox."""
        return self in (RiskTier.LOW, RiskTier.MEDIUM)
