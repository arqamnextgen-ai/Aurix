"""Task Checkpointing and State Recovery Subsystem for Aurix.

Enables long-running missions to periodically serialize their task graph,
memory, and agent execution states, allowing seamless recovery after crashes,
network interruptions, or host restarts.
"""

import os
import json
import time
import uuid
import logging
from typing import Dict, Any, Optional, List
from pydantic import BaseModel, Field

logger = logging.getLogger("aurix.core.checkpoint")


class Checkpoint(BaseModel):
    """Snapshot of execution state at a point in time."""
    checkpoint_id: str = Field(default_factory=lambda: f"chk-{uuid.uuid4().hex[:10]}")
    mission_id: str
    step_index: int
    task_states: Dict[str, str] = Field(default_factory=dict)  # task_id -> state (e.g. COMPLETED, PENDING)
    completed_task_ids: List[str] = Field(default_factory=list)
    memory_snapshot: Dict[str, Any] = Field(default_factory=dict)
    agent_states: Dict[str, Any] = Field(default_factory=dict)
    created_at: float = Field(default_factory=time.time)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class CheckpointManager:
    """Manages creation, persistence, and restoration of execution checkpoints."""

    def __init__(self, storage_dir: Optional[str] = None) -> None:
        self.storage_dir = storage_dir
        self._checkpoints: Dict[str, List[Checkpoint]] = {}  # mission_id -> list of checkpoints

        if self.storage_dir:
            os.makedirs(self.storage_dir, exist_ok=True)
            self._load_from_disk()

    def create_checkpoint(
        self,
        mission_id: str,
        step_index: int,
        task_states: Dict[str, str],
        completed_task_ids: List[str],
        memory_snapshot: Dict[str, Any],
        agent_states: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Checkpoint:
        """Creates and stores a new checkpoint for a mission."""
        chk = Checkpoint(
            mission_id=mission_id,
            step_index=step_index,
            task_states=task_states,
            completed_task_ids=completed_task_ids,
            memory_snapshot=memory_snapshot,
            agent_states=agent_states or {},
            metadata=metadata or {},
        )

        if mission_id not in self._checkpoints:
            self._checkpoints[mission_id] = []
        self._checkpoints[mission_id].append(chk)

        if self.storage_dir:
            self._persist_checkpoint(chk)

        logger.info(
            "Created checkpoint %s for mission %s (step %d)",
            chk.checkpoint_id,
            mission_id,
            step_index,
        )
        return chk

    def get_latest_checkpoint(self, mission_id: str) -> Optional[Checkpoint]:
        """Returns the most recent checkpoint for the given mission."""
        history = self._checkpoints.get(mission_id, [])
        return history[-1] if history else None

    def list_checkpoints(self, mission_id: str) -> List[Checkpoint]:
        """Returns all historical checkpoints for a mission."""
        return list(self._checkpoints.get(mission_id, []))

    def _persist_checkpoint(self, checkpoint: Checkpoint) -> None:
        """Saves a checkpoint to disk as JSON."""
        if not self.storage_dir:
            return
        mission_path = os.path.join(self.storage_dir, f"{checkpoint.mission_id}.jsonl")
        with open(mission_path, "a", encoding="utf-8") as f:
            f.write(checkpoint.model_dump_json() + "\n")

    def _load_from_disk(self) -> None:
        """Loads historical checkpoints from disk on initialization."""
        if not self.storage_dir or not os.path.exists(self.storage_dir):
            return
        for fname in os.listdir(self.storage_dir):
            if fname.endswith(".jsonl"):
                mission_id = fname[:-6]
                fpath = os.path.join(self.storage_dir, fname)
                try:
                    with open(fpath, "r", encoding="utf-8") as f:
                        for line in f:
                            if line.strip():
                                chk = Checkpoint.model_validate_json(line)
                                if mission_id not in self._checkpoints:
                                    self._checkpoints[mission_id] = []
                                self._checkpoints[mission_id].append(chk)
                except Exception as exc:
                    logger.warning("Error loading checkpoint file %s: %s", fpath, str(exc))
