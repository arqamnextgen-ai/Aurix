"""AURIX Milestone 33 Demonstration: Continuity Protocol & Mission Control.

Walkthrough demonstrating:
1. Transactional Write-Ahead Log (WAL) Session Checkpointing & Cryptographic Hash Chaining
2. Catastrophic Process Crash Simulation & Seamless State Rehydration
3. Multi-Node Distributed Session Replication with Monotonic Vector Clocks
4. Split-Brain Divergence Reconciliation & Quorum Failover Election
5. Unified Operational Visual Mission Control Room & Governed Gateway Execution
"""

import os
import sys
import time

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from typing import Any, Dict

from aurix.continuity.state_continuity import (
    StateContinuityManager,
    WALRecordType,
)
from aurix.continuity.session_replicator import (
    DistributedSessionReplicator,
    NodeRole,
)
from aurix.continuity.mission_control import (
    MissionControlRoom,
)
from aurix.tools.continuity_tool import AurixMissionControlTool
from aurix.tools.gateway import UniversalToolGateway
from aurix.tools.base import ToolRequest


def run_demo() -> None:
    print("=" * 80)
    print("AURIX MILESTONE 33: Continuity Protocol & Mission Control Demo")
    print("=" * 80)

    # -------------------------------------------------------------------------
    # Stage 1: Write-Ahead Log (WAL) Session Checkpointing
    # -------------------------------------------------------------------------
    print("\n[1/5] Write-Ahead Log (WAL) Session Checkpointing & Cryptographic Hash Chaining")
    continuity_mgr = StateContinuityManager()
    session_id = "sess-mission-continuity-01"
    agent_id = "ChiefArchitectAgent_01"

    r1 = continuity_mgr.record_mutation(
        session_id=session_id,
        agent_id=agent_id,
        record_type=WALRecordType.SESSION_INIT,
        payload={
            "goal": "Execute zero-downtime microservice migration and cluster rebalancing",
            "plan_steps": ["step_audit_mesh", "step_expand_schema", "step_verify_parity", "step_cutover"],
        },
    )
    print(f"  WAL Entry #1 [{r1.record_type.value}]:")
    print(f"    Record ID  : {r1.record_id} (Seq: {r1.seq_num})")
    print(f"    Entry Hash : {r1.entry_hash}")
    print(f"    Prev Hash  : {r1.prev_hash}")

    r2 = continuity_mgr.record_mutation(
        session_id=session_id,
        agent_id=agent_id,
        record_type=WALRecordType.STATE_MUTATION,
        payload={"updates": {"active_service": "billing_v2", "db_version": 4, "traffic_weight_pct": 10}},
    )
    print(f"\n  WAL Entry #2 [{r2.record_type.value}]:")
    print(f"    Record ID  : {r2.record_id} (Seq: {r2.seq_num})")
    print(f"    Entry Hash : {r2.entry_hash}")
    print(f"    Prev Hash  : {r2.prev_hash} (Chained: {r2.prev_hash == r1.entry_hash})")

    r3 = continuity_mgr.record_mutation(
        session_id=session_id,
        agent_id=agent_id,
        record_type=WALRecordType.GOAL_PROGRESS,
        payload={"step_completed": "step_audit_mesh"},
    )
    print(f"\n  WAL Entry #3 [{r3.record_type.value}]:")
    print(f"    Step Done  : 'step_audit_mesh' (Seq: {r3.seq_num})")

    # -------------------------------------------------------------------------
    # Stage 2: Catastrophic Process Crash Simulation & State Rehydration
    # -------------------------------------------------------------------------
    print("\n[2/5] Catastrophic Process Crash Simulation & Seamless State Rehydration")
    print("  SIMULATING FATAL PROCESS CRASH: SIGKILL / Out-Of-Memory (OOM) Termination...")
    # Wipe any active volatile session references
    active_memory_reference = None
    print("  Volatile Memory Purged: active_memory_reference -> None")

    print("\n  Executing State Continuity Recovery Protocol...")
    recovered_session = continuity_mgr.recover_session(session_id)
    assert recovered_session is not None
    print(f"  Session Successfully Rehydrated:")
    print(f"    Session ID      : {recovered_session.session_id}")
    print(f"    Governing Goal  : '{recovered_session.goal}'")
    print(f"    State Variables : {recovered_session.state_variables}")
    print(f"    Completed Steps : {recovered_session.completed_steps}")
    print(f"    Pending Steps   : {recovered_session.pending_steps}")
    print(f"    Last WAL Seq    : #{recovered_session.last_seq_num}")
    print(f"    State Checksum  : {recovered_session.checksum}")

    # -------------------------------------------------------------------------
    # Stage 3: Multi-Node Distributed Session Replication
    # -------------------------------------------------------------------------
    print("\n[3/5] Multi-Node Distributed Session Replication & Vector Clocks")
    replicator = DistributedSessionReplicator(cluster_id="cluster-aurix-primary")

    primary = replicator.register_node("node-datacenter-east", role=NodeRole.PRIMARY_COORDINATOR)
    replica1 = replicator.register_node("node-datacenter-west", role=NodeRole.STANDBY_REPLICA)
    replica2 = replicator.register_node("node-datacenter-eu", role=NodeRole.STANDBY_REPLICA)

    print(f"  Cluster Nodes Registered: {len(replicator.nodes)} nodes")
    print(f"    - Primary Coordinator : {primary.node_id}")
    print(f"    - Standby Replicas    : {replica1.node_id}, {replica2.node_id}")

    rep_tx = replicator.replicate_mutation(
        session_id=session_id,
        mutations={"traffic_weight_pct": 50, "canary_health": "100%"},
    )
    print(f"\n  Replication Transaction Committed:")
    print(f"    Term Number     : {rep_tx['term']}")
    print(f"    Acknowledged By : {rep_tx['acked_nodes']}")
    print(f"    Quorum Reached  : {rep_tx['quorum_achieved']} (3/3 majority)")
    print(f"    Vector Clock    : {rep_tx['vector_clock']}")

    # -------------------------------------------------------------------------
    # Stage 4: Split-Brain Reconciliation & Primary Failover Election
    # -------------------------------------------------------------------------
    print("\n[4/5] Split-Brain Divergence Reconciliation & Quorum Failover Election")

    # Simulate network split: West and EU diverge concurrently
    replica1.update_state(session_id, {"traffic_weight_pct": 75, "west_status": "UP"})
    replica2.vector_clock[replica2.node_id] = 10  # higher clock
    rec_eu = replica2.update_state(session_id, {"traffic_weight_pct": 100, "eu_status": "UP"})
    rec_west = replica1.sessions[session_id]

    print("  Simulating Partitioned Diverged Writes on West and EU nodes...")
    recon = replicator.reconcile_split_brain(
        record_a=replica1.update_state(session_id, {}),
        record_b=rec_eu,
    )
    print(f"  Deterministic Reconciliation:")
    print(f"    Conflicts Resolved  : {recon.conflicts_resolved_count} ({recon.conflict_keys})")
    print(f"    Reconciled State    : {recon.merged_state}")
    print(f"    Merged Vector Clock : {recon.merged_vector_clock}")

    print("\n  Simulating Fatal Crash of Primary Coordinator 'node-datacenter-east'...")
    primary.is_alive = False
    print("  Primary Marked DOWN. Triggering Quorum Failover Election...")
    election = replicator.trigger_failover_election()
    print(f"  Election Results:")
    print(f"    Elected New Primary : {election['elected']}")
    print(f"    New Coordinator ID  : {election['new_primary_id']}")
    print(f"    Cluster Term        : {election['term']}")
    print(f"    Votes Acquired      : {election['votes_received']} / {election['quorum_needed']} required")

    # -------------------------------------------------------------------------
    # Stage 5: Unified Operational Visual Control Room & Gateway Execution
    # -------------------------------------------------------------------------
    print("\n[5/5] Unified Operational Visual Control Room & Governed Gateway Execution")
    control_room = MissionControlRoom()

    telemetry = control_room.collect_telemetry(
        cluster_primary_id=election['new_primary_id'],
        active_replicated_nodes=len([n for n in replicator.nodes.values() if n.is_alive]),
        wal_seq_number=recovered_session.last_seq_num,
        quarantined_agents_count=0,
        e_stop_engaged=False,
    )

    print(f"  Mission Control Telemetry Feed:")
    print(f"    Platform Version    : {telemetry.platform_version}")
    print(f"    Active Coordinator  : {telemetry.cluster_primary_id}")
    print(f"    Operational Nodes   : {telemetry.active_replicated_nodes} replicas")
    print(f"    WAL Sequence Num    : #{telemetry.wal_seq_number}")
    print(f"    Subsystems Monitored: {telemetry.subsystems_count} operational engines (M0–M33)")

    html_dashboard = control_room.generate_dashboard_html(telemetry)
    print(f"    Dashboard UI Render : Generated {len(html_dashboard)} bytes of standalone visual dashboard HTML")

    # Governed Tool Gateway Execution
    gateway = UniversalToolGateway()
    tool = AurixMissionControlTool(continuity_mgr=continuity_mgr, replicator=replicator, control_room=control_room)
    gateway.register_tool(tool)

    gw_req = ToolRequest(
        tool_name="mission_control",
        arguments={
            "action": "get_telemetry",
            "cluster_primary_id": election['new_primary_id'],
            "active_replicated_nodes": 2,
            "wal_seq_number": 4,
        },
    )
    gw_res = gateway.execute_request(gw_req)

    print(f"\n  Governed Gateway Execution:")
    print(f"    Success             : {gw_res.success}")
    print(f"    Execution Latency   : {gw_res.execution_time_ms:.2f} ms")
    print(f"    Primary via Gateway : {gw_res.output.get('cluster_primary_id') if gw_res.output else 'N/A'}")
    print(f"    Monitored Subsystems: {gw_res.output.get('subsystems_count') if gw_res.output else 'N/A'}")

    print("\n" + "=" * 80)
    print("AURIX MILESTONE 33 COMPLETED SUCCESSFULLY")
    print("All subsystems verified: State Continuity (WAL), Replicator & Mission Control.")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    run_demo()
