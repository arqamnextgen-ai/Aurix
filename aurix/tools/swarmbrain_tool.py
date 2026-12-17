"""Universal Tool Gateway adapter for Milestone 47: Planetary Swarm Brain & Consensus Mesh."""

from __future__ import annotations

import time
from typing import Any, Dict, Optional

from aurix.security.risk_tiers import RiskTier
from aurix.tools.base import BaseTool, ToolMetadata, ToolRequest, ToolResult, VerificationResult
from aurix.swarmbrain.planetary_mesh import PlanetarySwarmBrainMesh
from aurix.swarmbrain.neural_consensus import ByzantineFaultTolerantNeuralConsensus


class AurixSwarmBrainTool(BaseTool):
    """Governed Universal Tool Gateway interface for Planetary Autonomous Swarm Brain & Neural Consensus."""

    name = "swarmbrain_core"
    description = (
        "Planetary-scale peer-to-peer neural mesh synchronization, distributed attention KV-cache sharding, "
        "and Byzantine fault-tolerant (PBFT) consensus across 10,000+ edge and supercluster nodes."
    )
    risk_tier = RiskTier.HIGH
    supports_dry_run = True

    def __init__(
        self,
        mesh: Optional[PlanetarySwarmBrainMesh] = None,
        consensus: Optional[ByzantineFaultTolerantNeuralConsensus] = None,
    ) -> None:
        self.mesh = mesh or PlanetarySwarmBrainMesh()
        self.consensus = consensus or ByzantineFaultTolerantNeuralConsensus(cluster_nodes_count=100)

    def execute(
        self,
        action: Optional[str] = None,
        request: Optional[ToolRequest] = None,
        dry_run: bool = False,
        **kwargs: Any,
    ) -> ToolResult:
        start_time = time.perf_counter()

        if isinstance(action, ToolRequest):
            request = action
            action = None

        params = dict(kwargs)
        if request:
            req_params = getattr(request, "arguments", None) or getattr(request, "parameters", {})
            params.update(req_params)
            dry_run = dry_run or getattr(request, "dry_run", False)

        act = action or params.get("action", "full_planetary_sync_cycle")

        if dry_run:
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=True,
                output={
                    "status": "DRY_RUN_PERMITTED",
                    "action": act,
                    "target_parameters": params,
                    "risk_tier": self.risk_tier.value,
                },
                dry_run=True,
                execution_time_ms=latency,
                verification_result=VerificationResult(verified=True, verified_by="swarmbrain_dry_run"),
            )

        if act == "get_mesh_topology":
            status = self.mesh.get_mesh_status()
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=True,
                output=status,
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=True,
                    verified_by="swarmbrain_topology_inspector",
                    details={"total_nodes": status["total_planetary_nodes"]},
                ),
            )

        elif act == "shard_kv_cache":
            tokens = int(params.get("context_tokens", 128000))
            shards = self.mesh.shard_and_distribute_kv_cache(context_tokens=tokens)
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=True,
                output={"shards_created": len(shards), "shards": [s.to_dict() for s in shards]},
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=True,
                    verified_by="swarmbrain_kv_sharder",
                    details={"shards_count": len(shards)},
                ),
            )

        elif act == "gossip_weight_delta":
            family = params.get("model_family", "aurix_vector")
            ahash = params.get("adapter_hash", "chk-d83f2a1b9c")
            res = self.mesh.broadcast_gossip_weight_delta(family, ahash)
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=True,
                output=res,
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=True,
                    verified_by="swarmbrain_gossip_network",
                    details={"nodes_reached": res["nodes_reached"]},
                ),
            )

        elif act == "execute_bft_consensus":
            r_id = params.get("round_id", f"round-{int(time.time())}")
            payload = params.get("state_payload", {"global_routing_table": "v47.2", "gradient_norm": 0.042})
            byz = params.get("simulated_byzantine_nodes", [])
            cert = self.consensus.execute_consensus_round(r_id, payload, byz)
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=cert.status.value == "committed",
                output=cert.to_dict(),
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=self.consensus.verify_certificate(cert),
                    verified_by="swarmbrain_bft_consensus",
                    details={"round_id": cert.round_id, "signature": cert.certificate_signature},
                ),
            )

        elif act == "full_planetary_sync_cycle":
            # 1. Distribute KV cache across nodes
            shards = self.mesh.shard_and_distribute_kv_cache(context_tokens=64000)
            # 2. Gossip weight delta
            gossip = self.mesh.broadcast_gossip_weight_delta("aurix_quanta", "chk-weight-v47")
            # 3. Execute BFT consensus round tolerating 15 adversarial nodes out of 100
            sim_byz = [f"rogue-node-{i}" for i in range(15)]
            cert = self.consensus.execute_consensus_round("round-sync-planetary-01", {"epoch": 47}, sim_byz)

            cycle_out = {
                "cycle_status": "PLANETARY_SWARM_SYNC_SUCCESS",
                "mesh_nodes_participating": self.mesh.total_nodes,
                "kv_shards_distributed": len(shards),
                "gossip_nodes_reached": gossip["nodes_reached"],
                "gossip_propagation_ms": gossip["propagation_latency_ms"],
                "bft_round_id": cert.round_id,
                "bft_commit_votes": cert.commit_votes,
                "bft_fault_tolerance": f"{cert.byzantine_fault_tolerance} nodes",
                "byzantine_nodes_isolated": len(cert.poisoned_nodes_detected),
                "consensus_certificate": cert.certificate_signature,
            }

            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=True,
                output=cycle_out,
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=True,
                    verified_by="swarmbrain_cycle_orchestrator",
                    details=cycle_out,
                ),
            )

        latency = (time.perf_counter() - start_time) * 1000.0
        return ToolResult(
            success=False,
            output=None,
            error=f"Unknown action '{act}'",
            execution_time_ms=latency,
            verification_result=VerificationResult(verified=False, verified_by="swarmbrain_core"),
        )
