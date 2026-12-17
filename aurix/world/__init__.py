"""Aurix World & Environment Intelligence Package.

Provides global environment state graphs, external signal fusion,
dependency blast-radius analysis, and autonomous trigger engines.
"""

from aurix.world.environment_graph import (
    NodeType,
    EdgeType,
    NodeStatus,
    WorldNode,
    WorldEdge,
    EnvironmentStateGraph,
)
from aurix.world.signal_fusion import (
    SignalSource,
    SignalSeverity,
    ExternalSignal,
    CorrelatedIncident,
    SignalFusionEngine,
)
from aurix.world.trigger_engine import (
    HealthRule,
    TriggerEvent,
    EnvironmentTriggerEngine,
)

__all__ = [
    "NodeType",
    "EdgeType",
    "NodeStatus",
    "WorldNode",
    "WorldEdge",
    "EnvironmentStateGraph",
    "SignalSource",
    "SignalSeverity",
    "ExternalSignal",
    "CorrelatedIncident",
    "SignalFusionEngine",
    "HealthRule",
    "TriggerEvent",
    "EnvironmentTriggerEngine",
]
