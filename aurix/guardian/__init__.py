"""AURIX Guardian & High-Impact Consensus Architecture Package (Milestone 30).

Provides real-time behavioral anomaly monitoring, Byzantine-tolerant high-impact
action consensus gates with cryptographic bearer tokens, and autonomous compound capability discovery.
"""

from aurix.guardian.behavioral_monitor import (
    BehavioralMonitor,
    BehavioralProfile,
    AgentActionRecord,
    BehavioralAnomalyReport,
    ThreatLevel,
)
from aurix.guardian.consensus_gate import (
    HighImpactConsensusGate,
    HighImpactActionRequest,
    ExecutionToken,
    GateStatus,
)
from aurix.guardian.capability_discovery import (
    CapabilityDiscoveryEngine,
    CompoundSkill,
    PrimitiveStep,
)

__all__ = [
    # Behavioral Monitor
    "BehavioralMonitor",
    "BehavioralProfile",
    "AgentActionRecord",
    "BehavioralAnomalyReport",
    "ThreatLevel",
    # Consensus Gate
    "HighImpactConsensusGate",
    "HighImpactActionRequest",
    "ExecutionToken",
    "GateStatus",
    # Capability Discovery
    "CapabilityDiscoveryEngine",
    "CompoundSkill",
    "PrimitiveStep",
]
