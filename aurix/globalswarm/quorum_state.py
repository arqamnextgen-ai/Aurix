"""AURIX Milestone 42: Quorum-Based Distributed State Replicator.

Provides consensus state replication, term-based fencing tokens, vector clocks,
and split-brain prevention across geographically distributed swarm nodes.
"""

from __future__ import annotations

import hashlib
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple


@dataclass
class CommitLogEntry:
    """An entry in the immutable distributed consensus log."""
    commit_id: str
    term: int
    key: str
    value: Any
    proposing_node_id: str
    timestamp: float
    fencing_token: str
    prev_hash: str
    entry_hash: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "commit_id": self.commit_id,
            "term": self.term,
            "key": self.key,
            "value": self.value,
            "proposing_node_id": self.proposing_node_id,
            "timestamp": self.timestamp,
            "fencing_token": self.fencing_token,
            "prev_hash": self.prev_hash,
            "entry_hash": self.entry_hash,
        }


class QuorumStateReplicator:
    """Manages consistent distributed state replication across multi-region nodes."""

    def __init__(self, cluster_id: str = "aurix-planetary-swarm-01"):
        self.cluster_id = cluster_id
        self.current_term: int = 1
        self.leader_node_id: Optional[str] = None
        self._members: List[str] = []
        self._state_store: Dict[str, Any] = {}
        self._commit_log: List[CommitLogEntry] = []
        self._vector_clock: Dict[str, int] = {}
        self._last_hash: str = "0" * 64

    def set_cluster_membership(self, node_ids: List[str], leader_id: Optional[str] = None) -> None:
        """Configures the current voting member nodes for quorum calculation."""
        self._members = list(node_ids)
        if leader_id and leader_id in self._members:
            self.leader_node_id = leader_id
        elif self._members and not self.leader_node_id:
            self.leader_node_id = self._members[0]
        for node_id in self._members:
            if node_id not in self._vector_clock:
                self._vector_clock[node_id] = 0

    @property
    def quorum_size(self) -> int:
        """Calculates majority quorum threshold: floor(N / 2) + 1."""
        n = len(self._members)
        if n == 0:
            return 1
        return (n // 2) + 1

    def elect_leader(self, candidate_node_id: str, term: Optional[int] = None) -> Dict[str, Any]:
        """Elicts or confirms a leader with an updated term and fencing token."""
        if candidate_node_id not in self._members:
            return {
                "success": False,
                "reason": f"Candidate {candidate_node_id} is not an enrolled cluster member.",
            }
        new_term = term if term is not None else self.current_term + 1
        if new_term < self.current_term:
            return {
                "success": False,
                "reason": f"Term {new_term} is older than current term {self.current_term}.",
            }
        self.current_term = new_term
        self.leader_node_id = candidate_node_id
        fencing_token = f"FENCE-{self.current_term}-{candidate_node_id}"
        return {
            "success": True,
            "leader_node_id": candidate_node_id,
            "term": self.current_term,
            "fencing_token": fencing_token,
            "quorum_size": self.quorum_size,
        }

    def propose_state_change(
        self,
        key: str,
        value: Any,
        proposing_node_id: str,
        acknowledging_nodes: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Proposes a state mutation and commits only if agreed upon by a majority quorum."""
        # Split-brain & leadership check
        if self.leader_node_id and proposing_node_id != self.leader_node_id:
            return {
                "committed": False,
                "status": "REJECTED_NON_LEADER",
                "reason": f"Node {proposing_node_id} is not the current leader ({self.leader_node_id}).",
                "term": self.current_term,
            }

        # Determine voters
        voters = set(acknowledging_nodes or [proposing_node_id])
        voters.add(proposing_node_id)
        # Filter only enrolled active members
        valid_voters = [v for v in voters if v in self._members]

        if len(valid_voters) < self.quorum_size:
            return {
                "committed": False,
                "status": "REJECTED_NO_QUORUM",
                "votes_received": len(valid_voters),
                "quorum_required": self.quorum_size,
                "reason": f"Insufficient votes ({len(valid_voters)}/{len(self._members)}). Quorum threshold is {self.quorum_size}.",
            }

        # Update Vector Clock
        self._vector_clock[proposing_node_id] = self._vector_clock.get(proposing_node_id, 0) + 1
        now = time.time()
        fencing_token = f"FENCE-{self.current_term}-{proposing_node_id}-{self._vector_clock[proposing_node_id]}"

        # Compute tamper-evident commit hash
        commit_id = f"commit-{len(self._commit_log) + 1:04d}"
        payload = f"{commit_id}:{self.current_term}:{key}:{str(value)}:{proposing_node_id}:{self._last_hash}:{now}"
        entry_hash = hashlib.sha256(payload.encode("utf-8")).hexdigest()

        entry = CommitLogEntry(
            commit_id=commit_id,
            term=self.current_term,
            key=key,
            value=value,
            proposing_node_id=proposing_node_id,
            timestamp=now,
            fencing_token=fencing_token,
            prev_hash=self._last_hash,
            entry_hash=entry_hash,
        )

        self._commit_log.append(entry)
        self._last_hash = entry_hash
        self._state_store[key] = value

        return {
            "committed": True,
            "status": "COMMITTED_QUORUM_SATISFIED",
            "commit_id": commit_id,
            "term": self.current_term,
            "key": key,
            "value": value,
            "fencing_token": fencing_token,
            "votes_recorded": len(valid_voters),
            "quorum_required": self.quorum_size,
            "entry_hash": entry_hash,
            "vector_clock": dict(self._vector_clock),
        }

    def get_state(self, key: str) -> Optional[Any]:
        """Retrieves committed state by key."""
        return self._state_store.get(key)

    def get_all_state(self) -> Dict[str, Any]:
        """Retrieves complete snapshot of replicated state."""
        return dict(self._state_store)

    def verify_log_integrity(self) -> Tuple[bool, int]:
        """Verifies cryptographic hash linkage across the entire commit log."""
        expected_prev = "0" * 64
        for idx, entry in enumerate(self._commit_log):
            if entry.prev_hash != expected_prev:
                return False, idx
            payload = f"{entry.commit_id}:{entry.term}:{entry.key}:{str(entry.value)}:{entry.proposing_node_id}:{entry.prev_hash}:{entry.timestamp}"
            computed = hashlib.sha256(payload.encode("utf-8")).hexdigest()
            if entry.entry_hash != computed:
                return False, idx
            expected_prev = entry.entry_hash
        return True, len(self._commit_log)
