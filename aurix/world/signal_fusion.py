"""External Signal Fusion and Telemetry Event Bus for Aurix World Intelligence.

Ingests external signals from Git webhooks, CI/CD pipelines, metrics monitors,
and server agents, deduplicating alerts and synthesizing correlated incidents.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
import hashlib
from typing import Any, Dict, List, Optional
import uuid

from aurix.world.environment_graph import (
    EnvironmentStateGraph,
    NodeStatus,
)


class SignalSource(str, Enum):
    """Origin of the external telemetry or event signal."""
    GIT_WEBHOOK = "GIT_WEBHOOK"
    CI_CD = "CI_CD"
    METRICS_TELEMETRY = "METRICS_TELEMETRY"
    SERVER_AGENT = "SERVER_AGENT"
    EXTERNAL_ALERT = "EXTERNAL_ALERT"


class SignalSeverity(str, Enum):
    """Severity classification of incoming signals."""
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


@dataclass
class ExternalSignal:
    """Individual telemetry signal, webhook event, or system alert."""
    signal_id: str
    source: SignalSource
    severity: SignalSeverity
    target_node_id: str
    title: str
    payload: Dict[str, Any] = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def fingerprint(self) -> str:
        """Computes a deduplication fingerprint based on source, target, title, and severity."""
        raw = f"{self.source.value}:{self.target_node_id}:{self.title}:{self.severity.value}"
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    def to_dict(self) -> Dict[str, Any]:
        """Serializes signal to dictionary."""
        return {
            "signal_id": self.signal_id,
            "source": self.source.value,
            "severity": self.severity.value,
            "target_node_id": self.target_node_id,
            "title": self.title,
            "payload": self.payload,
            "timestamp": self.timestamp,
        }


@dataclass
class CorrelatedIncident:
    """Multi-signal incident correlated across shared infrastructure targets."""
    incident_id: str
    target_node_id: str
    primary_severity: SignalSeverity
    signals: List[ExternalSignal]
    summary: str
    correlated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        """Serializes incident to dictionary."""
        return {
            "incident_id": self.incident_id,
            "target_node_id": self.target_node_id,
            "primary_severity": self.primary_severity.value,
            "signal_count": len(self.signals),
            "signals": [s.to_dict() for s in self.signals],
            "summary": self.summary,
            "correlated_at": self.correlated_at,
        }


class SignalFusionEngine:
    """Correlates and deduplicates asynchronous telemetry signals, driving world state updates."""

    def __init__(self, graph: Optional[EnvironmentStateGraph] = None):
        self.graph = graph or EnvironmentStateGraph()
        self._raw_signals: List[ExternalSignal] = []
        self._seen_fingerprints: Dict[str, str] = {}  # fingerprint -> last_timestamp
        self._incidents: Dict[str, CorrelatedIncident] = {}

    def ingest_signal(
        self,
        source: SignalSource,
        severity: SignalSeverity,
        target_node_id: str,
        title: str,
        payload: Optional[Dict[str, Any]] = None,
        deduplicate: bool = True,
    ) -> Optional[ExternalSignal]:
        """Ingests a telemetry signal, applies deduplication, and updates graph state."""
        sig = ExternalSignal(
            signal_id=f"sig-{uuid.uuid4().hex[:8]}",
            source=source,
            severity=severity,
            target_node_id=target_node_id,
            title=title,
            payload=payload or {},
        )

        # Deduplication check
        if deduplicate:
            fp = sig.fingerprint()
            if fp in self._seen_fingerprints:
                # Signal is duplicate of recently processed event
                return None
            self._seen_fingerprints[fp] = sig.timestamp

        self._raw_signals.append(sig)
        self._propagate_state_to_graph(sig)
        return sig

    def _propagate_state_to_graph(self, signal: ExternalSignal) -> None:
        """Reflects signal severity directly onto the target node in the world state graph."""
        target_node = self.graph.get_node(signal.target_node_id)
        if not target_node:
            return

        if signal.severity == SignalSeverity.CRITICAL:
            self.graph.update_node_status(signal.target_node_id, NodeStatus.CRITICAL)
        elif signal.severity == SignalSeverity.ERROR:
            # If not already critical, transition to degraded
            if target_node.status != NodeStatus.CRITICAL:
                self.graph.update_node_status(signal.target_node_id, NodeStatus.DEGRADED)
        elif signal.severity == SignalSeverity.INFO and target_node.status == NodeStatus.DEGRADED:
            # Check if resolution payload provided
            if signal.payload.get("resolved") is True:
                self.graph.update_node_status(signal.target_node_id, NodeStatus.HEALTHY)

    def correlate_incidents(self) -> List[CorrelatedIncident]:
        """Groups raw ingested signals by target node into structured incidents."""
        grouped: Dict[str, List[ExternalSignal]] = {}
        for sig in self._raw_signals:
            if sig.severity in [SignalSeverity.WARNING, SignalSeverity.ERROR, SignalSeverity.CRITICAL]:
                grouped.setdefault(sig.target_node_id, []).append(sig)

        new_incidents: List[CorrelatedIncident] = []
        for target_id, sigs in grouped.items():
            # Determine maximum severity
            max_sev = SignalSeverity.WARNING
            for s in sigs:
                if s.severity == SignalSeverity.CRITICAL:
                    max_sev = SignalSeverity.CRITICAL
                    break
                elif s.severity == SignalSeverity.ERROR and max_sev != SignalSeverity.CRITICAL:
                    max_sev = SignalSeverity.ERROR

            incident_id = f"inc-{uuid.uuid4().hex[:8]}"
            target_name = (
                self.graph.get_node(target_id).name if self.graph.get_node(target_id) else target_id
            )
            summary = (
                f"Incident on '{target_name}': {len(sigs)} related signals detected with peak severity {max_sev.value}."
            )

            incident = CorrelatedIncident(
                incident_id=incident_id,
                target_node_id=target_id,
                primary_severity=max_sev,
                signals=sigs,
                summary=summary,
            )
            self._incidents[incident_id] = incident
            new_incidents.append(incident)

        return new_incidents

    def get_incidents(self) -> List[CorrelatedIncident]:
        """Returns all synthesized incidents."""
        return list(self._incidents.values())
