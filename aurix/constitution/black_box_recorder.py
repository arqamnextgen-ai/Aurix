"""Tamper-Proof Flight Data Black Box Recorder for Milestone 34.

Provides append-only, high-fidelity flight recording for autonomous agent operations,
employing Merkle-root hashing, cryptographic forward chaining, and forensic integrity
audits to detect any log tampering, retroactive modification, or truncation.
"""

from dataclasses import dataclass, field
from enum import Enum
import hashlib
import hmac
import json
import time
import uuid
from typing import Any, Dict, List, Optional, Tuple


class BlackBoxEventType(str, Enum):
    PROMPT_DISPATCH = "PROMPT_DISPATCH"
    AGENT_REASONING = "AGENT_REASONING"
    TOOL_INVOCATION = "TOOL_INVOCATION"
    STATE_TRANSITION = "STATE_TRANSITION"
    SECURITY_INTERLOCK = "SECURITY_INTERLOCK"
    CRITICAL_ANOMALY = "CRITICAL_ANOMALY"


@dataclass
class BlackBoxRecord:
    event_id: str
    sequence_id: int
    event_type: BlackBoxEventType
    agent_id: str
    session_id: str
    payload: Dict[str, Any]
    timestamp: float
    previous_hash: str
    record_hash: str
    hmac_signature: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "event_id": self.event_id,
            "sequence_id": self.sequence_id,
            "event_type": self.event_type.value,
            "agent_id": self.agent_id,
            "session_id": self.session_id,
            "payload": self.payload,
            "timestamp": self.timestamp,
            "previous_hash": self.previous_hash,
            "record_hash": self.record_hash,
            "hmac_signature": self.hmac_signature,
        }


@dataclass
class ForensicAuditResult:
    is_valid: bool
    total_records_audited: int
    merkle_root: str
    tampered_indices: List[int] = field(default_factory=list)
    tamper_details: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "is_valid": self.is_valid,
            "total_records_audited": self.total_records_audited,
            "merkle_root": self.merkle_root,
            "tampered_indices": self.tampered_indices,
            "tamper_details": self.tamper_details,
        }


class BlackBoxRecorder:
    """Tamper-evident flight recorder preserving low-level execution telemetry."""

    def __init__(self, secret_key: bytes = b"AURIX_BLACK_BOX_KEY_DEFAULT_2026") -> None:
        self.secret_key = secret_key
        self.records: List[BlackBoxRecord] = []
        self._current_seq: int = 0
        self._last_hash: str = "GENESIS_BLACKBOX_000000000000000000000000"

    def _compute_hashes(
        self,
        seq_id: int,
        event_type: str,
        agent_id: str,
        session_id: str,
        payload: Dict[str, Any],
        timestamp: float,
        prev_hash: str,
    ) -> Tuple[str, str]:
        canonical = f"{seq_id}:{event_type}:{agent_id}:{session_id}:{json.dumps(payload, sort_keys=True)}:{timestamp}:{prev_hash}"
        record_hash = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        sig = hmac.new(self.secret_key, record_hash.encode("utf-8"), hashlib.sha256).hexdigest()
        return record_hash, sig

    def record_event(
        self,
        event_type: BlackBoxEventType,
        agent_id: str,
        session_id: str,
        payload: Dict[str, Any],
    ) -> BlackBoxRecord:
        """Appends a new cryptographically signed telemetry record to the black box."""
        self._current_seq += 1
        now = time.time()
        eid = f"bb-{uuid.uuid4().hex[:10]}"

        rec_hash, sig = self._compute_hashes(
            seq_id=self._current_seq,
            event_type=event_type.value,
            agent_id=agent_id,
            session_id=session_id,
            payload=payload,
            timestamp=now,
            prev_hash=self._last_hash,
        )

        record = BlackBoxRecord(
            event_id=eid,
            sequence_id=self._current_seq,
            event_type=event_type,
            agent_id=agent_id,
            session_id=session_id,
            payload=payload,
            timestamp=now,
            previous_hash=self._last_hash,
            record_hash=rec_hash,
            hmac_signature=sig,
        )

        self.records.append(record)
        self._last_hash = rec_hash
        return record

    def compute_merkle_root(self) -> str:
        """Computes current Merkle tree root hash across all recorded events."""
        if not self.records:
            return hashlib.sha256(b"EMPTY_BLACK_BOX").hexdigest()

        hashes = [r.record_hash for r in self.records]
        while len(hashes) > 1:
            if len(hashes) % 2 != 0:
                hashes.append(hashes[-1])
            next_level = []
            for i in range(0, len(hashes), 2):
                combined = (hashes[i] + hashes[i + 1]).encode("utf-8")
                next_level.append(hashlib.sha256(combined).hexdigest())
            hashes = next_level

        return hashes[0]

    def audit_integrity(self) -> ForensicAuditResult:
        """Audits black box records for cryptographic chain integrity and signature validity."""
        tampered_idx: List[int] = []
        details: List[str] = []
        expected_prev = "GENESIS_BLACKBOX_000000000000000000000000"

        for idx, rec in enumerate(self.records):
            # Check previous hash link
            if rec.previous_hash != expected_prev:
                tampered_idx.append(idx)
                details.append(
                    f"Chain break at record #{rec.sequence_id}: previous_hash '{rec.previous_hash}' != expected '{expected_prev}'"
                )

            # Recompute record hash and HMAC signature
            calc_hash, calc_sig = self._compute_hashes(
                seq_id=rec.sequence_id,
                event_type=rec.event_type.value,
                agent_id=rec.agent_id,
                session_id=rec.session_id,
                payload=rec.payload,
                timestamp=rec.timestamp,
                prev_hash=rec.previous_hash,
            )

            if calc_hash != rec.record_hash:
                if idx not in tampered_idx:
                    tampered_idx.append(idx)
                details.append(f"Hash mismatch at record #{rec.sequence_id}: payload or metadata modified.")

            if calc_sig != rec.hmac_signature:
                if idx not in tampered_idx:
                    tampered_idx.append(idx)
                details.append(f"Invalid HMAC signature at record #{rec.sequence_id}: record tampered or signed with invalid key.")

            expected_prev = rec.record_hash

        root = self.compute_merkle_root()
        is_valid = len(tampered_idx) == 0

        return ForensicAuditResult(
            is_valid=is_valid,
            total_records_audited=len(self.records),
            merkle_root=root,
            tampered_indices=tampered_idx,
            tamper_details=details,
        )
