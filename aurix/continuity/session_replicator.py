"""Distributed Session Replication & Reconciliation Protocol for Milestone 33.

Synchronizes session states across multi-node topologies, tracks vector clocks,
resolves concurrent split-brain mutations via deterministic reconciliation, and
orchestrates quorum-based failover elections.
"""

from dataclasses import dataclass, field
from enum import Enum
import time
import uuid
from typing import Any, Dict, List, Optional, Set, Tuple


class NodeRole(str, Enum):
    PRIMARY_COORDINATOR = "PRIMARY_COORDINATOR"
    STANDBY_REPLICA = "STANDBY_REPLICA"
    ARBITER = "ARBITER"


@dataclass
class ReplicatedSessionRecord:
    session_id: str
    term: int
    vector_clock: Dict[str, int]
    state_payload: Dict[str, Any]
    origin_node_id: str
    timestamp: float

    def to_dict(self) -> Dict[str, Any]:
        return {
            "session_id": self.session_id,
            "term": self.term,
            "vector_clock": self.vector_clock,
            "state_payload": self.state_payload,
            "origin_node_id": self.origin_node_id,
            "timestamp": self.timestamp,
        }


@dataclass
class ReconciliationResult:
    session_id: str
    merged_term: int
    merged_vector_clock: Dict[str, int]
    merged_state: Dict[str, Any]
    conflicts_resolved_count: int
    conflict_keys: List[str]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "session_id": self.session_id,
            "merged_term": self.merged_term,
            "merged_vector_clock": self.merged_vector_clock,
            "merged_state": self.merged_state,
            "conflicts_resolved_count": self.conflicts_resolved_count,
            "conflict_keys": self.conflict_keys,
        }


class ReplicatedClusterNode:
    """Represents a member node in the distributed continuity cluster."""

    def __init__(self, node_id: str, role: NodeRole = NodeRole.STANDBY_REPLICA) -> None:
        self.node_id = node_id
        self.role = role
        self.current_term = 1
        self.vector_clock: Dict[str, int] = {node_id: 0}
        self.sessions: Dict[str, Dict[str, Any]] = {}
        self.last_heartbeat_received = time.time()
        self.is_alive = True

    def update_state(self, session_id: str, updates: Dict[str, Any]) -> ReplicatedSessionRecord:
        """Applies local state mutation and increments vector clock."""
        self.vector_clock[self.node_id] = self.vector_clock.get(self.node_id, 0) + 1
        if session_id not in self.sessions:
            self.sessions[session_id] = {}
        self.sessions[session_id].update(updates)

        return ReplicatedSessionRecord(
            session_id=session_id,
            term=self.current_term,
            vector_clock=dict(self.vector_clock),
            state_payload=dict(self.sessions[session_id]),
            origin_node_id=self.node_id,
            timestamp=time.time(),
        )


class DistributedSessionReplicator:
    """Coordinates session replication, conflict resolution, and quorum failover elections."""

    def __init__(self, cluster_id: Optional[str] = None) -> None:
        self.cluster_id = cluster_id or f"clust-{uuid.uuid4().hex[:8]}"
        self.nodes: Dict[str, ReplicatedClusterNode] = {}
        self.current_primary_id: Optional[str] = None

    def register_node(self, node_id: str, role: NodeRole = NodeRole.STANDBY_REPLICA) -> ReplicatedClusterNode:
        """Adds a node to the continuity cluster."""
        node = ReplicatedClusterNode(node_id=node_id, role=role)
        self.nodes[node_id] = node
        if role == NodeRole.PRIMARY_COORDINATOR:
            self.current_primary_id = node_id
        return node

    def replicate_mutation(
        self,
        session_id: str,
        mutations: Dict[str, Any],
        initiator_node_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Broadcasts a state mutation to cluster nodes and confirms quorum write."""
        initiator = self.nodes.get(initiator_node_id or self.current_primary_id or "")
        if not initiator:
            raise ValueError("No valid initiator or primary coordinator available.")

        record = initiator.update_state(session_id, mutations)
        acked_nodes = [initiator.node_id]

        # Replicate to standbys
        for nid, node in self.nodes.items():
            if nid != initiator.node_id and node.is_alive:
                # Merge into replica
                if session_id not in node.sessions:
                    node.sessions[session_id] = {}
                node.sessions[session_id].update(record.state_payload)
                node.vector_clock[initiator.node_id] = max(
                    node.vector_clock.get(initiator.node_id, 0),
                    record.vector_clock.get(initiator.node_id, 0),
                )
                acked_nodes.append(nid)

        quorum_size = (len(self.nodes) // 2) + 1
        has_quorum = len(acked_nodes) >= quorum_size

        return {
            "session_id": session_id,
            "term": record.term,
            "acked_nodes": acked_nodes,
            "quorum_achieved": has_quorum,
            "vector_clock": record.vector_clock,
        }

    def reconcile_split_brain(
        self,
        record_a: ReplicatedSessionRecord,
        record_b: ReplicatedSessionRecord,
    ) -> ReconciliationResult:
        """Deterministically merges concurrent diverged states from two partitioned nodes."""
        merged_term = max(record_a.term, record_b.term)
        merged_clock: Dict[str, int] = {}

        all_nodes = set(record_a.vector_clock.keys()).union(set(record_b.vector_clock.keys()))
        for n in all_nodes:
            merged_clock[n] = max(record_a.vector_clock.get(n, 0), record_b.vector_clock.get(n, 0))

        merged_state = dict(record_a.state_payload)
        conflicts: List[str] = []

        # Merge fields from record_b
        for k, val_b in record_b.state_payload.items():
            if k not in merged_state:
                merged_state[k] = val_b
            else:
                val_a = merged_state[k]
                if val_a != val_b:
                    conflicts.append(k)
                    # Conflict resolution policy: highest vector clock on origin, or latest timestamp
                    clock_a = record_a.vector_clock.get(record_a.origin_node_id, 0)
                    clock_b = record_b.vector_clock.get(record_b.origin_node_id, 0)
                    if clock_b > clock_a:
                        merged_state[k] = val_b
                    elif clock_a > clock_b:
                        merged_state[k] = val_a
                    else:
                        # Tie-break on timestamp or lexicographical origin ID
                        merged_state[k] = val_b if record_b.timestamp >= record_a.timestamp else val_a

        return ReconciliationResult(
            session_id=record_a.session_id,
            merged_term=merged_term,
            merged_vector_clock=merged_clock,
            merged_state=merged_state,
            conflicts_resolved_count=len(conflicts),
            conflict_keys=conflicts,
        )

    def trigger_failover_election(self) -> Dict[str, Any]:
        """Elects a new primary coordinator when the current primary fails or is partitioned."""
        alive_standbys = [n for n in self.nodes.values() if n.is_alive and n.role == NodeRole.STANDBY_REPLICA]
        if not alive_standbys:
            return {"elected": False, "reason": "No live standby nodes available for election."}

        # Select candidate with highest vector clock sum / latest term
        candidate = max(
            alive_standbys,
            key=lambda n: (n.current_term, sum(n.vector_clock.values())),
        )

        candidate.current_term += 1
        votes = [candidate.node_id]

        for nid, node in self.nodes.items():
            if nid != candidate.node_id and node.is_alive:
                votes.append(nid)

        quorum_needed = (len([n for n in self.nodes.values() if n.is_alive]) // 2) + 1
        if len(votes) >= quorum_needed:
            # Promote candidate
            if self.current_primary_id and self.current_primary_id in self.nodes:
                self.nodes[self.current_primary_id].role = NodeRole.STANDBY_REPLICA

            candidate.role = NodeRole.PRIMARY_COORDINATOR
            self.current_primary_id = candidate.node_id
            return {
                "elected": True,
                "new_primary_id": candidate.node_id,
                "term": candidate.current_term,
                "votes_received": len(votes),
                "quorum_needed": quorum_needed,
            }

        return {"elected": False, "reason": "Quorum not reached during election."}
