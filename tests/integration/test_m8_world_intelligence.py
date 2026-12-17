"""Integration test for Milestone 8: World & Environment Intelligence.

Validates:
1. Building live environment topology via UniversalToolGateway
2. Asynchronous signal ingestion & duplicate alert suppression
3. Graph status propagation to CRITICAL
4. Downstream blast radius recursive impact traversal
5. Threshold trigger rule evaluation (AUTOMATED_AGENT_FAILOVER)
6. Cryptographic SHA-256 chained audit integrity validation
"""

import pytest

from aurix.tools.gateway import UniversalToolGateway
from aurix.tools.base import ToolRequest
from aurix.tools.world_tool import EnvironmentWorldTool
from aurix.world.environment_graph import EnvironmentStateGraph, NodeType, NodeStatus
from aurix.world.signal_fusion import SignalFusionEngine
from aurix.world.trigger_engine import EnvironmentTriggerEngine, HealthRule


def test_m8_world_intelligence_end_to_end():
    # 1. Setup shared world core
    graph = EnvironmentStateGraph(name="Production Cluster Mesh")
    fusion = SignalFusionEngine(graph=graph)
    trigger_engine = EnvironmentTriggerEngine(graph=graph)

    # Register autonomous trigger rule
    trigger_engine.register_rule(
        HealthRule(
            rule_id="rule-db-failover",
            name="Database Outage Auto-Failover",
            target_action="AUTOMATED_AGENT_FAILOVER",
            status_threshold=NodeStatus.CRITICAL,
            node_type=NodeType.DATABASE,
        )
    )

    # 2. Setup gateway
    gateway = UniversalToolGateway()
    world_tool = EnvironmentWorldTool(
        graph=graph,
        fusion_engine=fusion,
        trigger_engine=trigger_engine,
    )
    gateway.register_tool(world_tool)

    # 3. Construct multi-tier topology via Gateway
    # Ingress -> Order API -> CockroachDB
    gateway.execute_request(
        ToolRequest(
            tool_name="environment_world",
            arguments={"action": "ADD_NODE", "node_id": "ingress", "node_name": "K8s Ingress", "node_type": "SERVICE"},
            caller_agent_id="infra-agent",
        )
    )
    gateway.execute_request(
        ToolRequest(
            tool_name="environment_world",
            arguments={"action": "ADD_NODE", "node_id": "order-api", "node_name": "Order API", "node_type": "SERVICE"},
            caller_agent_id="infra-agent",
        )
    )
    gateway.execute_request(
        ToolRequest(
            tool_name="environment_world",
            arguments={"action": "ADD_NODE", "node_id": "cockroach-db", "node_name": "CockroachDB Cluster", "node_type": "DATABASE"},
            caller_agent_id="infra-agent",
        )
    )

    gateway.execute_request(
        ToolRequest(
            tool_name="environment_world",
            arguments={"action": "ADD_EDGE", "source_id": "ingress", "target_id": "order-api", "edge_type": "DEPENDS_ON"},
            caller_agent_id="infra-agent",
        )
    )
    gateway.execute_request(
        ToolRequest(
            tool_name="environment_world",
            arguments={"action": "ADD_EDGE", "source_id": "order-api", "target_id": "cockroach-db", "edge_type": "DEPENDS_ON"},
            caller_agent_id="infra-agent",
        )
    )

    # 4. Ingest external telemetry signal (Critical Storage Outage)
    res_sig1 = gateway.execute_request(
        ToolRequest(
            tool_name="environment_world",
            arguments={
                "action": "INGEST_SIGNAL",
                "signal_source": "SERVER_AGENT",
                "signal_severity": "CRITICAL",
                "target_id": "cockroach-db",
                "signal_title": "Storage Volume I/O Hang (>5000ms)",
            },
            caller_agent_id="telemetry-listener",
        )
    )
    assert res_sig1.success is True

    # Ingest duplicate signal -> deduplicated!
    res_sig2 = gateway.execute_request(
        ToolRequest(
            tool_name="environment_world",
            arguments={
                "action": "INGEST_SIGNAL",
                "signal_source": "SERVER_AGENT",
                "signal_severity": "CRITICAL",
                "target_id": "cockroach-db",
                "signal_title": "Storage Volume I/O Hang (>5000ms)",
            },
            caller_agent_id="telemetry-listener",
        )
    )
    assert res_sig2.success is True
    assert res_sig2.output.get("deduplicated") is True

    # Verify node status transitioned to CRITICAL
    db_node = graph.get_node("cockroach-db")
    assert db_node.status == NodeStatus.CRITICAL

    # 5. Calculate Blast Radius of the DB outage
    blast_res = gateway.execute_request(
        ToolRequest(
            tool_name="environment_world",
            arguments={"action": "CALCULATE_BLAST_RADIUS", "node_id": "cockroach-db"},
            caller_agent_id="triage-agent",
        )
    )
    assert blast_res.success is True
    blast = blast_res.output
    assert blast["total_affected_count"] == 2
    affected_names = [n["name"] for n in blast["affected_nodes"]]
    assert "Order API" in affected_names
    assert "K8s Ingress" in affected_names

    # 6. Evaluate autonomous health trigger
    trig_res = gateway.execute_request(
        ToolRequest(
            tool_name="environment_world",
            arguments={"action": "EVALUATE_TRIGGERS"},
            caller_agent_id="vigilance-agent",
        )
    )
    assert trig_res.success is True
    assert trig_res.output["fired_triggers_count"] == 1
    trigger_record = trig_res.output["triggers"][0]
    assert trigger_record["action"] == "AUTOMATED_AGENT_FAILOVER"
    assert trigger_record["node_id"] == "cockroach-db"

    # 7. Verify Cryptographic SHA-256 Audit Trail
    assert gateway.audit_trail.verify_chain_integrity() is True
    chain = gateway.audit_trail.get_chain()
    assert len(chain) >= 7
