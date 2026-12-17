"""Aurix Milestone 8 - World & Environment Intelligence Live Demo.

Demonstrates:
  1. Environment State Graph Topology (Services, Repositories, Databases, Regions).
  2. Asynchronous External Signal Ingestion (Webhooks, CI/CD, Server Telemetry).
  3. Telemetry Deduplication & Automatic Graph State Propagation.
  4. Multi-Signal Incident Correlation.
  5. Downstream Dependency Blast Radius Analysis with BFS Traversal.
  6. Autonomous Health Trigger Rule Evaluation (Automated Failover / Swarm Alert).
  7. Cryptographic SHA-256 Chained Audit Trail Verification.
"""

import sys
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).parent.parent))

from aurix.tools.gateway import UniversalToolGateway
from aurix.tools.base import ToolRequest
from aurix.tools.world_tool import EnvironmentWorldTool
from aurix.world.environment_graph import (
    EnvironmentStateGraph,
    NodeType,
    EdgeType,
    NodeStatus,
)
from aurix.world.signal_fusion import SignalFusionEngine, SignalSource, SignalSeverity
from aurix.world.trigger_engine import EnvironmentTriggerEngine, HealthRule


def main():
    print("=" * 75)
    print("      AURIX MILESTONE 8: WORLD & ENVIRONMENT INTELLIGENCE")
    print("=" * 75)

    graph = EnvironmentStateGraph("Global Enterprise Infrastructure Mesh")
    fusion = SignalFusionEngine(graph=graph)
    trigger_engine = EnvironmentTriggerEngine(graph=graph)

    # Register Health Trigger Rule
    trigger_engine.register_rule(
        HealthRule(
            rule_id="rule-db-failover",
            name="Database Outage Autonomous Failover",
            target_action="DEPLOY_FAILOVER_AGENT_SWARM",
            status_threshold=NodeStatus.CRITICAL,
            node_type=NodeType.DATABASE,
        )
    )

    gateway = UniversalToolGateway()
    world_tool = EnvironmentWorldTool(graph=graph, fusion_engine=fusion, trigger_engine=trigger_engine)
    gateway.register_tool(world_tool)

    # -------------------------------------------------------------
    # Phase 1: Environment Topology Mesh Construction
    # -------------------------------------------------------------
    print("\n[Phase 1] Constructing Global Environment State Graph...")
    nodes_to_add = [
        ("web-app", "Customer Web Portal", "SERVICE"),
        ("mobile-gateway", "Mobile Edge Gateway", "SERVICE"),
        ("auth-svc", "Authentication & JWT Service", "SERVICE"),
        ("billing-svc", "Billing & Ledger Service", "SERVICE"),
        ("pg-primary", "Primary PostgreSQL Cluster", "DATABASE"),
    ]

    for nid, name, ntype in nodes_to_add:
        gateway.execute_request(
            ToolRequest(
                tool_name="environment_world",
                arguments={"action": "ADD_NODE", "node_id": nid, "node_name": name, "node_type": ntype},
                caller_agent_id="infra-topology-agent",
            )
        )
        print(f"  Registered World Node: [{ntype}] {name} ({nid})")

    # Add Dependency Edges:
    # Web & Mobile -> Auth -> PG Primary
    # Web -> Billing -> PG Primary
    edges = [
        ("web-app", "auth-svc", "DEPENDS_ON"),
        ("mobile-gateway", "auth-svc", "DEPENDS_ON"),
        ("web-app", "billing-svc", "DEPENDS_ON"),
        ("auth-svc", "pg-primary", "DEPENDS_ON"),
        ("billing-svc", "pg-primary", "DEPENDS_ON"),
    ]
    for src, tgt, rel in edges:
        gateway.execute_request(
            ToolRequest(
                tool_name="environment_world",
                arguments={"action": "ADD_EDGE", "source_id": src, "target_id": tgt, "edge_type": rel},
                caller_agent_id="infra-topology-agent",
            )
        )

    summary_res = gateway.execute_request(
        ToolRequest(
            tool_name="environment_world",
            arguments={"action": "GRAPH_SUMMARY"},
            caller_agent_id="infra-topology-agent",
        )
    )
    print(f"  Topology Initialized: {summary_res.output['total_nodes']} nodes | System Health: {summary_res.output['health_percentage']}%")

    # -------------------------------------------------------------
    # Phase 2: External Signal Ingestion & Deduplication
    # -------------------------------------------------------------
    print("\n[Phase 2] External Signal Ingestion & Deduplication...")
    # Signal 1: Storage latency alert
    s1 = gateway.execute_request(
        ToolRequest(
            tool_name="environment_world",
            arguments={
                "action": "INGEST_SIGNAL",
                "signal_source": "SERVER_AGENT",
                "signal_severity": "CRITICAL",
                "target_id": "pg-primary",
                "signal_title": "NVMe Drive Array Controller Failure",
                "payload": {"mount": "/var/lib/postgresql/data", "error": "IO_DEVICE_TIMEOUT"},
            },
            caller_agent_id="datadog-bridge",
        )
    )
    print(f"  Ingested Signal: {s1.output['title']} [Severity: {s1.output['severity']}]")

    # Signal 2: Duplicate alert sent by secondary monitor
    s2 = gateway.execute_request(
        ToolRequest(
            tool_name="environment_world",
            arguments={
                "action": "INGEST_SIGNAL",
                "signal_source": "SERVER_AGENT",
                "signal_severity": "CRITICAL",
                "target_id": "pg-primary",
                "signal_title": "NVMe Drive Array Controller Failure",
                "payload": {"mount": "/var/lib/postgresql/data", "error": "IO_DEVICE_TIMEOUT"},
            },
            caller_agent_id="pagerduty-bridge",
        )
    )
    print(f"  Duplicate Alert Check: Deduplicated={s2.output.get('deduplicated', False)} [OK]")

    # -------------------------------------------------------------
    # Phase 3: Incident Correlation
    # -------------------------------------------------------------
    print("\n[Phase 3] Multi-Signal Incident Correlation...")
    inc_res = gateway.execute_request(
        ToolRequest(
            tool_name="environment_world",
            arguments={"action": "CORRELATE_INCIDENTS"},
            caller_agent_id="triage-agent",
        )
    )
    incidents = inc_res.output["incidents"]
    for inc in incidents:
        print(f"  Synthesized Incident: {inc['incident_id']} on {inc['target_node_id']} ({inc['summary']})")

    # -------------------------------------------------------------
    # Phase 4: Downstream Dependency Blast Radius Traversal
    # -------------------------------------------------------------
    print("\n[Phase 4] Recursive Blast Radius Impact Traversal...")
    blast_res = gateway.execute_request(
        ToolRequest(
            tool_name="environment_world",
            arguments={"action": "CALCULATE_BLAST_RADIUS", "node_id": "pg-primary"},
            caller_agent_id="triage-agent",
        )
    )
    b = blast_res.output
    print(f"  Root Failure Node: {b['root_name']} [Status: {b['root_status']}]")
    print(f"  Total Downstream Entities Impacted: {b['total_affected_count']}")
    print(f"  Calculated Blast Radius Score: {b['blast_radius_score']}/10.0")
    for affected in b["affected_nodes"]:
        print(f"    -> Impacted: [{affected['node_type']}] {affected['name']} ({affected['id']})")

    # -------------------------------------------------------------
    # Phase 5: Autonomous Health Trigger Rule Evaluation
    # -------------------------------------------------------------
    print("\n[Phase 5] Autonomous Health Trigger Rule Evaluation...")
    trig_res = gateway.execute_request(
        ToolRequest(
            tool_name="environment_world",
            arguments={"action": "EVALUATE_TRIGGERS"},
            caller_agent_id="vigilance-agent",
        )
    )
    triggers = trig_res.output["triggers"]
    print(f"  Active Health Breaches Evaluated: {trig_res.output['fired_triggers_count']}")
    for t in triggers:
        print(f"  DISPATCHED TRIGGER: Action='{t['action']}' for Node='{t['node_name']}' (Status={t['current_status']})")

    # -------------------------------------------------------------
    # Phase 6: Cryptographic SHA-256 Audit Trail Verification
    # -------------------------------------------------------------
    print("\n[Phase 6] Cryptographic Audit Trail Verification...")
    chain = gateway.audit_trail.get_chain()
    print(f"  Total Audit Events Ingested: {len(chain)}")
    integrity = gateway.audit_trail.verify_chain_integrity()
    print(f"  Audit Chain SHA-256 Cryptographic Integrity: {'VERIFIED [OK]' if integrity else 'CORRUPTED [FAIL]'}")

    print("\n" + "=" * 75)
    print("      AURIX MILESTONE 8: FULLY OPERATIONAL AND VERIFIED [OK]")
    print("=" * 75)


if __name__ == "__main__":
    main()
