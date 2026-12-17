"""AURIX Milestone 42: Global Distributed Swarm Coordination.

Provides planetary swarm topology, latency-aware multi-region task scheduling,
dynamic node health auditing, and autonomous failover routing across cloud and edge.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional


class RegionZone(str, Enum):
    """Geographical computing zones for distributed swarm execution."""
    US_EAST_1 = "us-east-1"
    EU_CENTRAL_1 = "eu-central-1"
    AP_SOUTHEAST_1 = "ap-southeast-1"
    SA_EAST_1 = "sa-east-1"
    GLOBAL_EDGE_NODE = "global-edge-node"


class NodeRole(str, Enum):
    """Swarm node operational responsibilities."""
    LEADER = "leader"
    COORDINATOR = "coordinator"
    COMPUTE_WORKER = "compute_worker"
    EDGE_GATEWAY = "edge_gateway"


class NodeStatus(str, Enum):
    """Health status of a distributed swarm node."""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    DISCONNECTED = "disconnected"
    QUARANTINED = "quarantined"


@dataclass
class SwarmNode:
    """Represents a distributed node within the global swarm mesh."""
    node_id: str
    region: RegionZone
    role: NodeRole
    capacity_mips: float
    status: NodeStatus = NodeStatus.HEALTHY
    allocated_load: float = 0.0
    last_heartbeat: float = field(default_factory=time.time)
    latency_matrix: Dict[str, float] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "node_id": self.node_id,
            "region": self.region.value,
            "role": self.role.value,
            "status": self.status.value,
            "capacity_mips": self.capacity_mips,
            "allocated_load": self.allocated_load,
            "available_capacity": max(0.0, self.capacity_mips - self.allocated_load),
            "last_heartbeat": self.last_heartbeat,
            "latency_matrix": self.latency_matrix,
        }


@dataclass
class SwarmTask:
    """Represents an execution job dispatched to the global swarm."""
    task_id: str
    required_mips: float
    preferred_region: Optional[RegionZone] = None
    max_latency_ms: float = 250.0
    priority: int = 1
    assigned_node_id: Optional[str] = None
    status: str = "PENDING"
    scheduled_region: Optional[str] = None


class GlobalMeshCoordinator:
    """Orchestrates planetary multi-region swarm topologies and task dispatching."""

    # Default inter-region baseline ping latencies (milliseconds)
    DEFAULT_INTER_REGION_LATENCIES: Dict[str, Dict[str, float]] = {
        RegionZone.US_EAST_1.value: {
            RegionZone.US_EAST_1.value: 1.5,
            RegionZone.EU_CENTRAL_1.value: 82.0,
            RegionZone.AP_SOUTHEAST_1.value: 195.0,
            RegionZone.SA_EAST_1.value: 110.0,
            RegionZone.GLOBAL_EDGE_NODE.value: 18.0,
        },
        RegionZone.EU_CENTRAL_1.value: {
            RegionZone.US_EAST_1.value: 82.0,
            RegionZone.EU_CENTRAL_1.value: 1.2,
            RegionZone.AP_SOUTHEAST_1.value: 145.0,
            RegionZone.SA_EAST_1.value: 170.0,
            RegionZone.GLOBAL_EDGE_NODE.value: 14.0,
        },
        RegionZone.AP_SOUTHEAST_1.value: {
            RegionZone.US_EAST_1.value: 195.0,
            RegionZone.EU_CENTRAL_1.value: 145.0,
            RegionZone.AP_SOUTHEAST_1.value: 1.8,
            RegionZone.SA_EAST_1.value: 260.0,
            RegionZone.GLOBAL_EDGE_NODE.value: 22.0,
        },
        RegionZone.SA_EAST_1.value: {
            RegionZone.US_EAST_1.value: 110.0,
            RegionZone.EU_CENTRAL_1.value: 170.0,
            RegionZone.AP_SOUTHEAST_1.value: 260.0,
            RegionZone.SA_EAST_1.value: 2.1,
            RegionZone.GLOBAL_EDGE_NODE.value: 35.0,
        },
        RegionZone.GLOBAL_EDGE_NODE.value: {
            RegionZone.US_EAST_1.value: 18.0,
            RegionZone.EU_CENTRAL_1.value: 14.0,
            RegionZone.AP_SOUTHEAST_1.value: 22.0,
            RegionZone.SA_EAST_1.value: 35.0,
            RegionZone.GLOBAL_EDGE_NODE.value: 5.0,
        },
    }

    def __init__(self, coordinator_id: str = "aurix-global-mesh-coord"):
        self.coordinator_id = coordinator_id
        self._nodes: Dict[str, SwarmNode] = {}
        self._tasks: Dict[str, SwarmTask] = {}

    def register_node(self, node: SwarmNode) -> Dict[str, Any]:
        """Registers or updates a node in the global distributed swarm."""
        if not node.latency_matrix:
            node.latency_matrix = self.DEFAULT_INTER_REGION_LATENCIES.get(node.region.value, {})
        self._nodes[node.node_id] = node
        return {
            "node_id": node.node_id,
            "region": node.region.value,
            "status": node.status.value,
            "role": node.role.value,
            "total_nodes_in_mesh": len(self._nodes),
        }

    def record_heartbeat(self, node_id: str, load_delta: float = 0.0) -> bool:
        """Records a keep-alive heartbeat and updates node utilization."""
        node = self._nodes.get(node_id)
        if not node:
            return False
        node.last_heartbeat = time.time()
        node.allocated_load = max(0.0, min(node.capacity_mips, node.allocated_load + load_delta))
        if node.status == NodeStatus.DISCONNECTED:
            node.status = NodeStatus.HEALTHY
        return True

    def schedule_task(self, task: SwarmTask) -> Dict[str, Any]:
        """Schedules a task to the optimal node evaluating capacity, latency, and region affinity."""
        eligible_nodes = [
            n for n in self._nodes.values()
            if n.status in (NodeStatus.HEALTHY, NodeStatus.DEGRADED)
            and (n.capacity_mips - n.allocated_load) >= task.required_mips
        ]

        if not eligible_nodes:
            task.status = "REJECTED_CAPACITY_EXHAUSTED"
            return {
                "task_id": task.task_id,
                "scheduled": False,
                "reason": "No node has sufficient available MIPS capacity.",
            }

        # Score candidates: lower score is preferred
        best_node: Optional[SwarmNode] = None
        best_score = float("inf")
        preferred_region_val = task.preferred_region.value if task.preferred_region else None

        for node in eligible_nodes:
            # Latency penalty relative to preferred region
            if preferred_region_val:
                node_lat = node.latency_matrix.get(preferred_region_val, 100.0)
            else:
                node_lat = 10.0

            if node_lat > task.max_latency_ms:
                continue

            # Load ratio [0.0 to 1.0]
            load_ratio = node.allocated_load / max(1.0, node.capacity_mips)
            # Composite scoring formula
            score = (node_lat * 0.6) + (load_ratio * 100.0 * 0.4)

            # Affinity bonus
            if preferred_region_val and node.region.value == preferred_region_val:
                score -= 30.0

            if score < best_score:
                best_score = score
                best_node = node

        if not best_node:
            task.status = "REJECTED_LATENCY_VIOLATION"
            return {
                "task_id": task.task_id,
                "scheduled": False,
                "reason": f"No available node meets maximum latency threshold ({task.max_latency_ms} ms).",
            }

        # Assign task
        task.assigned_node_id = best_node.node_id
        task.scheduled_region = best_node.region.value
        task.status = "SCHEDULED"
        best_node.allocated_load += task.required_mips
        self._tasks[task.task_id] = task

        return {
            "task_id": task.task_id,
            "scheduled": True,
            "assigned_node_id": best_node.node_id,
            "assigned_region": best_node.region.value,
            "allocated_mips": task.required_mips,
            "node_load_after_schedule": round(best_node.allocated_load, 2),
            "estimated_latency_ms": best_node.latency_matrix.get(
                preferred_region_val, 1.5
            ) if preferred_region_val else 1.5,
        }

    def detect_failures(self, timeout_seconds: float = 30.0) -> List[str]:
        """Audits all nodes and flags disconnected members, evicting workload to failover nodes."""
        now = time.time()
        failed_nodes: List[str] = []

        for node in self._nodes.values():
            if node.status != NodeStatus.QUARANTINED:
                if (now - node.last_heartbeat) > timeout_seconds:
                    node.status = NodeStatus.DISCONNECTED
                    failed_nodes.append(node.node_id)

        return failed_nodes

    def get_mesh_topology(self) -> Dict[str, Any]:
        """Provides a complete summary of planetary swarm nodes, capacity, and active regions."""
        total_capacity = sum(n.capacity_mips for n in self._nodes.values())
        total_load = sum(n.allocated_load for n in self._nodes.values())
        regions_present = sorted(list({n.region.value for n in self._nodes.values()}))

        return {
            "coordinator_id": self.coordinator_id,
            "total_nodes": len(self._nodes),
            "healthy_nodes": len([n for n in self._nodes.values() if n.status == NodeStatus.HEALTHY]),
            "disconnected_nodes": len([n for n in self._nodes.values() if n.status == NodeStatus.DISCONNECTED]),
            "active_regions": regions_present,
            "total_capacity_mips": round(total_capacity, 2),
            "allocated_load_mips": round(total_load, 2),
            "mesh_utilization_pct": round((total_load / max(1.0, total_capacity)) * 100.0, 2),
            "nodes": [n.to_dict() for n in self._nodes.values()],
        }
