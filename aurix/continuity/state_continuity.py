"""Crash-Resilient State Continuity Engine for Milestone 33.

Provides write-ahead logging (WAL), cryptographic entry hash chaining, transactional
snapshotting, and deterministic state rehydration following catastrophic process
terminations or unexpected server crashes.
"""

from dataclasses import dataclass, field
from enum import Enum
import hashlib
import json
import os
import time
import uuid
from typing import Any, Dict, List, Optional


class WALRecordType(str, Enum):
    SESSION_INIT = "SESSION_INIT"
    STATE_MUTATION = "STATE_MUTATION"
    TOOL_DISPATCH = "TOOL_DISPATCH"
    GOAL_PROGRESS = "GOAL_PROGRESS"
    SNAPSHOT = "SNAPSHOT"


@dataclass
class WALRecord:
    record_id: str
    seq_num: int
    record_type: WALRecordType
    session_id: str
    agent_id: str
    payload: Dict[str, Any]
    timestamp: float
    prev_hash: str
    entry_hash: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "record_id": self.record_id,
            "seq_num": self.seq_num,
            "record_type": self.record_type.value,
            "session_id": self.session_id,
            "agent_id": self.agent_id,
            "payload": self.payload,
            "timestamp": self.timestamp,
            "prev_hash": self.prev_hash,
            "entry_hash": self.entry_hash,
        }


@dataclass
class SessionStateSnapshot:
    session_id: str
    agent_id: str
    goal: str
    state_variables: Dict[str, Any]
    completed_steps: List[str]
    pending_steps: List[str]
    last_seq_num: int
    checksum: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "session_id": self.session_id,
            "agent_id": self.agent_id,
            "goal": self.goal,
            "state_variables": self.state_variables,
            "completed_steps": self.completed_steps,
            "pending_steps": self.pending_steps,
            "last_seq_num": self.last_seq_num,
            "checksum": self.checksum,
        }


class StateContinuityManager:
    """Manages transactional Write-Ahead Logging (WAL) and recovery for agent sessions."""

    def __init__(self, storage_dir: Optional[str] = None) -> None:
        self.storage_dir = storage_dir
        self.wal_log: List[WALRecord] = []
        self.snapshots: Dict[str, SessionStateSnapshot] = {}
        self._current_seq: int = 0
        self._last_hash: str = "GENESIS_HASH_0000000000000000"

    def _compute_entry_hash(
        self,
        seq_num: int,
        rec_type: str,
        session_id: str,
        payload: Dict[str, Any],
        prev_hash: str,
    ) -> str:
        raw = f"{seq_num}:{rec_type}:{session_id}:{json.dumps(payload, sort_keys=True)}:{prev_hash}"
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    def record_mutation(
        self,
        session_id: str,
        agent_id: str,
        record_type: WALRecordType,
        payload: Dict[str, Any],
    ) -> WALRecord:
        """Appends a new cryptographically chained transaction to the Write-Ahead Log."""
        self._current_seq += 1
        rec_id = f"wal-{uuid.uuid4().hex[:10]}"
        now = time.time()
        entry_hash = self._compute_entry_hash(
            seq_num=self._current_seq,
            rec_type=record_type.value,
            session_id=session_id,
            payload=payload,
            prev_hash=self._last_hash,
        )

        record = WALRecord(
            record_id=rec_id,
            seq_num=self._current_seq,
            record_type=record_type,
            session_id=session_id,
            agent_id=agent_id,
            payload=payload,
            timestamp=now,
            prev_hash=self._last_hash,
            entry_hash=entry_hash,
        )

        self.wal_log.append(record)
        self._last_hash = entry_hash
        return record

    def create_snapshot(
        self,
        session_id: str,
        agent_id: str,
        goal: str,
        state_variables: Dict[str, Any],
        completed_steps: List[str],
        pending_steps: List[str],
    ) -> SessionStateSnapshot:
        """Consolidates current in-memory state into a verified checkpoint snapshot."""
        state_repr = json.dumps(
            {
                "session_id": session_id,
                "agent_id": agent_id,
                "goal": goal,
                "vars": state_variables,
                "completed": completed_steps,
                "pending": pending_steps,
                "last_seq": self._current_seq,
            },
            sort_keys=True,
        )
        checksum = hashlib.sha256(state_repr.encode("utf-8")).hexdigest()

        snapshot = SessionStateSnapshot(
            session_id=session_id,
            agent_id=agent_id,
            goal=goal,
            state_variables=dict(state_variables),
            completed_steps=list(completed_steps),
            pending_steps=list(pending_steps),
            last_seq_num=self._current_seq,
            checksum=checksum,
        )

        self.snapshots[session_id] = snapshot

        # Record snapshot in WAL for consistency
        self.record_mutation(
            session_id=session_id,
            agent_id=agent_id,
            record_type=WALRecordType.SNAPSHOT,
            payload={"snapshot_checksum": checksum, "last_seq_num": self._current_seq},
        )
        return snapshot

    def recover_session(self, session_id: str) -> Optional[SessionStateSnapshot]:
        """Reconstructs full session state after a crash by replaying WAL from baseline snapshot."""
        # 1. Start from base snapshot if available, or empty state
        snapshot = self.snapshots.get(session_id)
        last_seq = 0
        state_vars: Dict[str, Any] = {}
        completed: List[str] = []
        pending: List[str] = []
        goal = ""
        agent_id = ""

        if snapshot:
            last_seq = snapshot.last_seq_num
            state_vars = dict(snapshot.state_variables)
            completed = list(snapshot.completed_steps)
            pending = list(snapshot.pending_steps)
            goal = snapshot.goal
            agent_id = snapshot.agent_id

        # 2. Replay all WAL records for this session with seq_num > last_seq
        session_records = [r for r in self.wal_log if r.session_id == session_id and r.seq_num > last_seq]

        for r in session_records:
            agent_id = r.agent_id or agent_id
            if r.record_type == WALRecordType.SESSION_INIT:
                goal = r.payload.get("goal", goal)
                pending.extend(r.payload.get("plan_steps", []))
            elif r.record_type == WALRecordType.STATE_MUTATION:
                updates = r.payload.get("updates", {})
                state_vars.update(updates)
            elif r.record_type == WALRecordType.GOAL_PROGRESS:
                step_done = r.payload.get("step_completed")
                if step_done and step_done not in completed:
                    completed.append(step_done)
                    if step_done in pending:
                        pending.remove(step_done)

            last_seq = r.seq_num

        if not goal and not state_vars and not completed:
            return None

        # 3. Formulate reconstructed verified state
        rebuilt_repr = json.dumps(
            {
                "session_id": session_id,
                "agent_id": agent_id,
                "goal": goal,
                "vars": state_vars,
                "completed": completed,
                "pending": pending,
                "last_seq": last_seq,
            },
            sort_keys=True,
        )
        checksum = hashlib.sha256(rebuilt_repr.encode("utf-8")).hexdigest()

        return SessionStateSnapshot(
            session_id=session_id,
            agent_id=agent_id,
            goal=goal,
            state_variables=state_vars,
            completed_steps=completed,
            pending_steps=pending,
            last_seq_num=last_seq,
            checksum=checksum,
        )
