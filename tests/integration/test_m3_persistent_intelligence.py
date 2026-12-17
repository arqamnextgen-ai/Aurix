"""Integration test for Milestone 3: Persistent Intelligence & Multimodal Foundation."""

import tempfile
import os
from aurix.core.checkpoint import CheckpointManager
from aurix.core.scheduler import BackgroundScheduler, TaskPriority, NotificationSeverity
from aurix.memory.persistent_memory import PersistentMemory
from aurix.multimodal.generator import MultimodalGenerator


def test_m3_persistent_mission_lifecycle_and_recovery():
    with tempfile.TemporaryDirectory() as tmpdir:
        chk_dir = os.path.join(tmpdir, "checkpoints")
        mem_file = os.path.join(tmpdir, "memory.json")

        chk_mgr = CheckpointManager(storage_dir=chk_dir)
        scheduler = BackgroundScheduler()
        memory = PersistentMemory(persistence_path=mem_file)
        mm_gen = MultimodalGenerator()

        mission_id = "mission-autonomous-monitor"

        # 1. Simulate Step 1 of a persistent mission
        step1_tasks = {"discover_services": "COMPLETED", "analyze_logs": "PENDING"}
        step1_completed = ["discover_services"]
        memory_state = {"discovered_nodes": 4, "primary": "node-1"}

        chk_mgr.create_checkpoint(
            mission_id=mission_id,
            step_index=1,
            task_states=step1_tasks,
            completed_task_ids=step1_completed,
            memory_snapshot=memory_state,
        )

        # 2. Simulate System Crash & Recovery: Instantiate new manager and restore
        recovered_chk_mgr = CheckpointManager(storage_dir=chk_dir)
        latest_chk = recovered_chk_mgr.get_latest_checkpoint(mission_id)

        assert latest_chk is not None
        assert latest_chk.step_index == 1
        assert "discover_services" in latest_chk.completed_task_ids
        assert latest_chk.memory_snapshot["discovered_nodes"] == 4

        # 3. Resume Execution: Complete remaining Step 2 tasks
        completed_step2_tasks = {"discover_services": "COMPLETED", "analyze_logs": "COMPLETED"}
        completed_step2_ids = ["discover_services", "analyze_logs"]
        final_memory_state = {**latest_chk.memory_snapshot, "logs_analyzed": 150, "status": "ALL_HEALTHY"}

        recovered_chk_mgr.create_checkpoint(
            mission_id=mission_id,
            step_index=2,
            task_states=completed_step2_tasks,
            completed_task_ids=completed_step2_ids,
            memory_snapshot=final_memory_state,
        )

        # 4. Store findings in Persistent Long-Term Memory
        memory.store(
            key="mission_monitor_outcome",
            value="All 4 nodes healthy with 150 log entries verified.",
            category="fleet_health",
            tags=["monitor", "health", "fleet"],
        )

        # Verify semantic retrieval
        search_res = memory.search("healthy fleet nodes")
        assert len(search_res) >= 1
        assert search_res[0]["key"] == "mission_monitor_outcome"

        # 5. Emit Proactive Notification
        notif = scheduler.notify(
            title="Mission Complete: Fleet Vigilance",
            message="Fleet operational health verified and persistent state checkpointed.",
            severity=NotificationSeverity.INFO,
            source_task_id=mission_id,
        )
        assert notif.title == "Mission Complete: Fleet Vigilance"
        assert len(scheduler.get_notifications()) == 1

        # 6. Generate Coordinated Multimodal Media Package
        pkg = mm_gen.compose_media_package(
            campaign_name="Fleet Vigilance Report",
            topic="Cluster Health and Continuous Vigilance",
        )
        assert "copy" in pkg
        assert "banner_spec" in pkg
        assert "topology_diagram" in pkg
        assert "dossier" in pkg
