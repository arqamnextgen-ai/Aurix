"""Organizational Knowledge Graph & Semantic Intelligence Index for AURIX.

Maintains unified enterprise intelligence across internal documentation,
SOPs, architecture decisions, codebases, and departmental dependencies,
complete with relational graph traversal, token indexing, and role-based access control.
"""

from collections import deque
from enum import Enum
import math
import re
import time
import uuid
from typing import Any, Dict, List, Optional, Set
from pydantic import BaseModel, Field


class NodeType(str, Enum):
    """Classification of knowledge entities within the organization."""
    DEPARTMENT = "DEPARTMENT"
    SERVICE = "SERVICE"
    CODEBASE = "CODEBASE"
    DOCUMENT = "DOCUMENT"
    SOP = "SOP"
    DECISION_RECORD = "DECISION_RECORD"
    SKILL = "SKILL"
    EXPERT = "EXPERT"


class EdgeType(str, Enum):
    """Relational links between enterprise knowledge entities."""
    DEPENDS_ON = "DEPENDS_ON"
    OWNED_BY = "OWNED_BY"
    DOCUMENTED_IN = "DOCUMENTED_IN"
    IMPLEMENTS = "IMPLEMENTS"
    AUTHORED_BY = "AUTHORED_BY"
    SUPERSEDES = "SUPERSEDES"
    INVALIDATED_BY = "INVALIDATED_BY"
    VERIFIED_BY = "VERIFIED_BY"


class AccessLevel(str, Enum):
    """Role-based authorization boundary for knowledge retrieval."""
    PUBLIC = "PUBLIC"              # Unrestricted within organization
    INTERNAL = "INTERNAL"          # Authenticated employees/agents
    RESTRICTED = "RESTRICTED"      # Department members or designated leads only
    CONFIDENTIAL = "CONFIDENTIAL"  # Executive Brain / VP level only


class KnowledgeNode(BaseModel):
    """An entity within the organizational knowledge repository."""
    node_id: str
    node_type: NodeType
    title: str
    content: str
    department_id: Optional[str] = None
    access_level: AccessLevel = AccessLevel.INTERNAL
    tags: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: float = Field(default_factory=time.time)
    updated_at: float = Field(default_factory=time.time)
    last_verified_at: float = Field(default_factory=time.time)
    ttl_seconds: Optional[float] = None
    staleness_score: float = 0.0
    is_stale: bool = False

    def to_dict(self) -> Dict[str, Any]:
        return {
            "node_id": self.node_id,
            "node_type": self.node_type.value,
            "title": self.title,
            "content": self.content,
            "department_id": self.department_id,
            "access_level": self.access_level.value,
            "tags": self.tags,
            "metadata": self.metadata,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "last_verified_at": self.last_verified_at,
            "ttl_seconds": self.ttl_seconds,
            "staleness_score": self.staleness_score,
            "is_stale": self.is_stale,
        }


class KnowledgeEdge(BaseModel):
    """A directed semantic relationship between two knowledge nodes."""
    edge_id: str
    source_id: str
    target_id: str
    edge_type: EdgeType
    properties: Dict[str, Any] = Field(default_factory=dict)
    created_at: float = Field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "edge_id": self.edge_id,
            "source_id": self.source_id,
            "target_id": self.target_id,
            "edge_type": self.edge_type.value,
            "properties": self.properties,
            "created_at": self.created_at,
        }


class OrganizationKnowledgeGraph:
    """Graph database and semantic search index for enterprise intelligence."""

    def __init__(self) -> None:
        self.nodes: Dict[str, KnowledgeNode] = {}
        self.outgoing_edges: Dict[str, List[KnowledgeEdge]] = {}
        self.incoming_edges: Dict[str, List[KnowledgeEdge]] = {}
        # Inverted index: token -> set of node_ids
        self.inverted_index: Dict[str, Set[str]] = {}

    def _tokenize(self, text: str) -> List[str]:
        """Extracts normalized lowercase tokens from text."""
        return [w.lower() for w in re.findall(r"[a-zA-Z0-9_\-\.]+", text) if len(w) > 1]

    def _index_node_text(self, node: KnowledgeNode) -> None:
        """Indexes node title, content, and tags into the inverted search index."""
        tokens = set(self._tokenize(f"{node.title} {node.content} {' '.join(node.tags)}"))
        for token in tokens:
            if token not in self.inverted_index:
                self.inverted_index[token] = set()
            self.inverted_index[token].add(node.node_id)

    def _deindex_node(self, node_id: str) -> None:
        """Removes a node from inverted index occurrences."""
        for token_set in self.inverted_index.values():
            token_set.discard(node_id)

    def add_node(self, node: KnowledgeNode) -> KnowledgeNode:
        """Adds a knowledge entity to the graph and indexes its content."""
        self.nodes[node.node_id] = node
        if node.node_id not in self.outgoing_edges:
            self.outgoing_edges[node.node_id] = []
        if node.node_id not in self.incoming_edges:
            self.incoming_edges[node.node_id] = []
        self._index_node_text(node)
        return node

    def get_node(self, node_id: str) -> Optional[KnowledgeNode]:
        """Retrieves a node by ID."""
        return self.nodes.get(node_id)

    def update_node(
        self,
        node_id: str,
        title: Optional[str] = None,
        content: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
        updated_at: Optional[float] = None,
    ) -> KnowledgeNode:
        """Updates an existing node and refreshes its text index."""
        if node_id not in self.nodes:
            raise KeyError(f"Node '{node_id}' does not exist.")
        node = self.nodes[node_id]
        self._deindex_node(node_id)

        if title is not None:
            node.title = title
        if content is not None:
            node.content = content
        if metadata is not None:
            node.metadata.update(metadata)
        node.updated_at = updated_at or time.time()

        self._index_node_text(node)
        return node

    def add_edge(
        self,
        source_id: str,
        target_id: str,
        edge_type: EdgeType,
        properties: Optional[Dict[str, Any]] = None,
        edge_id: Optional[str] = None,
    ) -> KnowledgeEdge:
        """Connects two nodes with a typed relationship."""
        if source_id not in self.nodes:
            raise KeyError(f"Source node '{source_id}' does not exist.")
        if target_id not in self.nodes:
            raise KeyError(f"Target node '{target_id}' does not exist.")

        eid = edge_id or f"edge-{uuid.uuid4().hex[:8]}"
        edge = KnowledgeEdge(
            edge_id=eid,
            source_id=source_id,
            target_id=target_id,
            edge_type=edge_type,
            properties=properties or {},
        )
        self.outgoing_edges[source_id].append(edge)
        self.incoming_edges[target_id].append(edge)
        return edge

    def remove_edge(self, edge_id: str) -> bool:
        """Removes an edge by ID."""
        removed = False
        for edges in self.outgoing_edges.values():
            for e in list(edges):
                if e.edge_id == edge_id:
                    edges.remove(e)
                    removed = True
        for edges in self.incoming_edges.values():
            for e in list(edges):
                if e.edge_id == edge_id:
                    edges.remove(e)
                    removed = True
        return removed

    def get_outgoing_edges(self, node_id: str, edge_type: Optional[EdgeType] = None) -> List[KnowledgeEdge]:
        """Returns outgoing edges from the node, optionally filtered by EdgeType."""
        edges = self.outgoing_edges.get(node_id, [])
        if edge_type:
            return [e for e in edges if e.edge_type == edge_type]
        return list(edges)

    def get_incoming_edges(self, node_id: str, edge_type: Optional[EdgeType] = None) -> List[KnowledgeEdge]:
        """Returns incoming edges to the node, optionally filtered by EdgeType."""
        edges = self.incoming_edges.get(node_id, [])
        if edge_type:
            return [e for e in edges if e.edge_type == edge_type]
        return list(edges)

    def get_neighbors(
        self,
        node_id: str,
        edge_type: Optional[EdgeType] = None,
        direction: str = "outgoing",
    ) -> List[KnowledgeNode]:
        """Finds neighbor nodes along specified edge relations."""
        neighbor_ids: Set[str] = set()
        if direction in ["outgoing", "both"]:
            for e in self.get_outgoing_edges(node_id, edge_type):
                neighbor_ids.add(e.target_id)
        if direction in ["incoming", "both"]:
            for e in self.get_incoming_edges(node_id, edge_type):
                neighbor_ids.add(e.source_id)

        return [self.nodes[nid] for nid in neighbor_ids if nid in self.nodes]

    def find_path(self, source_id: str, target_id: str) -> Optional[List[str]]:
        """Breadth-first search finding the shortest relational path between two nodes."""
        if source_id not in self.nodes or target_id not in self.nodes:
            return None
        if source_id == target_id:
            return [source_id]

        visited: Set[str] = {source_id}
        queue: deque = deque([[source_id]])

        while queue:
            path = queue.popleft()
            curr = path[-1]
            if curr == target_id:
                return path

            for edge in self.outgoing_edges.get(curr, []):
                nxt = edge.target_id
                if nxt not in visited:
                    visited.add(nxt)
                    queue.append(path + [nxt])

        return None

    def get_blast_radius(self, node_id: str, max_depth: int = 3) -> Dict[str, Any]:
        """Calculates upstream impact blast radius (all nodes depending on this entity)."""
        if node_id not in self.nodes:
            return {"affected_nodes": [], "depth": 0}

        affected: Dict[str, int] = {}
        queue: deque = deque([(node_id, 0)])
        visited: Set[str] = {node_id}

        while queue:
            curr_id, depth = queue.popleft()
            if depth >= max_depth:
                continue

            # Check incoming DEPENDS_ON or DOCUMENTED_IN edges
            for edge in self.incoming_edges.get(curr_id, []):
                if edge.edge_type in [EdgeType.DEPENDS_ON, EdgeType.DOCUMENTED_IN, EdgeType.IMPLEMENTS]:
                    dep_id = edge.source_id
                    if dep_id not in visited:
                        visited.add(dep_id)
                        affected[dep_id] = depth + 1
                        queue.append((dep_id, depth + 1))

        return {
            "root_node": node_id,
            "total_affected": len(affected),
            "affected_nodes": [
                {
                    "node_id": nid,
                    "title": self.nodes[nid].title,
                    "type": self.nodes[nid].node_type.value,
                    "distance": dist,
                }
                for nid, dist in affected.items() if nid in self.nodes
            ],
        }

    def _check_access(
        self,
        node: KnowledgeNode,
        caller_department: Optional[str] = None,
        caller_role: Optional[str] = None,
    ) -> bool:
        """Enforces role-based access control (RBAC) rules."""
        level = node.access_level
        if level == AccessLevel.PUBLIC:
            return True

        if level == AccessLevel.INTERNAL:
            # Internal documents accessible to any valid department or agent
            return True

        # Elevated roles have organization-wide visibility
        executive_roles = {"VP_HEAD", "EXECUTIVE", "ADMIN", "DIRECTOR"}
        if caller_role and caller_role.upper() in executive_roles:
            return True

        if level == AccessLevel.RESTRICTED:
            # Accessible if caller belongs to the owning department
            if caller_department and node.department_id and caller_department == node.department_id:
                return True
            return False

        if level == AccessLevel.CONFIDENTIAL:
            # Strict confidential: requires lead in the same department or executive
            if (
                caller_department
                and node.department_id
                and caller_department == node.department_id
                and caller_role
                and caller_role.upper() in {"TECH_LEAD", "VP_HEAD"}
            ):
                return True
            return False

        return False

    def query_semantic(
        self,
        query_text: str,
        department_id: Optional[str] = None,
        user_role: Optional[str] = None,
        min_score: float = 0.05,
        limit: int = 10,
    ) -> List[Dict[str, Any]]:
        """Searches indexed knowledge with token relevance, tag weighting, staleness decay, and RBAC."""
        query_tokens = self._tokenize(query_text)
        if not query_tokens:
            return []

        matched_scores: Dict[str, float] = {}
        matched_highlights: Dict[str, List[str]] = {}

        total_nodes = len(self.nodes)
        for token in query_tokens:
            posting = self.inverted_index.get(token, set())
            if not posting:
                continue

            idf = math.log(1.0 + (total_nodes / (len(posting) + 1)))

            for nid in posting:
                node = self.nodes.get(nid)
                if not node:
                    continue

                # RBAC gate
                if not self._check_access(node, department_id, user_role):
                    continue

                # Compute term frequency in title + content + tags
                title_tokens = self._tokenize(node.title)
                content_tokens = self._tokenize(node.content)
                tag_tokens = [t.lower() for t in node.tags]

                tf_title = title_tokens.count(token) * 3.0  # title weight boost
                tf_tag = 2.0 if token in tag_tokens else 0.0
                tf_content = content_tokens.count(token)

                token_score = (tf_title + tf_tag + tf_content) * idf
                matched_scores[nid] = matched_scores.get(nid, 0.0) + token_score

                if nid not in matched_highlights:
                    matched_highlights[nid] = []
                matched_highlights[nid].append(token)

        # Normalize and apply staleness penalty
        results = []
        for nid, raw_score in matched_scores.items():
            node = self.nodes[nid]
            # Staleness degradation: stale or expired items drop in rank
            staleness_penalty = 1.0 - (0.4 * node.staleness_score)
            final_score = round(raw_score * staleness_penalty, 4)

            if final_score >= min_score:
                results.append({
                    "node": node.to_dict(),
                    "score": final_score,
                    "matched_tokens": list(set(matched_highlights.get(nid, []))),
                    "staleness_status": "STALE" if node.is_stale else "FRESH",
                })

        results.sort(key=lambda r: r["score"], reverse=True)
        return results[:limit]

    def export_lineage(self, node_id: str) -> Dict[str, Any]:
        """Exports the upstream dependencies and downstream consumers of a knowledge node."""
        if node_id not in self.nodes:
            return {}

        node = self.nodes[node_id]
        upstream = [
            {"target": e.target_id, "relation": e.edge_type.value}
            for e in self.get_outgoing_edges(node_id)
        ]
        downstream = [
            {"source": e.source_id, "relation": e.edge_type.value}
            for e in self.get_incoming_edges(node_id)
        ]

        return {
            "node_id": node.node_id,
            "title": node.title,
            "type": node.node_type.value,
            "upstream_dependencies": upstream,
            "downstream_consumers": downstream,
        }
