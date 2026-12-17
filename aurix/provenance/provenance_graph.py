"""Knowledge Provenance Graph & Cryptographic Merkle Lineage Engine.

Implements W3C PROV-compliant cryptographic data lineage tracking across model inferences,
tool executions, external citations, and human prompts to guarantee tamper-proof auditability.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
import hashlib
import json
from typing import Any, Dict, List, Optional, Set
import uuid


class ProvenanceNodeType(str, Enum):
    """Categorization of entities and actions in the provenance graph."""
    RAW_INPUT = "RAW_INPUT"
    MODEL_INFERENCE = "MODEL_INFERENCE"
    TOOL_EXECUTION = "TOOL_EXECUTION"
    EXTERNAL_CITATION = "EXTERNAL_CITATION"
    SYNTHESIS_STEP = "SYNTHESIS_STEP"
    HUMAN_FEEDBACK = "HUMAN_FEEDBACK"
    FINAL_ARTIFACT = "FINAL_ARTIFACT"


class ProvenanceEdgeType(str, Enum):
    """Lineage relation between provenance entities."""
    DERIVED_FROM = "DERIVED_FROM"
    GENERATED_BY = "GENERATED_BY"
    CITED_BY = "CITED_BY"
    TRANSFORMED_BY = "TRANSFORMED_BY"
    VALIDATED_BY = "VALIDATED_BY"


@dataclass
class ProvenanceNode:
    """An immutable node in the cryptographic provenance Merkle-DAG."""
    node_id: str
    node_type: ProvenanceNodeType
    content_payload: str
    content_hash: str
    parent_hashes: List[str] = field(default_factory=list)
    creator_id: str = "aurix-kernel"
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    metadata: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def create(
        cls,
        node_type: ProvenanceNodeType,
        content_payload: str,
        parent_hashes: Optional[List[str]] = None,
        creator_id: str = "aurix-kernel",
        metadata: Optional[Dict[str, Any]] = None,
        node_id: Optional[str] = None,
    ) -> "ProvenanceNode":
        parents = parent_hashes or []
        # Cryptographic SHA-256 Merkle content hash: combines payload + parent hashes
        hasher = hashlib.sha256()
        hasher.update(content_payload.encode("utf-8"))
        for ph in sorted(parents):
            hasher.update(ph.encode("utf-8"))
        chash = hasher.hexdigest()

        nid = node_id or f"prov-{uuid.uuid4().hex[:8]}"
        return cls(
            node_id=nid,
            node_type=node_type,
            content_payload=content_payload,
            content_hash=chash,
            parent_hashes=parents,
            creator_id=creator_id,
            metadata=metadata or {},
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "node_id": self.node_id,
            "node_type": self.node_type.value,
            "content_hash": self.content_hash,
            "parent_hashes": self.parent_hashes,
            "creator_id": self.creator_id,
            "timestamp": self.timestamp,
            "metadata": self.metadata,
            "payload_snippet": (self.content_payload[:80] + "...") if len(self.content_payload) > 80 else self.content_payload,
        }


@dataclass
class ProvenanceEdge:
    """Directed relationship linking downstream output to upstream provenance sources."""
    source_id: str
    target_id: str
    edge_type: ProvenanceEdgeType
    weight: float = 1.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "source_id": self.source_id,
            "target_id": self.target_id,
            "edge_type": self.edge_type.value,
            "weight": self.weight,
        }


@dataclass
class LineageTrace:
    """Complete historical lineage audit path leading to a target artifact."""
    target_node_id: str
    target_hash: str
    lineage_nodes: List[Dict[str, Any]]
    origin_sources: List[str]
    total_transformations: int
    chain_tamper_free: bool
    traced_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    @property
    def lineage_depth(self) -> int:
        return len(self.lineage_nodes)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "target_node_id": self.target_node_id,
            "target_hash": self.target_hash,
            "lineage_depth": len(self.lineage_nodes),
            "origin_sources": self.origin_sources,
            "total_transformations": self.total_transformations,
            "chain_tamper_free": self.chain_tamper_free,
            "traced_at": self.traced_at,
        }


class KnowledgeProvenanceGraph:
    """Manages the Merkle-DAG lineage structure and verifies data integrity."""

    def __init__(self):
        self._nodes: Dict[str, ProvenanceNode] = {}
        self._by_hash: Dict[str, ProvenanceNode] = {}
        self._edges: List[ProvenanceEdge] = []
        self._backward_adj: Dict[str, List[ProvenanceEdge]] = {}

    def add_node(
        self,
        node_type: ProvenanceNodeType,
        content_payload: str,
        parent_hashes: Optional[List[str]] = None,
        creator_id: str = "aurix-kernel",
        metadata: Optional[Dict[str, Any]] = None,
        node_id: Optional[str] = None,
    ) -> ProvenanceNode:
        """Registers a new cryptographic provenance node in the DAG."""
        node = ProvenanceNode.create(
            node_type=node_type,
            content_payload=content_payload,
            parent_hashes=parent_hashes,
            creator_id=creator_id,
            metadata=metadata,
            node_id=node_id,
        )
        self._nodes[node.node_id] = node
        self._by_hash[node.content_hash] = node
        self._backward_adj.setdefault(node.node_id, [])

        # Automatically link edges to parent nodes if they exist in graph
        for ph in node.parent_hashes:
            parent_node = self._by_hash.get(ph)
            if parent_node:
                self.link_edge(
                    source_id=node.node_id,
                    target_id=parent_node.node_id,
                    edge_type=ProvenanceEdgeType.DERIVED_FROM,
                )

        return node

    def link_edge(
        self,
        source_id: str,
        target_id: str,
        edge_type: ProvenanceEdgeType = ProvenanceEdgeType.DERIVED_FROM,
    ) -> ProvenanceEdge:
        """Explicitly links a downstream node to an upstream source."""
        if source_id not in self._nodes:
            raise KeyError(f"Source node not found: {source_id}")
        if target_id not in self._nodes:
            raise KeyError(f"Target node not found: {target_id}")

        edge = ProvenanceEdge(source_id=source_id, target_id=target_id, edge_type=edge_type)
        self._edges.append(edge)
        self._backward_adj.setdefault(source_id, []).append(edge)
        return edge

    def get_node(self, identifier: str) -> Optional[ProvenanceNode]:
        """Resolves node by ID or content hash."""
        return self._nodes.get(identifier) or self._by_hash.get(identifier)

    def verify_node_integrity(self, node_id: str) -> bool:
        """Validates that a node's hash matches its content and parents (detects tampering)."""
        node = self._nodes.get(node_id)
        if not node:
            return False

        hasher = hashlib.sha256()
        hasher.update(node.content_payload.encode("utf-8"))
        for ph in sorted(node.parent_hashes):
            hasher.update(ph.encode("utf-8"))
        expected_hash = hasher.hexdigest()

        return expected_hash == node.content_hash

    def verify_graph_integrity(self) -> Dict[str, Any]:
        """Audits the entire Merkle-DAG for hash corruption or tampering."""
        corrupted_nodes = []
        for nid in self._nodes:
            if not self.verify_node_integrity(nid):
                corrupted_nodes.append(nid)

        return {
            "total_nodes_audited": len(self._nodes),
            "tamper_free": len(corrupted_nodes) == 0,
            "corrupted_nodes": corrupted_nodes,
        }

    def trace_lineage(self, target_node_id: str) -> LineageTrace:
        """Backtracks the complete lineage DAG from an output to its root sources."""
        if target_node_id not in self._nodes:
            raise KeyError(f"Target node not found: {target_node_id}")

        visited: Set[str] = set()
        lineage_records: List[Dict[str, Any]] = []
        origin_sources: List[str] = []
        queue = [target_node_id]
        tamper_free = True

        while queue:
            curr_id = queue.pop(0)
            if curr_id in visited:
                continue
            visited.add(curr_id)

            node = self._nodes[curr_id]
            if not self.verify_node_integrity(curr_id):
                tamper_free = False

            lineage_records.append(node.to_dict())

            edges = self._backward_adj.get(curr_id, [])
            if not edges:
                # Root source node
                origin_sources.append(f"[{node.node_type.value}] {node.creator_id}: {node.content_hash[:12]}")
            else:
                for e in edges:
                    if e.target_id not in visited:
                        queue.append(e.target_id)

        target = self._nodes[target_node_id]
        return LineageTrace(
            target_node_id=target_node_id,
            target_hash=target.content_hash,
            lineage_nodes=lineage_records,
            origin_sources=origin_sources,
            total_transformations=max(0, len(lineage_records) - 1),
            chain_tamper_free=tamper_free,
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "total_nodes": len(self._nodes),
            "total_edges": len(self._edges),
            "nodes": [n.to_dict() for n in self._nodes.values()],
            "edges": [e.to_dict() for e in self._edges],
        }
