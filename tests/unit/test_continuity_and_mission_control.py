"""Unit tests for Milestone 33: AURIX Continuity Protocol & Mission Control."""

import pytest
from typing import Any, Dict

from aurix.continuity.state_continuity import (
    SessionStateSnapshot,
    StateContinuityManager,
    WALRecord,
    WALRecordType,
)
from aurix.continuity.session_replicator import (
    DistributedSessionReplicator,
    NodeRole,
    ReplicatedClusterNode,
)
from aurix.continuity.mission_control import (
    MissionControlRoom,
    MissionControlTelemetry,
)
from aurix.tools.continuity_tool import AurixMissionControlTool


class TestContinuityAndMissionControl:
    """Test suite verifying crash continuity, session replication, failover, and mission control."""

    def test_state_continuity_wal_and_recovery(self) -> None:
        manager = StateContinuityManager()
        sid = "sess-crash-test-01"
        aid = "agent-worker-01"

        # 1. Append WAL mutations
        r1 = manager.record_mutation(
            session_id=sid,
            agent_id=aid,
            record_type=WALRecordType.SESSION_INIT,
            payload={"goal": "Refactor authentication layer", "plan_steps": ["step_1", "step_2", "step_3"]},
        )
        assert r1.seq_num == 1
        assert len(r1.entry_hash) == 64

        r2 = manager.record_mutation(
            session_id=sid,
            agent_id=aid,
            record_type=WALRecordType.STATE_MUTATION,
            payload={"updates": {"auth_engine": "oauth2", "token_ttl": 3600}},
        )
        assert r2.seq_num == 2
        assert r2.prev_hash == r1.entry_hash

        r3 = manager.record_mutation(
            session_id=sid,
            agent_id=aid,
            record_type=WALRecordType.GOAL_PROGRESS,
            payload={"step_completed": "step_1"},
        )
        assert r3.seq_num == 3

        # 2. Rehydrate state from WAL
        recovered = manager.recover_session(sid)
        assert recovered is not None
        assert recovered.session_id == sid
        assert recovered.goal == "Refactor authentication layer"
        assert recovered.state_variables["auth_engine"] == "oauth2"
        assert recovered.state_variables["token_ttl"] == 3600
        assert "step_1" in recovered.completed_steps
        assert "step_2" in recovered.pending_steps
        assert "step_3" in recovered.pending_steps
        assert recovered.last_seq_num == 3
        assert len(recovered.checksum) == 64

    def test_state_continuity_snapshot_compaction(self) -> None:
        manager = StateContinuityManager()
        sid = "sess-snap-01"
        aid = "agent-lead"

        # Initial mutations
        manager.record_mutation(
            session_id=sid,
            agent_id=aid,
            record_type=WALRecordType.SESSION_INIT,
            payload={"goal": "Cluster deployment", "plan_steps": ["prep", "deploy", "verify"]},
        )
        manager.record_mutation(
            session_id=sid,
            agent_id=aid,
            record_type=WALRecordType.STATE_MUTATION,
            payload={"updates": {"replicas": 5}},
        )

        # Create checkpoint snapshot
        snap = manager.create_snapshot(
            session_id=sid,
            agent_id=aid,
            goal="Cluster deployment",
            state_variables={"replicas": 5, "cluster": "us-east"},
            completed_steps=["prep"],
            pending_steps=["deploy", "verify"],
        )
        assert snap.last_seq_num == 2

        # Subsequent mutation after snapshot
        manager.record_mutation(
            session_id=sid,
            agent_id=aid,
            record_type=WALRecordType.GOAL_PROGRESS,
            payload={"step_completed": "deploy"},
        )

        # Recovery should load snapshot and apply the subsequent mutation
        rehydrated = manager.recover_session(sid)
        assert rehydrated is not None
        assert rehydrated.state_variables["cluster"] == "us-east"
        assert "prep" in rehydrated.completed_steps
        assert "deploy" in rehydrated.completed_steps
        assert "verify" in rehydrated.pending_steps

    def test_distributed_session_replication_quorum(self) -> None:
        replicator = DistributedSessionReplicator(cluster_id="cluster-prod-01")
        n1 = replicator.register_node("node-alpha", role=NodeRole.PRIMARY_COORDINATOR)
        n2 = replicator.register_node("node-beta", role=NodeRole.STANDBY_REPLICA)
        n3 = replicator.register_node("node-gamma", role=NodeRole.STANDBY_REPLICA)

        res = replicator.replicate_mutation(
            session_id="sess-rep-101",
            mutations={"active_task": "index_repos", "progress_pct": 50},
        )

        assert res["session_id"] == "sess-rep-101"
        assert res["quorum_achieved"] is True
        assert len(res["acked_nodes"]) == 3
        # Monotonic vector clock on primary
        assert res["vector_clock"]["node-alpha"] == 1

        # Confirm replicas hold the replicated state
        assert n2.sessions["sess-rep-101"]["progress_pct"] == 50
        assert n3.sessions["sess-rep-101"]["progress_pct"] == 50

    def test_split_brain_reconciliation(self) -> None:
        replicator = DistributedSessionReplicator()
        n_a = replicator.register_node("node-east")
        n_b = replicator.register_node("node-west")

        # Node East mutates
        rec_a = n_a.update_state("sess-split", {"status": "IN_PROGRESS", "priority": "HIGH"})
        # Node West mutates concurrently with higher clock / later change
        n_b.vector_clock["node-west"] = 5
        rec_b = n_b.update_state("sess-split", {"status": "COMPLETED", "region": "west-1"})

        recon = replicator.reconcile_split_brain(rec_a, rec_b)

        assert recon.session_id == "sess-split"
        assert recon.conflicts_resolved_count >= 1
        assert "status" in recon.conflict_keys
        # Node West had higher vector clock, so its "status" wins
        assert recon.merged_state["status"] == "COMPLETED"
        assert recon.merged_state["priority"] == "HIGH"
        assert recon.merged_state["region"] == "west-1"

    def test_failover_election_under_primary_failure(self) -> None:
        replicator = DistributedSessionReplicator()
        primary = replicator.register_node("node-1", role=NodeRole.PRIMARY_COORDINATOR)
        standby1 = replicator.register_node("node-2", role=NodeRole.STANDBY_REPLICA)
        standby2 = replicator.register_node("node-3", role=NodeRole.STANDBY_REPLICA)

        # Primary crashes
        primary.is_alive = False

        # Standby 1 has more operations
        standby1.update_state("sess-demo", {"foo": "bar"})

        election = replicator.trigger_failover_election()
        assert election["elected"] is True
        assert election["new_primary_id"] == "node-2"
        assert standby1.role == NodeRole.PRIMARY_COORDINATOR
        assert replicator.current_primary_id == "node-2"

    def test_mission_control_telemetry_and_dashboard_render(self) -> None:
        room = MissionControlRoom()

        # Telemetry check
        tel = room.collect_telemetry(
            cluster_primary_id="node-omega",
            active_replicated_nodes=5,
            wal_seq_number=350,
            quarantined_agents_count=0,
            e_stop_engaged=False,
        )

        assert tel.cluster_primary_id == "node-omega"
        assert tel.active_replicated_nodes == 5
        assert tel.wal_seq_number == 350
        assert tel.subsystems_count >= 34
        assert any(s.milestone_id == "M33" for s in tel.subsystems)

        # Dashboard HTML check
        html = room.generate_dashboard_html(tel)
        assert "<!DOCTYPE html>" in html
        assert "AURIX MISSION CONTROL ROOM" in html
        assert "node-omega" in html
        assert "M33" in html
        assert "ONLINE" in html

    def test_mission_control_tool_gateway(self) -> None:
        tool = AurixMissionControlTool()

        # 1. Dry run
        dry = tool.execute(action="record_mutation", dry_run=True)
        assert dry.success is True
        assert dry.output["dry_run"] is True

        # 2. Record mutation via gateway
        rec_res = tool.execute(
            action="record_mutation",
            session_id="sess-gw-01",
            agent_id="agent-gw",
            payload={"updates": {"counter": 42}},
        )
        assert rec_res.success is True
        assert rec_res.output["seq_num"] == 1

        # 3. Create snapshot via gateway
        snap_res = tool.execute(
            action="create_snapshot",
            session_id="sess-gw-01",
            agent_id="agent-gw",
            state_variables={"counter": 42},
        )
        assert snap_res.success is True
        assert snap_res.output["state_variables"]["counter"] == 42

        # 4. Recover session via gateway
        recov_res = tool.execute(action="recover_session", session_id="sess-gw-01")
        assert recov_res.success is True
        assert recov_res.output["state_variables"]["counter"] == 42

        # 5. Replicate mutation via gateway
        # Set up a primary node in tool's replicator
        tool.replicator.register_node("node-primary", role=NodeRole.PRIMARY_COORDINATOR)
        rep_res = tool.execute(
            action="replicate_mutation",
            session_id="sess-gw-01",
            mutations={"step": "completed"},
        )
        assert rep_res.success is True

        # 6. Telemetry via gateway
        tel_res = tool.execute(action="get_telemetry")
        assert tel_res.success is True
        assert tel_res.output["subsystems_count"] >= 34

        # 7. Render dashboard via gateway
        dash_res = tool.execute(action="render_dashboard")
        assert dash_res.success is True
        assert dash_res.output["total_bytes"] > 500
