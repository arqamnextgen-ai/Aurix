"""Knowledge Expiration Engine for AURIX.

Automated staleness detector monitoring organizational intelligence against
temporal TTL policies, upstream code/service drift, and breaking change events,
triggering automated re-verification requests to maintain enterprise accuracy.
"""

from enum import Enum
import time
import uuid
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

from aurix.organization.knowledge_graph import (
    OrganizationKnowledgeGraph,
    KnowledgeNode,
    NodeType,
    EdgeType,
)


class StalenessStatus(str, Enum):
    """Lifecycle staleness classification for knowledge entries."""
    FRESH = "FRESH"
    AGING = "AGING"
    STALE = "STALE"
    EXPIRED = "EXPIRED"
    PENDING_REVERIFICATION = "PENDING_REVERIFICATION"


class ExpirationPolicy(BaseModel):
    """Governing configuration for knowledge TTL and verification cycles."""
    default_ttl_seconds: float = 86400 * 30.0  # 30 days
    type_ttls: Dict[str, float] = Field(
        default_factory=lambda: {
            NodeType.SOP.value: 86400 * 14.0,              # 14 days
            NodeType.CODEBASE.value: 86400 * 7.0,          # 7 days
            NodeType.DOCUMENT.value: 86400 * 30.0,         # 30 days
            NodeType.DECISION_RECORD.value: 86400 * 90.0,  # 90 days
            NodeType.SKILL.value: 86400 * 21.0,            # 21 days
        }
    )
    staleness_threshold: float = 0.60
    aging_threshold: float = 0.30
    auto_trigger_reverification: bool = True


class ReverificationRequest(BaseModel):
    """Work order dispatched to an agent or department to validate stale knowledge."""
    request_id: str
    node_id: str
    node_title: str
    reason: str
    assigned_department: str = "dept-qa"
    priority: str = "NORMAL"
    staleness_score: float = 0.0
    created_at: float = Field(default_factory=time.time)
    status: str = "SCHEDULED"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "request_id": self.request_id,
            "node_id": self.node_id,
            "node_title": self.node_title,
            "reason": self.reason,
            "assigned_department": self.assigned_department,
            "priority": self.priority,
            "staleness_score": self.staleness_score,
            "created_at": self.created_at,
            "status": self.status,
        }


class KnowledgeExpirationEngine:
    """Detects, tracks, and remediates stale knowledge across the organization."""

    def __init__(
        self,
        graph: OrganizationKnowledgeGraph,
        policy: Optional[ExpirationPolicy] = None,
    ) -> None:
        self.graph = graph
        self.policy = policy or ExpirationPolicy()
        self.reverification_queue: Dict[str, ReverificationRequest] = {}

    def get_effective_ttl(self, node: KnowledgeNode) -> float:
        """Determines effective TTL for a node based on explicit override or policy."""
        if node.ttl_seconds is not None and node.ttl_seconds > 0:
            return node.ttl_seconds
        type_key = node.node_type.value
        return self.policy.type_ttls.get(type_key, self.policy.default_ttl_seconds)

    def evaluate_node_staleness(
        self,
        node_id: str,
        current_time: Optional[float] = None,
    ) -> Dict[str, Any]:
        """Calculates staleness score incorporating temporal decay, upstream drift, and invalidations."""
        node = self.graph.get_node(node_id)
        if not node:
            raise KeyError(f"Node '{node_id}' not found in knowledge graph.")

        now = current_time if current_time is not None else time.time()
        effective_ttl = self.get_effective_ttl(node)
        elapsed_since_verify = max(0.0, now - node.last_verified_at)

        # 1. Base temporal decay [0.0 to 1.0]
        temporal_ratio = elapsed_since_verify / effective_ttl if effective_ttl > 0 else 1.0
        temporal_score = min(1.0, temporal_ratio)

        # 2. Structural upstream dependency drift:
        # If an upstream dependency (codebase, service) was modified AFTER this doc was verified
        drift_penalty = 0.0
        drift_reasons = []
        for edge in self.graph.get_outgoing_edges(node_id, EdgeType.DEPENDS_ON):
            upstream_node = self.graph.get_node(edge.target_id)
            if upstream_node and upstream_node.updated_at > node.last_verified_at:
                drift_penalty = max(drift_penalty, 0.4)
                drift_reasons.append(
                    f"Upstream '{upstream_node.title}' updated at {upstream_node.updated_at} after doc verification {node.last_verified_at}"
                )

        # 3. Explicit invalidation edge check
        has_invalidation_edge = False
        for edge in self.graph.get_incoming_edges(node_id, EdgeType.INVALIDATED_BY):
            has_invalidation_edge = True
            drift_reasons.append(f"Explicitly invalidated by {edge.source_id}")

        if has_invalidation_edge:
            drift_penalty = 0.8

        # Combined staleness score
        combined_score = min(1.0, round(temporal_score + drift_penalty, 4))
        node.staleness_score = combined_score

        # Determine status
        if has_invalidation_edge or combined_score >= 1.0:
            status = StalenessStatus.EXPIRED
            node.is_stale = True
        elif combined_score >= self.policy.staleness_threshold:
            status = StalenessStatus.STALE
            node.is_stale = True
        elif combined_score >= self.policy.aging_threshold:
            status = StalenessStatus.AGING
            node.is_stale = False
        else:
            status = StalenessStatus.FRESH
            node.is_stale = False

        # Check if already in reverification queue
        for req in self.reverification_queue.values():
            if req.node_id == node_id and req.status in ["SCHEDULED", "IN_PROGRESS"]:
                status = StalenessStatus.PENDING_REVERIFICATION
                break

        return {
            "node_id": node.node_id,
            "title": node.title,
            "status": status.value,
            "staleness_score": combined_score,
            "temporal_ratio": round(temporal_ratio, 3),
            "effective_ttl_seconds": effective_ttl,
            "elapsed_since_verify_seconds": elapsed_since_verify,
            "is_stale": node.is_stale,
            "drift_reasons": drift_reasons,
        }

    def scan_all_staleness(self, current_time: Optional[float] = None) -> Dict[str, Any]:
        """Audits every node in the knowledge graph, classifying health and generating work orders."""
        now = current_time if current_time is not None else time.time()
        summary = {
            "total_nodes": len(self.graph.nodes),
            "fresh_count": 0,
            "aging_count": 0,
            "stale_count": 0,
            "expired_count": 0,
            "new_reverification_requests": 0,
            "nodes_audited": [],
        }

        for node_id in self.graph.nodes:
            eval_res = self.evaluate_node_staleness(node_id, current_time=now)
            st = eval_res["status"]

            if st == StalenessStatus.FRESH.value:
                summary["fresh_count"] += 1
            elif st == StalenessStatus.AGING.value:
                summary["aging_count"] += 1
            elif st in [StalenessStatus.STALE.value, StalenessStatus.PENDING_REVERIFICATION.value]:
                summary["stale_count"] += 1
            elif st == StalenessStatus.EXPIRED.value:
                summary["expired_count"] += 1

            # Auto-schedule reverification if stale/expired
            if (
                self.policy.auto_trigger_reverification
                and eval_res["is_stale"]
                and st != StalenessStatus.PENDING_REVERIFICATION.value
            ):
                node = self.graph.get_node(node_id)
                dept_id = (node.department_id if node else None) or "dept-qa"
                req_priority = "CRITICAL" if eval_res["staleness_score"] >= 0.9 else "HIGH"
                reason_str = " | ".join(eval_res["drift_reasons"]) if eval_res["drift_reasons"] else f"Staleness score {eval_res['staleness_score']:.2f} exceeded threshold"

                req = ReverificationRequest(
                    request_id=f"req-rev-{uuid.uuid4().hex[:8]}",
                    node_id=node_id,
                    node_title=eval_res["title"],
                    reason=reason_str,
                    assigned_department=dept_id,
                    priority=req_priority,
                    staleness_score=eval_res["staleness_score"],
                )
                self.reverification_queue[req.request_id] = req
                summary["new_reverification_requests"] += 1

            summary["nodes_audited"].append(eval_res)

        return summary

    def handle_event_invalidation(
        self,
        event_type: str,
        affected_entity_id: str,
        reason: str = "Upstream code/topology mutation",
    ) -> List[str]:
        """Cascades invalidation when a service or codebase changes to all dependent documents & SOPs."""
        if affected_entity_id not in self.graph.nodes:
            return []

        invalidated_node_ids = []
        # Find incoming DEPENDS_ON, DOCUMENTED_IN, IMPLEMENTS edges
        for edge in self.graph.get_incoming_edges(affected_entity_id):
            if edge.edge_type in [EdgeType.DEPENDS_ON, EdgeType.DOCUMENTED_IN, EdgeType.IMPLEMENTS]:
                dep_node_id = edge.source_id
                dep_node = self.graph.get_node(dep_node_id)
                if not dep_node:
                    continue

                # Add explicit INVALIDATED_BY edge
                self.graph.add_edge(
                    source_id=affected_entity_id,
                    target_id=dep_node_id,
                    edge_type=EdgeType.INVALIDATED_BY,
                    properties={"event_type": event_type, "reason": reason},
                )
                dep_node.is_stale = True
                dep_node.staleness_score = 1.0

                # Schedule critical re-verification
                req = ReverificationRequest(
                    request_id=f"req-rev-{uuid.uuid4().hex[:8]}",
                    node_id=dep_node_id,
                    node_title=dep_node.title,
                    reason=f"Event {event_type} on {affected_entity_id}: {reason}",
                    assigned_department=dep_node.department_id or "dept-qa",
                    priority="CRITICAL",
                    staleness_score=1.0,
                )
                self.reverification_queue[req.request_id] = req
                invalidated_node_ids.append(dep_node_id)

        return invalidated_node_ids

    def verify_and_refresh_node(
        self,
        node_id: str,
        verifier_id: str,
        new_content: Optional[str] = None,
        verification_timestamp: Optional[float] = None,
    ) -> KnowledgeNode:
        """Confirms knowledge accuracy, resets staleness scores, and resolves pending tickets."""
        node = self.graph.get_node(node_id)
        if not node:
            raise KeyError(f"Node '{node_id}' does not exist.")

        now = verification_timestamp if verification_timestamp is not None else time.time()
        if new_content is not None:
            self.graph.update_node(node_id, content=new_content, updated_at=now)

        node.last_verified_at = now
        node.updated_at = now
        node.staleness_score = 0.0
        node.is_stale = False

        # Remove any incoming INVALIDATED_BY edges
        inv_edges = [
            e.edge_id for e in self.graph.get_incoming_edges(node_id, EdgeType.INVALIDATED_BY)
        ]
        for eid in inv_edges:
            self.graph.remove_edge(eid)

        # Mark all pending re-verification requests for this node as VERIFIED
        for req in self.reverification_queue.values():
            if req.node_id == node_id and req.status in ["SCHEDULED", "IN_PROGRESS"]:
                req.status = "VERIFIED"

        return node
