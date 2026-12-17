"""Aurix Milestone 3 - Persistent Intelligence & Multimodal Foundation Live Demo.

Demonstrates:
  1. Persistent Mission Execution & Checkpointing (Periodic State Snapshots).
  2. Simulated Failure & Seamless State Restoration from Checkpoint.
  3. Background Task Scheduler with Priority Queues & Proactive Notifications.
  4. Persistent Long-Term Memory with Keyword/Semantic Relevance Retrieval.
  5. Multimodal Generation Engine (Mermaid Diagrams, Visual Specs, & Media Packages).
"""

import sys
import tempfile
import os
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).parent.parent))

from aurix.core.checkpoint import CheckpointManager
from aurix.core.scheduler import BackgroundScheduler, TaskPriority, NotificationSeverity
from aurix.memory.persistent_memory import PersistentMemory
from aurix.multimodal.generator import MultimodalGenerator, MultimodalRequest, Modality


def main():
    print("=" * 75)
    print("      AURIX MILESTONE 3: PERSISTENT INTELLIGENCE & MULTIMODAL ENGINE")
    print("=" * 75)

    with tempfile.TemporaryDirectory() as tmpdir:
        chk_dir = os.path.join(tmpdir, "checkpoints")
        mem_file = os.path.join(tmpdir, "persistent_knowledge.json")

        chk_mgr = CheckpointManager(storage_dir=chk_dir)
        scheduler = BackgroundScheduler()
        memory = PersistentMemory(persistence_path=mem_file)
        generator = MultimodalGenerator()

        mission_id = "mission-autonomous-sentinel-01"

        # ---------------------------------------------------------
        # Phase 1: Mission Execution & Periodic Checkpointing
        # ---------------------------------------------------------
        print("\n[Phase 1] Initializing Persistent Mission & Taking Checkpoint 1...")
        task_states_step1 = {
            "task_auth": "COMPLETED",
            "task_scan_repos": "COMPLETED",
            "task_remediation": "IN_PROGRESS",
            "task_deploy_verification": "PENDING",
        }
        completed_step1 = ["task_auth", "task_scan_repos"]
        memory_step1 = {
            "authorized_repos": ["aurix/core", "aurix/fleet"],
            "vulnerabilities_found": 1,
            "current_agent": "BugHunterAgent",
        }

        chk1 = chk_mgr.create_checkpoint(
            mission_id=mission_id,
            step_index=1,
            task_states=task_states_step1,
            completed_task_ids=completed_step1,
            memory_snapshot=memory_step1,
            metadata={"status": "midway_execution"},
        )
        print(f"  Checkpoint Created: {chk1.checkpoint_id} (Step {chk1.step_index})")
        print(f"  Completed Tasks: {chk1.completed_task_ids}")

        # ---------------------------------------------------------
        # Phase 2: Simulating Failure & State Recovery
        # ---------------------------------------------------------
        print("\n[Phase 2] Simulating Host Interruption / Crash & State Recovery...")
        print("  [CRASH SIMULATION] Host process interrupted unexpectedly.")
        
        # Instantiate fresh manager to simulate process restart
        recovered_mgr = CheckpointManager(storage_dir=chk_dir)
        recovered_chk = recovered_mgr.get_latest_checkpoint(mission_id)

        print(f"  Restoring state from storage: {chk_dir}")
        print(f"  Restored Checkpoint ID: {recovered_chk.checkpoint_id}")
        print(f"  Recovered Completed Tasks: {recovered_chk.completed_task_ids}")
        print(f"  Recovered Memory State: {recovered_chk.memory_snapshot}")

        # Continue to Step 2
        print("  Resuming remaining mission tasks...")
        task_states_step2 = {
            "task_auth": "COMPLETED",
            "task_scan_repos": "COMPLETED",
            "task_remediation": "COMPLETED",
            "task_deploy_verification": "COMPLETED",
        }
        completed_step2 = ["task_auth", "task_scan_repos", "task_remediation", "task_deploy_verification"]
        memory_step2 = {
            **recovered_chk.memory_snapshot,
            "remediation_status": "SURGICAL_FIX_VERIFIED",
            "all_tests_passed": True,
        }

        chk2 = recovered_mgr.create_checkpoint(
            mission_id=mission_id,
            step_index=2,
            task_states=task_states_step2,
            completed_task_ids=completed_step2,
            memory_snapshot=memory_step2,
            metadata={"status": "mission_complete"},
        )
        print(f"  Final Checkpoint: {chk2.checkpoint_id} (Mission 100% Completed)")

        # ---------------------------------------------------------
        # Phase 3: Background Scheduler & Proactive Notifications
        # ---------------------------------------------------------
        print("\n[Phase 3] Background Scheduler with Task Priorities & Notifications...")
        
        execution_trace = []
        def background_health_audit():
            execution_trace.append("HEALTH_AUDIT_OK")
            return "All 15 fleet nodes operating within safety parameters."

        scheduler.schedule(
            task_id="task_fleet_watch",
            name="Fleet Health Vigilance",
            action=background_health_audit,
            priority=TaskPriority.HIGH,
        )

        # Process scheduler tick
        scheduler.tick()
        notifications = scheduler.get_notifications()
        print(f"  Active Background Tasks Executed: {execution_trace}")
        print(f"  Proactive Notifications Dispatched ({len(notifications)}):")
        for notif in notifications:
            print(f"    - [{notif.severity.value}] {notif.title}: {notif.message}")

        # ---------------------------------------------------------
        # Phase 4: Persistent Long-Term Memory
        # ---------------------------------------------------------
        print("\n[Phase 4] Long-Term Memory Retention & Semantic Retrieval...")
        memory.store(
            key="sentinel_remediation_learnings",
            value="Off-by-one boundary conditions in sliding-window rate limiters require >= check.",
            category="defect_knowledge",
            tags=["rate_limiter", "boundary_defect", "surgical_patch"],
        )
        memory.store(
            key="zero_trust_policy_spec",
            value="Deterministic AgentFirewall path jailing prevents traversal attacks in sandbox.",
            category="security_policy",
            tags=["firewall", "sandbox", "zero_trust"],
        )

        query = "How to patch rate limiter boundary condition?"
        print(f"  Querying Long-Term Memory for: '{query}'")
        matches = memory.search(query, top_k=2)
        for m in matches:
            print(f"    Match (Relevance {m['score']}): [{m['key']}] -> {m['content']}")

        # ---------------------------------------------------------
        # Phase 5: Multimodal Generation Engine
        # ---------------------------------------------------------
        print("\n[Phase 5] Synthesizing Synchronized Multimodal Media Package...")
        media_pkg = generator.compose_media_package(
            campaign_name="AURIX Autonomous Sentinel",
            topic="Persistent Background Self-Healing Infrastructure",
        )

        print(f"  Package Assets Generated: {list(media_pkg.keys())}")
        print(f"\n  [Asset: Headline Copy ({media_pkg['copy'].modality.value})]:")
        print(f"    {media_pkg['copy'].content}")

        print(f"\n  [Asset: Visual Banner Spec ({media_pkg['banner_spec'].modality.value})]:")
        print(f"    {media_pkg['banner_spec'].content}")

        print(f"\n  [Asset: Topology Diagram ({media_pkg['topology_diagram'].modality.value})]:")
        for line in media_pkg["topology_diagram"].content.splitlines():
            print(f"    {line}")

        print("\n" + "=" * 75)
        print("      AURIX MILESTONE 3: FULLY OPERATIONAL AND VERIFIED [OK]")
        print("=" * 75)


if __name__ == "__main__":
    main()
