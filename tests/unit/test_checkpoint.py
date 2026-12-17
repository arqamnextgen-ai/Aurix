"""Unit tests for aurix.core.checkpoint."""

import tempfile
from aurix.core.checkpoint import CheckpointManager


def test_checkpoint_creation_and_latest():
    mgr = CheckpointManager()

    chk1 = mgr.create_checkpoint(
        mission_id="mission-alpha",
        step_index=1,
        task_states={"t1": "COMPLETED", "t2": "PENDING"},
        completed_task_ids=["t1"],
        memory_snapshot={"repo": "aurix/core"},
    )
    assert chk1.step_index == 1
    assert chk1.completed_task_ids == ["t1"]

    chk2 = mgr.create_checkpoint(
        mission_id="mission-alpha",
        step_index=2,
        task_states={"t1": "COMPLETED", "t2": "COMPLETED"},
        completed_task_ids=["t1", "t2"],
        memory_snapshot={"repo": "aurix/core", "status": "verified"},
    )

    latest = mgr.get_latest_checkpoint("mission-alpha")
    assert latest is not None
    assert latest.checkpoint_id == chk2.checkpoint_id
    assert latest.step_index == 2
    assert "t2" in latest.completed_task_ids


def test_checkpoint_disk_persistence_and_reload():
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create checkpoint manager with disk persistence
        mgr1 = CheckpointManager(storage_dir=tmpdir)
        mgr1.create_checkpoint(
            mission_id="mission-beta",
            step_index=1,
            task_states={"task_init": "COMPLETED"},
            completed_task_ids=["task_init"],
            memory_snapshot={"state": "init_done"},
        )

        # Create new manager pointing to same storage directory
        mgr2 = CheckpointManager(storage_dir=tmpdir)
        restored = mgr2.get_latest_checkpoint("mission-beta")

        assert restored is not None
        assert restored.mission_id == "mission-beta"
        assert restored.completed_task_ids == ["task_init"]
        assert restored.memory_snapshot["state"] == "init_done"
