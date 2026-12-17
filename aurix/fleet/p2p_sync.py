"""P2P Mesh State Synchronization & Gossip Protocol.

Provides decentralized peer-to-peer state replication, distributed checkpoints,
and gossip-based heartbeat synchronization across the 15-laptop fleet mesh.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
import copy


@dataclass
class MeshStateRecord:
    """A synchronized key-value entry in the distributed mesh."""
    key: str
    value: Any
    origin_device_id: str
    lamport_clock: int
    updated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class P2PMeshSync:
    """Manages gossip-based state replication across enrolled fleet devices."""

    def __init__(self, local_device_id: str = "dev-node-01"):
        self.local_device_id = local_device_id
        self.lamport_clock: int = 0
        self._shared_state: Dict[str, MeshStateRecord] = {}
        self._sync_history: List[Dict[str, Any]] = []

    def set_state(self, key: str, value: Any) -> MeshStateRecord:
        """Sets a key locally and increments the Lamport clock for broadcast."""
        self.lamport_clock += 1
        record = MeshStateRecord(
            key=key,
            value=copy.deepcopy(value),
            origin_device_id=self.local_device_id,
            lamport_clock=self.lamport_clock,
        )
        self._shared_state[key] = record
        return record

    def get_state(self, key: str) -> Optional[Any]:
        """Retrieves a value from the replicated mesh state."""
        rec = self._shared_state.get(key)
        return copy.deepcopy(rec.value) if rec else None

    def merge_remote_gossip(self, remote_records: List[MeshStateRecord]) -> int:
        """Merges remote state updates using Lamport clock conflict resolution."""
        merged_count = 0
        for rem in remote_records:
            current = self._shared_state.get(rem.key)
            # Advance local clock to maintain causal ordering
            self.lamport_clock = max(self.lamport_clock, rem.lamport_clock) + 1

            if current is None or rem.lamport_clock > current.lamport_clock:
                self._shared_state[rem.key] = copy.deepcopy(rem)
                merged_count += 1

        self._sync_history.append({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "incoming_records": len(remote_records),
            "merged_records": merged_count,
            "resulting_clock": self.lamport_clock,
        })
        return merged_count

    def export_gossip_payload(self) -> List[MeshStateRecord]:
        """Exports full state for broadcast to peer nodes."""
        return list(self._shared_state.values())

    def get_mesh_state_summary(self) -> Dict[str, Any]:
        """Returns statistics on synchronized state keys and Lamport clock."""
        return {
            "local_device_id": self.local_device_id,
            "lamport_clock": self.lamport_clock,
            "total_keys": len(self._shared_state),
            "keys": list(self._shared_state.keys()),
            "sync_events_count": len(self._sync_history),
        }
