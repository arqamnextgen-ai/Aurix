"""Global Environment State Graph for Aurix World Intelligence.

Maintains a live, queryable topology of services, repositories, databases,
deployments, and hardware nodes with dependency tracing and blast radius calculation.
"""

from collections import deque
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional, Set
import uuid


class NodeType(str, Enum):
    """Categorization of entities within the environment state graph."""
    SERVICE = "SERVICE"
    REPOSITORY = "REPOSITORY"
    DEPLOYMENT = "DEPLOYMENT"
    DATABASE = "DATABASE"
    HARDWARE_NODE = "HARDWARE_NODE"
    ALERT_MONITOR = "ALERT_MONITOR"
    CLOUD_REGION = "CLOUD_REGION"


class EdgeType(str, Enum):
    """Relationship semantics between environment nodes."""
    DEPENDS_ON = "DEPENDS_ON"
    DEPLOYED_TO = "DEPLOYED_TO"
    MONITORS = "MONITORS"
    COMMUNICATES_WITH = "COMMUNICATES_WITH"
    ROUTES_TO = "ROUTES_TO"


class NodeStatus(str, Enum):
    """Operational health status of a world node."""
    HEALTHY = "HEALTHY"
    DEGRADED = "DEGRADED"
    CRITICAL = "CRITICAL"
    UNKNOWN = "UNKNOWN"
    MAINTENANCE = "MAINTENANCE"


@dataclass
class WorldNode:
    """Represents an infrastructure entity or software component in the world graph."""
    id: str
    name: str
    node_type: NodeType
    status: NodeStatus = NodeStatus.HEALTHY
    properties: Dict[str, Any] = field(default_factory=dict)
    tags: List[str] = field(default_factory=list)
    last_updated: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        """Serializes node to dictionary format."""
        return {
            "id": self.id,
            "name": self.name,
            "node_type": self.node_type.value,
            "status": self.status.value,
            "properties": self.properties,
            "tags": self.tags,
            "last_updated": self.last_updated,
        }


@dataclass
class WorldEdge:
    """Directed connection from source entity to target entity."""
    source_id: str
    target_id: str
    edge_type: EdgeType
    properties: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Serializes edge to dictionary format."""
        return {
            "source_id": self.source_id,
            "target_id": self.target_id,
            "edge_type": self.edge_type.value,
            "properties": self.properties,
        }


class EnvironmentStateGraph:
    """Directed topology graph representing Aurix's external environment state."""

    def __init__(self, name: str = "Global World Graph"):
        self.name = name
        self._nodes: Dict[str, WorldNode] = {}
        # Adjacency lists
        # _out_edges[u] = list of edges where u is source
        self._out_edges: Dict[str, List[WorldEdge]] = {}
        # _in_edges[v] = list of edges where v is target
        self._in_edges: Dict[str, List[WorldEdge]] = {}

    def add_node(self, node: WorldNode) -> None:
        """Registers a node into the environment state graph."""
        self._nodes[node.id] = node
        if node.id not in self._out_edges:
            self._out_edges[node.id] = []
        if node.id not in self._in_edges:
            self._in_edges[node.id] = []

    def get_node(self, node_id: str) -> Optional[WorldNode]:
        """Retrieves a node by identifier."""
        return self._nodes.get(node_id)

    def update_node_status(self, node_id: str, new_status: NodeStatus) -> bool:
        """Updates the operational status of an existing node."""
        node = self._nodes.get(node_id)
        if not node:
            return False
        node.status = new_status
        node.last_updated = datetime.now(timezone.utc).isoformat()
        return True

    def add_edge(self, edge: WorldEdge) -> None:
        """Adds a directed relationship between two registered nodes."""
        if edge.source_id not in self._nodes or edge.target_id not in self._nodes:
            raise KeyError("Both source and target nodes must exist in graph before adding an edge.")

        self._out_edges.setdefault(edge.source_id, []).append(edge)
        self._in_edges.setdefault(edge.target_id, []).append(edge)

    def get_dependencies(self, node_id: str) -> List[WorldNode]:
        """Returns direct nodes that `node_id` depends on (outbound DEPENDS_ON)."""
        deps: List[WorldNode] = []
        for edge in self._out_edges.get(node_id, []):
            if edge.edge_type == EdgeType.DEPENDS_ON:
                target_node = self._nodes.get(edge.target_id)
                if target_node:
                    deps.append(target_node)
        return deps

    def get_dependents(self, node_id: str) -> List[WorldNode]:
        """Returns direct nodes that depend on `node_id` (inbound DEPENDS_ON)."""
        dependents: List[WorldNode] = []
        for edge in self._in_edges.get(node_id, []):
            if edge.edge_type == EdgeType.DEPENDS_ON:
                source_node = self._nodes.get(edge.source_id)
                if source_node:
                    dependents.append(source_node)
        return dependents

    def calculate_blast_radius(self, root_node_id: str) -> Dict[str, Any]:
        """Calculates the downstream impact and blast radius if `root_node_id` degrades/fails.

        Traverses all dependents recursively using Breadth-First Search (BFS).
        """
        root = self._nodes.get(root_node_id)
        if not root:
            return {
                "root_node_id": root_node_id,
                "error": "Node not found",
                "affected_nodes": [],
                "blast_radius_score": 0.0,
            }

        visited: Set[str] = set()
        queue = deque([root_node_id])
        affected_nodes: List[Dict[str, Any]] = []
        critical_count = 0

        while queue:
            curr_id = queue.popleft()
            if curr_id != root_node_id and curr_id not in visited:
                visited.add(curr_id)
                curr_node = self._nodes[curr_id]
                affected_nodes.append(curr_node.to_dict())
                if curr_node.node_type in [NodeType.SERVICE, NodeType.DATABASE]:
                    critical_count += 1

            # Find all nodes that depend on curr_id
            for edge in self._in_edges.get(curr_id, []):
                if edge.edge_type in [EdgeType.DEPENDS_ON, EdgeType.ROUTES_TO]:
                    dep_id = edge.source_id
                    if dep_id not in visited and dep_id not in queue:
                        queue.append(dep_id)

        # Risk score calculation: 0.0 to 10.0 based on affected count and critical services
        total_affected = len(affected_nodes)
        blast_score = min(10.0, (total_affected * 1.5) + (critical_count * 2.5))

        return {
            "root_node_id": root_node_id,
            "root_name": root.name,
            "root_status": root.status.value,
            "total_affected_count": total_affected,
            "critical_services_affected": critical_count,
            "blast_radius_score": round(blast_score, 1),
            "affected_nodes": affected_nodes,
        }

    def get_health_summary(self) -> Dict[str, Any]:
        """Aggregates overall operational health statistics across all nodes."""
        total = len(self._nodes)
        status_counts = {s.value: 0 for s in NodeStatus}

        for n in self._nodes.values():
            status_counts[n.status.value] += 1

        healthy_count = status_counts[NodeStatus.HEALTHY.value]
        health_ratio = (healthy_count / total * 100.0) if total > 0 else 100.0

        return {
            "graph_name": self.name,
            "total_nodes": total,
            "status_distribution": status_counts,
            "health_percentage": round(health_ratio, 1),
            "is_system_healthy": status_counts[NodeStatus.CRITICAL.value] == 0,
        }
