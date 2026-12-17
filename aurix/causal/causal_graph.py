"""Causal Reasoning Graph for Root-Cause Analysis and Failure Isolation.

Builds directed causal graphs of system events, code changes, configuration mutations,
and operational telemetry to isolate the true root causes of incidents.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional, Set
import uuid


class CausalNodeType(str, Enum):
    """Categorization of entities and events in the causal network."""
    CODE_COMMIT = "CODE_COMMIT"
    CONFIG_MUTATION = "CONFIG_MUTATION"
    DEPENDENCY_UPGRADE = "DEPENDENCY_UPGRADE"
    TRAFFIC_SURGE = "TRAFFIC_SURGE"
    RESOURCE_SATURATION = "RESOURCE_SATURATION"
    DATABASE_LOCK = "DATABASE_LOCK"
    SERVICE_LATENCY_SPIKE = "SERVICE_LATENCY_SPIKE"
    ERROR_BURST = "ERROR_BURST"
    OUTAGE = "OUTAGE"


class CausalEdgeType(str, Enum):
    """Nature of causal relation between two nodes."""
    DIRECT_CAUSE = "DIRECT_CAUSE"
    PROPAGATES_TO = "PROPAGATES_TO"
    CORRELATED_WITH = "CORRELATED_WITH"
    TRIGGERED_BY = "TRIGGERED_BY"
    INHIBITED_BY = "INHIBITED_BY"


@dataclass
class CausalNode:
    """A node representing a state change, event, or observable symptom."""
    node_id: str
    label: str
    node_type: CausalNodeType
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    metadata: Dict[str, Any] = field(default_factory=dict)
    observed_severity: float = 1.0  # 1.0 to 10.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "node_id": self.node_id,
            "label": self.label,
            "node_type": self.node_type.value,
            "timestamp": self.timestamp,
            "metadata": self.metadata,
            "observed_severity": round(self.observed_severity, 2),
        }


@dataclass
class CausalEdge:
    """A directed causal link connecting a cause to an effect."""
    source_id: str
    target_id: str
    edge_type: CausalEdgeType
    causal_strength: float = 0.85  # 0.0 to 1.0
    lag_seconds: float = 0.0
    confidence: float = 0.90       # 0.0 to 1.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "source_id": self.source_id,
            "target_id": self.target_id,
            "edge_type": self.edge_type.value,
            "causal_strength": round(self.causal_strength, 3),
            "lag_seconds": round(self.lag_seconds, 2),
            "confidence": round(self.confidence, 3),
        }


@dataclass
class RootCauseReport:
    """Diagnostic isolation report identifying the origin of an observed failure."""
    report_id: str
    target_symptom_node_id: str
    root_cause_node_id: str
    root_cause_label: str
    causal_chain_path: List[str]
    root_cause_confidence: float
    total_impacted_nodes: int
    recommended_mitigation: str
    analyzed_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "report_id": self.report_id,
            "target_symptom_node_id": self.target_symptom_node_id,
            "root_cause_node_id": self.root_cause_node_id,
            "root_cause_label": self.root_cause_label,
            "causal_chain_path": self.causal_chain_path,
            "root_cause_confidence": round(self.root_cause_confidence, 3),
            "total_impacted_nodes": self.total_impacted_nodes,
            "recommended_mitigation": self.recommended_mitigation,
            "analyzed_at": self.analyzed_at,
        }


class CausalReasoningGraph:
    """Directed Acyclic Causal Graph representing system telemetry dependencies and root-cause paths."""

    def __init__(self):
        self._nodes: Dict[str, CausalNode] = {}
        self._edges: List[CausalEdge] = []
        # Adjacency maps
        self._forward_adj: Dict[str, List[CausalEdge]] = {}  # cause -> effects
        self._backward_adj: Dict[str, List[CausalEdge]] = {} # effect -> causes

    def add_node(
        self,
        node_id: str,
        label: str,
        node_type: CausalNodeType,
        observed_severity: float = 1.0,
        metadata: Optional[Dict[str, Any]] = None,
        timestamp: Optional[str] = None,
    ) -> CausalNode:
        """Adds a node to the causal graph."""
        node = CausalNode(
            node_id=node_id,
            label=label,
            node_type=node_type,
            observed_severity=observed_severity,
            metadata=metadata or {},
            timestamp=timestamp or datetime.now(timezone.utc).isoformat(),
        )
        self._nodes[node_id] = node
        if node_id not in self._forward_adj:
            self._forward_adj[node_id] = []
        if node_id not in self._backward_adj:
            self._backward_adj[node_id] = []
        return node

    def add_edge(
        self,
        source_id: str,
        target_id: str,
        edge_type: CausalEdgeType = CausalEdgeType.DIRECT_CAUSE,
        causal_strength: float = 0.85,
        lag_seconds: float = 0.0,
        confidence: float = 0.90,
    ) -> CausalEdge:
        """Connects a cause (source) to an effect (target)."""
        if source_id not in self._nodes:
            raise KeyError(f"Source node not found in causal graph: {source_id}")
        if target_id not in self._nodes:
            raise KeyError(f"Target node not found in causal graph: {target_id}")

        edge = CausalEdge(
            source_id=source_id,
            target_id=target_id,
            edge_type=edge_type,
            causal_strength=causal_strength,
            lag_seconds=lag_seconds,
            confidence=confidence,
        )
        self._edges.append(edge)
        self._forward_adj.setdefault(source_id, []).append(edge)
        self._backward_adj.setdefault(target_id, []).append(edge)
        return edge

    def get_node(self, node_id: str) -> Optional[CausalNode]:
        """Retrieves a node by ID."""
        return self._nodes.get(node_id)

    def infer_root_cause(self, symptom_node_id: str) -> RootCauseReport:
        """Backtracks from an observed symptom along causal edges to identify the primary root cause."""
        if symptom_node_id not in self._nodes:
            raise KeyError(f"Symptom node not found: {symptom_node_id}")

        visited: Set[str] = set()
        best_path: List[str] = [symptom_node_id]
        best_root: str = symptom_node_id
        best_score: float = 0.0

        def dfs_backtrack(current_id: str, current_path: List[str], accumulated_strength: float):
            nonlocal best_root, best_path, best_score

            in_edges = self._backward_adj.get(current_id, [])
            if not in_edges:
                # Reached a source node (no incoming causal parents)
                score = accumulated_strength * self._nodes[current_id].observed_severity
                if score >= best_score:
                    best_score = score
                    best_root = current_id
                    best_path = list(reversed(current_path))
                return

            for edge in in_edges:
                parent_id = edge.source_id
                if parent_id not in visited:
                    visited.add(parent_id)
                    dfs_backtrack(
                        parent_id,
                        current_path + [parent_id],
                        accumulated_strength * edge.causal_strength * edge.confidence,
                    )
                    visited.remove(parent_id)

        visited.add(symptom_node_id)
        dfs_backtrack(symptom_node_id, [symptom_node_id], 1.0)

        # Count total forward downstream impacted nodes from best root
        impacted = self._get_downstream_impacted(best_root)
        root_node = self._nodes[best_root]

        # Generate contextual mitigation based on root node type
        mitigation = self._generate_mitigation(root_node)

        confidence = min(0.99, max(0.50, best_score if best_score > 0 else 0.75))

        return RootCauseReport(
            report_id=f"rc-{uuid.uuid4().hex[:8]}",
            target_symptom_node_id=symptom_node_id,
            root_cause_node_id=best_root,
            root_cause_label=root_node.label,
            causal_chain_path=best_path,
            root_cause_confidence=confidence,
            total_impacted_nodes=len(impacted),
            recommended_mitigation=mitigation,
        )

    def _get_downstream_impacted(self, source_id: str) -> Set[str]:
        """Finds all nodes reachable downstream from a root cause."""
        impacted: Set[str] = set()
        queue = [source_id]

        while queue:
            curr = queue.pop(0)
            for edge in self._forward_adj.get(curr, []):
                if edge.target_id not in impacted:
                    impacted.add(edge.target_id)
                    queue.append(edge.target_id)

        return impacted

    def _generate_mitigation(self, node: CausalNode) -> str:
        """Generates tailored mitigation instructions for the identified root cause."""
        ntype = node.node_type
        if ntype == CausalNodeType.CODE_COMMIT:
            commit_id = node.metadata.get("commit_hash", "HEAD~1")
            return f"Revert git commit '{commit_id}' and re-run regression test suite."
        elif ntype == CausalNodeType.CONFIG_MUTATION:
            key = node.metadata.get("config_key", "param")
            return f"Roll back configuration setting '{key}' to previous golden snapshot."
        elif ntype == CausalNodeType.TRAFFIC_SURGE:
            return "Enable edge token bucket rate limiting and scale ingress pods by 2x."
        elif ntype == CausalNodeType.DATABASE_LOCK:
            return "Kill long-running transactional lock query and tune connection pool timeout."
        elif ntype == CausalNodeType.DEPENDENCY_UPGRADE:
            pkg = node.metadata.get("package", "dependency")
            return f"Pin dependency '{pkg}' to previous stable major version."
        else:
            return f"Isolate subsystem '{node.label}' and execute containment remediation."

    def simulate_intervention(
        self,
        node_id: str,
        suppress_cause: bool = True,
    ) -> Dict[str, Any]:
        """Simulates Pearl's do-operator intervention: what happens to downstream symptoms if node is neutralized."""
        if node_id not in self._nodes:
            raise KeyError(f"Node not found: {node_id}")

        impacted = self._get_downstream_impacted(node_id)
        relieved_nodes = [self._nodes[nid].label for nid in impacted]

        return {
            "intervention_node": node_id,
            "intervention_label": self._nodes[node_id].label,
            "suppressed": suppress_cause,
            "relieved_downstream_count": len(relieved_nodes),
            "relieved_symptoms": relieved_nodes,
            "estimated_recovery_speed_pct": 85.0 if len(impacted) > 0 else 0.0,
        }

    def to_dict(self) -> Dict[str, Any]:
        """Returns serialized graph representation."""
        return {
            "nodes_count": len(self._nodes),
            "edges_count": len(self._edges),
            "nodes": [n.to_dict() for n in self._nodes.values()],
            "edges": [e.to_dict() for e in self._edges],
        }
