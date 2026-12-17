"""Unit tests for EnvironmentTriggerEngine."""

import pytest

from aurix.world.environment_graph import (
    EnvironmentStateGraph,
    WorldNode,
    NodeType,
    NodeStatus,
)
from aurix.world.trigger_engine import (
    EnvironmentTriggerEngine,
    HealthRule,
    TriggerEvent,
)


def test_health_rule_evaluation_and_trigger_firing():
    graph = EnvironmentStateGraph()
    srv1 = WorldNode(id="svc-checkout", name="Checkout Service", node_type=NodeType.SERVICE, status=NodeStatus.HEALTHY)
    db1 = WorldNode(id="db-postgres", name="Primary DB", node_type=NodeType.DATABASE, status=NodeStatus.HEALTHY)

    graph.add_node(srv1)
    graph.add_node(db1)

    trigger_engine = EnvironmentTriggerEngine(graph=graph)

    # Register rule for any CRITICAL service
    rule_critical_service = HealthRule(
        rule_id="rule-crit-svc",
        name="Critical Service Degradation",
        target_action="SPAWN_REMEDIATION_AGENT",
        status_threshold=NodeStatus.CRITICAL,
        node_type=NodeType.SERVICE,
    )
    trigger_engine.register_rule(rule_critical_service)

    # Initial evaluation: all healthy -> no triggers
    events = trigger_engine.evaluate_rules()
    assert len(events) == 0

    # Service degrades to CRITICAL
    graph.update_node_status("svc-checkout", NodeStatus.CRITICAL)

    # Second evaluation: rule breaches -> 1 trigger event
    events = trigger_engine.evaluate_rules()
    assert len(events) == 1
    t = events[0]
    assert t.node_id == "svc-checkout"
    assert t.action == "SPAWN_REMEDIATION_AGENT"
    assert t.current_status == "CRITICAL"

    # Third evaluation: status has not changed -> does not fire duplicate trigger event
    events_repeat = trigger_engine.evaluate_rules()
    assert len(events_repeat) == 0

    # History contains the event
    assert len(trigger_engine.get_fired_triggers()) == 1
