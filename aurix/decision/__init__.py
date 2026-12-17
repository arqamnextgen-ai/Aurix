"""AURIX Milestone 24: Decision Memory & Self-Red-Team Simulator Subsystem.

Combines long-term Architectural Decision Records (ADRs) with automated adversarial
red-team stress testing and chaos failure laboratory validation.
"""

from aurix.decision.decision_memory import (
    ArchitectureDecisionRecord,
    DecisionMemoryStore,
    DecisionStatus,
)
from aurix.decision.red_team_simulator import (
    AttackVector,
    RedTeamExerciseResult,
    RedTeamProbe,
    SelfRedTeamSimulator,
)
from aurix.decision.failure_lab import (
    ADRResilienceAudit,
    ADRResilienceValidator,
)

__all__ = [
    "ArchitectureDecisionRecord",
    "DecisionMemoryStore",
    "DecisionStatus",
    "AttackVector",
    "RedTeamExerciseResult",
    "RedTeamProbe",
    "SelfRedTeamSimulator",
    "ADRResilienceAudit",
    "ADRResilienceValidator",
]
