"""AURIX Frontier Operational Intelligence Subsystem.

Provides centralized platform orchestration across all 20 subsystems,
cross-domain mission dispatching, and autonomous self-healing resilience.
"""

from aurix.frontier.orchestrator import (
    FrontierPlatformState,
    SubsystemDescriptor,
    FrontierOrchestrator,
)
from aurix.frontier.mission_control import (
    MissionPriority,
    MissionStage,
    UnifiedMission,
    UnifiedMissionControl,
)
from aurix.frontier.self_healing import (
    AnomalyType,
    IncidentRecord,
    SelfHealingEngine,
)

__all__ = [
    "FrontierPlatformState",
    "SubsystemDescriptor",
    "FrontierOrchestrator",
    "MissionPriority",
    "MissionStage",
    "UnifiedMission",
    "UnifiedMissionControl",
    "AnomalyType",
    "IncidentRecord",
    "SelfHealingEngine",
]
