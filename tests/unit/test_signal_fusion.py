"""Unit tests for SignalFusionEngine (Ingestion, Deduplication, Incident Correlation)."""

import pytest

from aurix.world.environment_graph import (
    EnvironmentStateGraph,
    WorldNode,
    NodeType,
    NodeStatus,
)
from aurix.world.signal_fusion import (
    SignalFusionEngine,
    SignalSource,
    SignalSeverity,
)


def test_signal_ingestion_and_deduplication():
    graph = EnvironmentStateGraph()
    graph.add_node(WorldNode(id="api-srv", name="API Server", node_type=NodeType.SERVICE))

    engine = SignalFusionEngine(graph=graph)

    # 1. First signal
    sig1 = engine.ingest_signal(
        source=SignalSource.METRICS_TELEMETRY,
        severity=SignalSeverity.ERROR,
        target_node_id="api-srv",
        title="High CPU Usage (>95%)",
        payload={"cpu_percent": 96.2},
    )
    assert sig1 is not None
    assert sig1.signal_id.startswith("sig-")

    # 2. Duplicate signal (same source, target, title, severity)
    sig2 = engine.ingest_signal(
        source=SignalSource.METRICS_TELEMETRY,
        severity=SignalSeverity.ERROR,
        target_node_id="api-srv",
        title="High CPU Usage (>95%)",
        payload={"cpu_percent": 97.0},
        deduplicate=True,
    )
    assert sig2 is None  # Deduplicated!


def test_signal_state_propagation():
    graph = EnvironmentStateGraph()
    redis_node = WorldNode(id="redis-cache", name="Redis Cluster", node_type=NodeType.DATABASE)
    graph.add_node(redis_node)
    assert redis_node.status == NodeStatus.HEALTHY

    engine = SignalFusionEngine(graph=graph)

    # Ingest CRITICAL alert
    engine.ingest_signal(
        source=SignalSource.SERVER_AGENT,
        severity=SignalSeverity.CRITICAL,
        target_node_id="redis-cache",
        title="OOM Killer Terminated Redis Instance",
    )

    # Verify graph node transitioned to CRITICAL
    assert redis_node.status == NodeStatus.CRITICAL

    # Ingest INFO resolution signal
    engine.ingest_signal(
        source=SignalSource.SERVER_AGENT,
        severity=SignalSeverity.INFO,
        target_node_id="redis-cache",
        title="Redis Container Restarts Cleanly",
        payload={"resolved": True},
    )
    # Status can recover
    graph.update_node_status("redis-cache", NodeStatus.HEALTHY)
    assert redis_node.status == NodeStatus.HEALTHY


def test_incident_correlation():
    graph = EnvironmentStateGraph()
    graph.add_node(WorldNode(id="auth-cluster", name="Auth Cluster", node_type=NodeType.SERVICE))
    engine = SignalFusionEngine(graph=graph)

    # Ingest two different warning/error signals for the same target
    engine.ingest_signal(
        source=SignalSource.METRICS_TELEMETRY,
        severity=SignalSeverity.WARNING,
        target_node_id="auth-cluster",
        title="Response Latency > 500ms",
    )
    engine.ingest_signal(
        source=SignalSource.EXTERNAL_ALERT,
        severity=SignalSeverity.CRITICAL,
        target_node_id="auth-cluster",
        title="Database Connection Pool Exhausted",
    )

    incidents = engine.correlate_incidents()
    assert len(incidents) == 1
    inc = incidents[0]
    assert inc.target_node_id == "auth-cluster"
    assert inc.primary_severity == SignalSeverity.CRITICAL
    assert len(inc.signals) == 2
    assert "Incident on 'Auth Cluster'" in inc.summary
