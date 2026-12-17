"""Unit tests for Milestone 47: Planetary Autonomous Swarm Brain & Consensus Mesh."""

import pytest

from aurix.swarmbrain.planetary_mesh import (
    MeshTopologyTier,
    DistributedKVCacheShard,
    PlanetarySwarmBrainMesh,
)
from aurix.swarmbrain.neural_consensus import (
    ConsensusPhase,
    NeuralConsensusCertificate,
    ByzantineFaultTolerantNeuralConsensus,
)
from aurix.tools.swarmbrain_tool import AurixSwarmBrainTool
from aurix.tools.base import ToolRequest


def test_planetary_mesh_topology_and_tier_distribution():
    """Verifies that the mesh manages a 10,000+ node multi-tier hierarchy."""
    mesh = PlanetarySwarmBrainMesh("test-mesh")
    assert mesh.total_nodes >= 10000

    status = mesh.get_mesh_status()
    assert status["total_planetary_nodes"] >= 10000
    assert status["tier_distribution"]["planetary_core"] == 12
    assert status["tier_distribution"]["embedded_device"] == 7600

    # Scale metropolitan tier
    mesh.update_tier_scale(MeshTopologyTier.METROPOLITAN_EDGE, 3000)
    assert mesh.total_nodes == 12 + 240 + 3000 + 7600


def test_distributed_kv_cache_sharding_and_hashing():
    """Verifies partitioning of attention KV-cache into compressed P2P micro-shards."""
    mesh = PlanetarySwarmBrainMesh("test-mesh")
    shards = mesh.shard_and_distribute_kv_cache(context_tokens=128000, compression_ratio=4.0)

    assert len(shards) >= 8
    assert shards[0].shard_id == "kv-shard-001"
    assert shards[0].compressed_size_kb > 0.0
    assert len(shards[0].shard_hash) == 16
    assert len(shards[0].holder_node_ids) == 3


def test_gossip_weight_delta_broadcasting():
    """Verifies sub-50ms peer-to-peer gossip delta propagation across nodes."""
    mesh = PlanetarySwarmBrainMesh("test-mesh")
    res = mesh.broadcast_gossip_weight_delta(
        model_family="aurix_vector",
        adapter_hash="chk-lora-v47-optimal",
        delta_size_mb=12.0,
    )

    assert res["transaction_id"].startswith("gossip-tx-")
    assert res["nodes_reached"] == mesh.total_nodes
    assert res["propagation_latency_ms"] < 50.0
    assert res["bandwidth_saved_p2p_pct"] > 70.0


def test_byzantine_fault_tolerant_neural_consensus_success():
    """Verifies 3-phase BFT agreement under fully honest participating nodes."""
    consensus = ByzantineFaultTolerantNeuralConsensus(cluster_nodes_count=100)
    # 100 nodes => max f = 33 byzantine faults, quorum threshold = 67
    assert consensus.max_byzantine_faults == 33
    assert consensus.quorum_threshold == 67

    cert = consensus.execute_consensus_round(
        round_id="bft-round-honest-01",
        neural_state_payload={"weights_version": "47.1.0", "loss": 0.041},
    )

    assert cert.status == ConsensusPhase.COMMITTED
    assert cert.commit_votes == 100
    assert cert.certificate_signature.startswith("BFT-SIG-")
    assert consensus.verify_certificate(cert) is True


def test_byzantine_fault_tolerant_neural_consensus_tolerates_adversaries():
    """Verifies that BFT consensus successfully commits despite presence of up to f Byzantine nodes."""
    consensus = ByzantineFaultTolerantNeuralConsensus(cluster_nodes_count=100)
    # Inject 25 simulated adversarial nodes (less than f=33 threshold)
    adversary_nodes = [f"malicious-node-{i}" for i in range(25)]

    cert = consensus.execute_consensus_round(
        round_id="bft-round-byzantine-01",
        neural_state_payload={"weights_version": "47.1.0", "loss": 0.041},
        simulated_byzantine_nodes=adversary_nodes,
    )

    # 100 - 25 = 75 honest votes >= 67 threshold => consensus passes
    assert cert.status == ConsensusPhase.COMMITTED
    assert cert.commit_votes == 75
    assert len(cert.poisoned_nodes_detected) == 25
    assert consensus.verify_certificate(cert) is True


def test_universal_tool_gateway_swarmbrain_adapter():
    """Verifies Universal Tool Gateway execution for swarmbrain_core."""
    tool = AurixSwarmBrainTool()

    # Dry-run
    dry_req = ToolRequest(tool_name="swarmbrain_core", arguments={"action": "full_planetary_sync_cycle"}, dry_run=True)
    dry_res = tool.execute(dry_req)
    assert dry_res.success is True
    assert dry_res.output["status"] == "DRY_RUN_PERMITTED"

    # Full sync cycle
    sync_req = ToolRequest(tool_name="swarmbrain_core", arguments={"action": "full_planetary_sync_cycle"})
    sync_res = tool.execute(sync_req)
    assert sync_res.success is True
    assert sync_res.output["cycle_status"] == "PLANETARY_SWARM_SYNC_SUCCESS"
    assert sync_res.output["mesh_nodes_participating"] >= 10000
    assert sync_res.output["bft_commit_votes"] >= 67
    assert sync_res.output["consensus_certificate"].startswith("BFT-SIG-")
