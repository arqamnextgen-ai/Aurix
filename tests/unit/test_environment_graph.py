"""Unit tests for Aurix EnvironmentStateGraph and Blast Radius calculation."""

import pytest

from aurix.world.environment_graph import (
    EnvironmentStateGraph,
    WorldNode,
    WorldEdge,
    NodeType,
    EdgeType,
    NodeStatus,
)


def test_node_and_edge_management():
    graph = EnvironmentStateGraph("Test Cloud")

    # 1. Add nodes
    api_gw = WorldNode(id="node-gw", name="API Gateway", node_type=NodeType.SERVICE)
    auth_svc = WorldNode(id="node-auth", name="Auth Service", node_type=NodeType.SERVICE)
    db_node = WorldNode(id="node-db", name="Postgres Primary", node_type=NodeType.DATABASE)

    graph.add_node(api_gw)
    graph.add_node(auth_svc)
    graph.add_node(db_node)

    assert graph.get_node("node-gw").name == "API Gateway"
    assert graph.get_node("node-db").status == NodeStatus.HEALTHY

    # 2. Add edges: API GW -> Auth Service -> DB
    graph.add_edge(WorldEdge(source_id="node-gw", target_id="node-auth", edge_type=EdgeType.DEPENDS_ON))
    graph.add_edge(WorldEdge(source_id="node-auth", target_id="node-db", edge_type=EdgeType.DEPENDS_ON))

    # 3. Direct dependencies & dependents
    gw_deps = graph.get_dependencies("node-gw")
    assert len(gw_deps) == 1
    assert gw_deps[0].id == "node-auth"

    db_dependents = graph.get_dependents("node-db")
    assert len(db_dependents) == 1
    assert db_dependents[0].id == "node-auth"


def test_blast_radius_calculation():
    graph = EnvironmentStateGraph()

    # Topology:
    #   Web Frontend -> API Gateway -> Order Service -> Orders DB
    #   Mobile Client -> API Gateway
    nodes = [
        WorldNode(id="frontend", name="Web Frontend", node_type=NodeType.SERVICE),
        WorldNode(id="mobile", name="Mobile App", node_type=NodeType.SERVICE),
        WorldNode(id="gateway", name="API Gateway", node_type=NodeType.SERVICE),
        WorldNode(id="order_svc", name="Order Service", node_type=NodeType.SERVICE),
        WorldNode(id="order_db", name="Orders DB", node_type=NodeType.DATABASE),
    ]
    for n in nodes:
        graph.add_node(n)

    graph.add_edge(WorldEdge(source_id="frontend", target_id="gateway", edge_type=EdgeType.DEPENDS_ON))
    graph.add_edge(WorldEdge(source_id="mobile", target_id="gateway", edge_type=EdgeType.DEPENDS_ON))
    graph.add_edge(WorldEdge(source_id="gateway", target_id="order_svc", edge_type=EdgeType.DEPENDS_ON))
    graph.add_edge(WorldEdge(source_id="order_svc", target_id="order_db", edge_type=EdgeType.DEPENDS_ON))

    # Calculate blast radius if order_db crashes
    impact = graph.calculate_blast_radius("order_db")

    assert impact["root_node_id"] == "order_db"
    # Dependent nodes affected: order_svc, gateway, frontend, mobile
    assert impact["total_affected_count"] == 4
    assert impact["blast_radius_score"] > 5.0
    affected_ids = [n["id"] for n in impact["affected_nodes"]]
    assert "order_svc" in affected_ids
    assert "gateway" in affected_ids
    assert "frontend" in affected_ids


def test_graph_health_summary():
    graph = EnvironmentStateGraph()
    n1 = WorldNode(id="n1", name="Worker 1", node_type=NodeType.SERVICE, status=NodeStatus.HEALTHY)
    n2 = WorldNode(id="n2", name="Worker 2", node_type=NodeType.SERVICE, status=NodeStatus.DEGRADED)
    n3 = WorldNode(id="n3", name="Worker 3", node_type=NodeType.SERVICE, status=NodeStatus.CRITICAL)

    graph.add_node(n1)
    graph.add_node(n2)
    graph.add_node(n3)

    summary = graph.get_health_summary()
    assert summary["total_nodes"] == 3
    assert summary["health_percentage"] == round(1.0 / 3.0 * 100.0, 1)
    assert summary["is_system_healthy"] is False
    assert summary["status_distribution"][NodeStatus.CRITICAL.value] == 1
