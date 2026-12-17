"""AURIX Autonomous App Maintenance & Self-Healing Engine (Milestone 36).

Provides continuous live website & API health monitoring, automated bug
reproduction test synthesis, zero-downtime canary rollback triggers, and
autonomous self-healing Git Pull Request generation.
"""

from aurix.maintenance.health_monitor import (
    LiveHealthMonitor,
    HealthStatus,
    AnomalyType,
    MetricReading,
    ServiceHealthReport,
)
from aurix.maintenance.bug_reproducer import (
    LiveBugReproducer,
    DefectSeverity,
    ReproductionStatus,
    IncidentTrace,
    ReproductionTest,
)
from aurix.maintenance.self_healer import (
    AutonomousSelfHealer,
    HealingActionType,
    HealingPlan,
    RollbackRecord,
    AutoPRSpec,
)

__all__ = [
    "LiveHealthMonitor",
    "HealthStatus",
    "AnomalyType",
    "MetricReading",
    "ServiceHealthReport",
    "LiveBugReproducer",
    "DefectSeverity",
    "ReproductionStatus",
    "IncidentTrace",
    "ReproductionTest",
    "AutonomousSelfHealer",
    "HealingActionType",
    "HealingPlan",
    "RollbackRecord",
    "AutoPRSpec",
]
