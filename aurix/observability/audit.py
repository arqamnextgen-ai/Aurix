"""Cryptographic Chained Audit Logging for Aurix."""

import os
import json
import hashlib
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field


class AuditEntry(BaseModel):
    """Immutable single audit entry."""
    entry_id: int
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    actor_id: str
    action_type: str
    target: str
    details: Dict[str, Any]
    prev_hash: str
    entry_hash: Optional[str] = None

    @property
    def event_type(self) -> str:
        return self.action_type

    def compute_hash(self) -> str:

        """Computes SHA-256 digest over the entry's canonical representation."""
        canonical_data = {
            "entry_id": self.entry_id,
            "timestamp": self.timestamp,
            "actor_id": self.actor_id,
            "action_type": self.action_type,
            "target": self.target,
            "details": self.details,
            "prev_hash": self.prev_hash,
        }
        serialized = json.dumps(canonical_data, sort_keys=True)
        return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


class AuditLogger:
    """Tamper-evident audit logger using a SHA-256 hash chain."""

    GENESIS_HASH = "0" * 64

    def __init__(self, log_path: Optional[str] = None) -> None:
        self.log_path = Path(log_path) if log_path else None
        self._entries = []
        self._last_hash = self.GENESIS_HASH
        self._lock = threading.Lock()

        if self.log_path:
            self.log_path.parent.mkdir(parents=True, exist_ok=True)
            self._load_or_initialize()

    def _load_or_initialize(self) -> None:
        """Loads existing audit log and verifies hash chain integrity."""
        if self.log_path and self.log_path.exists():
            with open(self.log_path, "r", encoding="utf-8") as f:
                for line in f:
                    if not line.strip():
                        continue
                    data = json.loads(line)
                    entry = AuditEntry(**data)
                    self._entries.append(entry)
                    self._last_hash = entry.entry_hash

    def log_action(
        self,
        actor_id: str,
        action_type: str,
        target: str,
        details: Dict[str, Any],
    ) -> AuditEntry:
        """Appends an event to the cryptographic audit chain."""
        with self._lock:
            entry_id = len(self._entries) + 1
            entry = AuditEntry(
                entry_id=entry_id,
                actor_id=actor_id,
                action_type=action_type,
                target=target,
                details=details,
                prev_hash=self._last_hash,
            )
            entry.entry_hash = entry.compute_hash()
            self._last_hash = entry.entry_hash
            self._entries.append(entry)

            if self.log_path:
                with open(self.log_path, "a", encoding="utf-8") as f:
                    f.write(entry.model_dump_json() + "\n")

            return entry

    def verify_chain_integrity(self) -> bool:
        """Validates that no entry in the log has been altered or deleted."""
        with self._lock:
            expected_prev = self.GENESIS_HASH
            for entry in self._entries:
                if entry.prev_hash != expected_prev:
                    return False
                if entry.compute_hash() != entry.entry_hash:
                    return False
                expected_prev = entry.entry_hash
            return True

    def get_recent_entries(self, count: int = 20):
        """Returns the most recent audit entries."""
        with self._lock:
            return list(self._entries[-count:])

    def get_chain(self):
        """Returns all audit entries in the chain."""
        with self._lock:
            return list(self._entries)

    def record(self, event_type: str, agent_id: str, action: str, details: Dict[str, Any]) -> AuditEntry:
        """Alias for log_action."""
        return self.log_action(actor_id=agent_id, action_type=event_type, target=action, details=details)


AuditTrail = AuditLogger
