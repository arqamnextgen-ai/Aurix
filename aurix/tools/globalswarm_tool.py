"""Universal Tool Gateway adapter for Milestone 42: Global Distributed Swarm Coordination."""

from __future__ import annotations

import time
from typing import Any, Dict, Optional

from aurix.security.risk_tiers import RiskTier
from aurix.tools.base import BaseTool, ToolMetadata, ToolRequest, ToolResult, VerificationResult
from aurix.globalswarm.mesh_coordinator import (
    GlobalMeshCoordinator,
    RegionZone,
    NodeRole,
    NodeStatus,
    SwarmNode,
    SwarmTask,
)
from aurix.globalswarm.quorum_state import QuorumStateReplicator


class AurixGlobalSwarmTool(BaseTool):
    """Governed Universal Tool Gateway interface for Global Distributed Swarm Coordination."""

    name = "globalswarm_core"
    description = (
        "Global distributed swarm orchestration, multi-region task scheduling, "
        "and quorum consensus replication across planetary cloud and edge nodes."
    )
    risk_tier = RiskTier.HIGH
    supports_dry_run = True

    def __init__(
        self,
        coordinator: Optional[GlobalMeshCoordinator] = None,
        replicator: Optional[QuorumStateReplicator] = None,
    ) -> None:
        self.coordinator = coordinator or GlobalMeshCoordinator()
        self.replicator = replicator or QuorumStateReplicator()

        # Seed initial multi-region topology if empty
        if not self.coordinator._nodes:
            self._seed_default_topology()

    def _seed_default_topology(self) -> None:
        nodes = [
            SwarmNode("node-us-east-lead", RegionZone.US_EAST_1, NodeRole.LEADER, 25000.0),
            SwarmNode("node-eu-central-coord", RegionZone.EU_CENTRAL_1, NodeRole.COORDINATOR, 20000.0),
            SwarmNode("node-ap-southeast-work", RegionZone.AP_SOUTHEAST_1, NodeRole.COMPUTE_WORKER, 18000.0),
            SwarmNode("node-sa-east-work", RegionZone.SA_EAST_1, NodeRole.COMPUTE_WORKER, 12000.0),
            SwarmNode("node-edge-gateway-01", RegionZone.GLOBAL_EDGE_NODE, NodeRole.EDGE_GATEWAY, 6000.0),
        ]
        for n in nodes:
            self.coordinator.register_node(n)
        self.replicator.set_cluster_membership([n.node_id for n in nodes], leader_id="node-us-east-lead")

    def execute(
        self,
        action: Optional[str] = None,
        request: Optional[ToolRequest] = None,
        dry_run: bool = False,
        **kwargs: Any,
    ) -> ToolResult:
        start_time = time.perf_counter()

        # If a ToolRequest object was provided as first arg or keyword
        if isinstance(action, ToolRequest):
            request = action
            action = None

        params = dict(kwargs)
        if request:
            req_params = getattr(request, "arguments", None) or getattr(request, "parameters", {})
            params.update(req_params)
            dry_run = dry_run or getattr(request, "dry_run", False)

        act = action or params.get("action", "audit_mesh")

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
                verification_result=VerificationResult(verified=True, verified_by="globalswarm_dry_run"),
            )

        if act == "schedule_task":
            task_id = params.get("task_id", "task-default-01")
            required_mips = float(params.get("required_mips", 1500.0))
            pref_reg_str = params.get("preferred_region")
            pref_reg = RegionZone(pref_reg_str) if pref_reg_str else None
            max_lat = float(params.get("max_latency_ms", 200.0))

            task = SwarmTask(
                task_id=task_id,
                required_mips=required_mips,
                preferred_region=pref_reg,
                max_latency_ms=max_lat,
            )
            schedule_res = self.coordinator.schedule_task(task)
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=schedule_res.get("scheduled", False),
                output=schedule_res,
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=schedule_res.get("scheduled", False),
                    verified_by="globalswarm_scheduler",
                    details=schedule_res,
                ),
            )

        elif act == "propose_state":
            key = params.get("key", "global_config_version")
            val = params.get("value", "42.0.0")
            proposer = params.get("proposing_node_id", "node-us-east-lead")
            voters = params.get("acknowledging_nodes", [
                "node-us-east-lead", "node-eu-central-coord", "node-ap-southeast-work"
            ])
            rep_res = self.replicator.propose_state_change(key, val, proposer, voters)
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=rep_res.get("committed", False),
                output=rep_res,
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=rep_res.get("committed", False),
                    verified_by="globalswarm_quorum_engine",
                    details=rep_res,
                ),
            )

        elif act == "audit_mesh":
            topo = self.coordinator.get_mesh_topology()
            int_ok, entry_count = self.replicator.verify_log_integrity()
            topo["commit_log_verified"] = int_ok
            topo["total_commits"] = entry_count
            latency = (time.perf_counter() - start_time) * 1000.0
            return ToolResult(
                success=True,
                output=topo,
                execution_time_ms=latency,
                verification_result=VerificationResult(
                    verified=True,
                    verified_by="globalswarm_topology_auditor",
                    details={"total_nodes": topo["total_nodes"], "quorum_size": self.replicator.quorum_size},
                ),
            )

        latency = (time.perf_counter() - start_time) * 1000.0
        return ToolResult(
            success=False,
            output=None,
            error=f"Unknown action '{act}'",
            execution_time_ms=latency,
            verification_result=VerificationResult(verified=False, verified_by="globalswarm_core"),
        )
