#!/usr/bin/env python3
"""Milestone 42 Demonstration Script: Global Distributed Swarm Coordination.

Demonstrates planetary swarm topology, latency-aware multi-region task scheduling,
quorum-based distributed state replication, and split-brain resistance.
"""

from __future__ import annotations

import os
import sys
import time

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from aurix.globalswarm.mesh_coordinator import (
    GlobalMeshCoordinator,
    RegionZone,
    NodeRole,
    NodeStatus,
    SwarmNode,
    SwarmTask,
)
from aurix.globalswarm.quorum_state import QuorumStateReplicator
from aurix.tools.globalswarm_tool import AurixGlobalSwarmTool
from aurix.tools.base import ToolRequest


def run_demo() -> None:
    start_time = time.perf_counter()
    print("\n" + "=" * 80)
    print(" AURIX MILESTONE 42: GLOBAL DISTRIBUTED SWARM COORDINATION")
    print("=" * 80 + "\n")

    # STAGE 1: Planetary Swarm Topology
    print("#" * 70)
    print(" [STAGE 1] Planetary Swarm Topology & Multi-Region Node Mesh")
    print("#" * 70 + "\n")

    coordinator = GlobalMeshCoordinator("planetary-coord-alpha")
    nodes = [
        SwarmNode("node-us-east-lead", RegionZone.US_EAST_1, NodeRole.LEADER, 25000.0),
        SwarmNode("node-eu-central-coord", RegionZone.EU_CENTRAL_1, NodeRole.COORDINATOR, 20000.0),
        SwarmNode("node-ap-southeast-work", RegionZone.AP_SOUTHEAST_1, NodeRole.COMPUTE_WORKER, 18000.0),
        SwarmNode("node-sa-east-work", RegionZone.SA_EAST_1, NodeRole.COMPUTE_WORKER, 12000.0),
        SwarmNode("node-edge-gateway-01", RegionZone.GLOBAL_EDGE_NODE, NodeRole.EDGE_GATEWAY, 6000.0),
    ]

    for n in nodes:
        coordinator.register_node(n)
        print(f"  [+] Registered Node: {n.node_id:<24} | Region: {n.region.value:<16} | Role: {n.role.value:<14} | Cap: {n.capacity_mips} MIPS")

    topo = coordinator.get_mesh_topology()
    print(f"\n[*] Global Mesh Capacity: {topo['total_capacity_mips']} MIPS across {topo['total_nodes']} nodes in {len(topo['active_regions'])} regions.\n")

    # STAGE 2: Latency-Aware Task Scheduling
    print("#" * 70)
    print(" [STAGE 2] Latency-Aware Multi-Region Task Scheduling")
    print("#" * 70 + "\n")

    task_eu = SwarmTask(
        task_id="task-high-freq-inference",
        required_mips=3500.0,
        preferred_region=RegionZone.EU_CENTRAL_1,
        max_latency_ms=50.0,
        priority=1,
    )
    res_eu = coordinator.schedule_task(task_eu)
    print(f"[*] Dispatching task '{task_eu.task_id}' (Preference: {RegionZone.EU_CENTRAL_1.value}):")
    print(f"    - Scheduled: {res_eu['scheduled']} | Node: {res_eu['assigned_node_id']} | Region: {res_eu['assigned_region']}")
    print(f"    - Estimated Latency: {res_eu['estimated_latency_ms']} ms | Allocated: {res_eu['allocated_mips']} MIPS\n")

    task_edge = SwarmTask(
        task_id="task-edge-telemetry-ingest",
        required_mips=1200.0,
        preferred_region=RegionZone.GLOBAL_EDGE_NODE,
        max_latency_ms=25.0,
        priority=2,
    )
    res_edge = coordinator.schedule_task(task_edge)
    print(f"[*] Dispatching task '{task_edge.task_id}' (Preference: {RegionZone.GLOBAL_EDGE_NODE.value}):")
    print(f"    - Scheduled: {res_edge['scheduled']} | Node: {res_edge['assigned_node_id']} | Region: {res_edge['assigned_region']}")
    print(f"    - Estimated Latency: {res_edge['estimated_latency_ms']} ms | Allocated: {res_edge['allocated_mips']} MIPS\n")

    # STAGE 3: Quorum-Based Distributed State Replication
    print("#" * 70)
    print(" [STAGE 3] Quorum Consensus State Replication & Split-Brain Prevention")
    print("#" * 70 + "\n")

    replicator = QuorumStateReplicator("planetary-cluster-v1")
    member_ids = [n.node_id for n in nodes]
    replicator.set_cluster_membership(member_ids, leader_id="node-us-east-lead")
    print(f"[*] Cluster Members: {len(member_ids)} nodes | Leader: {replicator.leader_node_id}")
    print(f"[*] Strict Quorum Size Required: {replicator.quorum_size} nodes (floor(5/2) + 1)")

    # Test non-leader proposal rejection
    rogue_res = replicator.propose_state_change("param_rogue", 999, proposing_node_id="node-sa-east-work")
    print(f"\n[!] Non-Leader Proposal Attempt (node-sa-east-work):")
    print(f"    - Committed: {rogue_res['committed']} | Status: {rogue_res['status']} | Reason: {rogue_res['reason']}")

    # Valid consensus commit
    commit_res = replicator.propose_state_change(
        key="global_federation_state",
        value="ACTIVE_BALANCED",
        proposing_node_id="node-us-east-lead",
        acknowledging_nodes=["node-us-east-lead", "node-eu-central-coord", "node-ap-southeast-work"],
    )
    print(f"\n[+] Leader Consensus Proposal (node-us-east-lead with 3 votes):")
    print(f"    - Committed: {commit_res['committed']} | Commit ID: {commit_res['commit_id']}")
    print(f"    - Fencing Token: {commit_res['fencing_token']}")
    print(f"    - Entry SHA-256: {commit_res['entry_hash']}")

    intact, commits = replicator.verify_log_integrity()
    print(f"    - Cryptographic Hash Linkage Intact: {intact} (Total Commits: {commits})\n")

    # STAGE 4: Heartbeat Failure Detection & Failover
    print("#" * 70)
    print(" [STAGE 4] Swarm Heartbeat Monitoring & Disconnection Detection")
    print("#" * 70 + "\n")

    # Simulate quiet timeout on SA East node
    nodes[3].last_heartbeat -= 120.0
    failed = coordinator.detect_failures(timeout_seconds=60.0)
    print(f"[*] Heartbeat Scan: Detected {len(failed)} disconnected node(s): {failed}")
    print(f"    - node-sa-east-work Status Updated: {nodes[3].status.value}\n")

    # STAGE 5: Universal Tool Gateway Integration
    print("#" * 70)
    print(" [STAGE 5] Universal Tool Gateway Invocation")
    print("#" * 70 + "\n")

    tool = AurixGlobalSwarmTool(coordinator=coordinator, replicator=replicator)
    req = ToolRequest(
        tool_name="globalswarm_core",
        arguments={"action": "audit_mesh"},
    )
    t_res = tool.execute(req)
    print(f"    Gateway Tool Execution   : {'SUCCESS' if t_res.success else 'FAILED'}")
    print(f"    Tool Identifier          : {tool.name}")
    print(f"    Risk Tier                : {tool.risk_tier.value}")
    print(f"    Total Nodes Monitored    : {t_res.output['total_nodes']}")
    print(f"    Active Healthy Nodes     : {t_res.output['healthy_nodes']}")
    print(f"    Mesh Utilization         : {t_res.output['mesh_utilization_pct']}%")

    elapsed = (time.perf_counter() - start_time) * 1000.0
    print("\n" + "=" * 80)
    print(f" MILESTONE 42 DEMONSTRATION COMPLETED SUCCESSFULLY IN {elapsed:.2f} ms")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    run_demo()
