#!/usr/bin/env python3
"""Milestone 47 Demonstration Script: Planetary Autonomous Swarm Brain & Consensus Mesh.

Demonstrates hierarchical 10,000+ node planetary neural mesh, distributed attention KV-cache sharding,
sub-50ms peer-to-peer gossip delta dissemination, and Byzantine fault-tolerant (PBFT) consensus.
"""

from __future__ import annotations

import os
import sys
import time

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from aurix.swarmbrain.planetary_mesh import PlanetarySwarmBrainMesh, MeshTopologyTier
from aurix.swarmbrain.neural_consensus import ByzantineFaultTolerantNeuralConsensus
from aurix.tools.swarmbrain_tool import AurixSwarmBrainTool
from aurix.tools.base import ToolRequest


def run_demo() -> None:
    start_time = time.perf_counter()
    print("\n" + "=" * 80)
    print(" AURIX MILESTONE 47: PLANETARY SWARM BRAIN & NEURAL CONSENSUS MESH")
    print("=" * 80 + "\n")

    # STAGE 1: Planetary Swarm Brain Topology
    print("#" * 70)
    print(" [STAGE 1] Planetary Swarm Brain Topology: 10,000+ Node Hierarchy")
    print("#" * 70 + "\n")

    mesh = PlanetarySwarmBrainMesh("planetary-brain-alpha")
    status = mesh.get_mesh_status()
    print(f"[*] Mesh Identifier       : {status['mesh_name']}")
    print(f"    - Total Planetary Nodes: {status['total_planetary_nodes']:,} nodes")
    print(f"    - Topological Tier Breakdown:")
    for tier, count in status["tier_distribution"].items():
        print(f"      [{tier:<24}] -> {count:>6,} active nodes")

    # STAGE 2: Distributed KV-Cache Sharding
    print("\n" + "#" * 70)
    print(" [STAGE 2] Distributed Attention KV-Cache Sharding & Compression")
    print("#" * 70 + "\n")

    shards = mesh.shard_and_distribute_kv_cache(context_tokens=128000, compression_ratio=4.2)
    print(f"[*] Attention Context Sharded: 128,000 tokens into {len(shards)} P2P micro-partitions")
    for s in shards[:4]:
        print(f"    Shard [{s.shard_id}] -> Tokens: {s.token_start}..{s.token_end} | Size: {s.compressed_size_kb} KB | Hash: {s.shard_hash} | Replicas: {len(s.holder_node_ids)}")

    # STAGE 3: Peer-to-Peer Gossip Weight Delta Dissemination
    print("\n" + "#" * 70)
    print(" [STAGE 3] Sub-50ms Planetary P2P Gossip Weight Delta Dissemination")
    print("#" * 70 + "\n")

    gossip_tx = mesh.broadcast_gossip_weight_delta(
        model_family="aurix_quanta",
        adapter_hash="chk-adapter-v47-fp16",
        delta_size_mb=18.5,
    )
    print(f"[*] Gossip Transaction ID : {gossip_tx['transaction_id']}")
    print(f"    - Target Model Family  : {gossip_tx['model_family']}")
    print(f"    - Delta Payload Size   : {gossip_tx['delta_size_mb']} MB")
    print(f"    - Nodes Reached        : {gossip_tx['nodes_reached']:,} nodes")
    print(f"    - Propagation Latency  : {gossip_tx['propagation_latency_ms']} ms")
    print(f"    - P2P Bandwidth Saved  : {gossip_tx['bandwidth_saved_p2p_pct']}% compared to central ingress")

    # STAGE 4: Byzantine Fault-Tolerant Neural Consensus
    print("\n" + "#" * 70)
    print(" [STAGE 4] Byzantine Fault-Tolerant Neural Consensus (f < N/3)")
    print("#" * 70 + "\n")

    consensus = ByzantineFaultTolerantNeuralConsensus(cluster_nodes_count=100)
    print(f"[*] BFT Quorum Parameters  : 100 voting nodes | Max Byzantine Faults Allowed: {consensus.max_byzantine_faults}")
    print(f"    - Supermajority Quorum : {consensus.quorum_threshold} honest commits required")

    # Simulate adversarial poisoning injection
    adversary_nodes = [f"adversary-node-{i:02d}" for i in range(20)]
    print(f"    - Adversarial Injection: Simulating {len(adversary_nodes)} malicious nodes injecting poisoned weights...")

    cert = consensus.execute_consensus_round(
        round_id="bft-planetary-round-4701",
        neural_state_payload={"routing_state": "CONVERGED", "global_gradient_norm": 0.012},
        simulated_byzantine_nodes=adversary_nodes,
    )

    print(f"\n[+] Consensus Round Result : {cert.status.value.upper()}")
    print(f"    - Commit Votes Received: {cert.commit_votes} / 100 nodes (Threshold: {consensus.quorum_threshold})")
    print(f"    - Byzantine Nodes Quarantined: {len(cert.poisoned_nodes_detected)} rogue nodes")
    print(f"    - Certificate Signature: {cert.certificate_signature}")
    print(f"    - Cryptographic Proof  : Verified = {consensus.verify_certificate(cert)}")

    # STAGE 5: Universal Tool Gateway Integration
    print("\n" + "#" * 70)
    print(" [STAGE 5] Universal Tool Gateway Invocation: Full Planetary Sync")
    print("#" * 70 + "\n")

    tool = AurixSwarmBrainTool(mesh=mesh, consensus=consensus)
    req = ToolRequest(tool_name="swarmbrain_core", arguments={"action": "full_planetary_sync_cycle"})
    tool_res = tool.execute(req)

    print(f"    Gateway Tool Execution : {'SUCCESS' if tool_res.success else 'FAILED'}")
    print(f"    Tool Identifier        : {tool.name}")
    print(f"    Risk Tier              : {tool.risk_tier.value}")
    print(f"    Sync Status            : {tool_res.output['cycle_status']}")
    print(f"    Nodes In Synchrony     : {tool_res.output['mesh_nodes_participating']:,}")
    print(f"    Execution Latency      : {tool_res.execution_time_ms:.2f} ms")

    elapsed = (time.perf_counter() - start_time) * 1000.0
    print("\n" + "=" * 80)
    print(f" MILESTONE 47 DEMONSTRATION COMPLETED SUCCESSFULLY IN {elapsed:.2f} ms")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    run_demo()
