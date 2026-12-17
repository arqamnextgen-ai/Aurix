"""Digital Twin Environment for Aurix Pre-Execution Simulation.

Provides isolated high-fidelity virtual representation of infrastructure,
services, configurations, and dependencies with zero-risk branching and snapshots.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
import copy
import uuid


class ServiceHealth(str, Enum):
    """Health states of simulated digital twin services."""
    HEALTHY = "HEALTHY"
    DEGRADED = "DEGRADED"
    FAILED = "FAILED"
    MAINTENANCE = "MAINTENANCE"


@dataclass
class TwinService:
    """A virtualized service or component in the digital twin."""
    service_id: str
    name: str
    version: str = "v1.0.0"
    replicas: int = 2
    status: ServiceHealth = ServiceHealth.HEALTHY
    latency_p95_ms: float = 35.0
    error_rate: float = 0.001
    env_vars: Dict[str, str] = field(default_factory=dict)
    dependencies: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "service_id": self.service_id,
            "name": self.name,
            "version": self.version,
            "replicas": self.replicas,
            "status": self.status.value,
            "latency_p95_ms": self.latency_p95_ms,
            "error_rate": self.error_rate,
            "env_vars": self.env_vars,
            "dependencies": self.dependencies,
        }


class DigitalTwinEnvironment:
    """Synchronized digital twin environment supporting branching, snapshots, and mutation."""

    def __init__(self, twin_id: Optional[str] = None, name: str = "production-clone"):
        self.twin_id = twin_id or f"twin-{uuid.uuid4().hex[:8]}"
        self.name = name
        self.created_at = datetime.now(timezone.utc).isoformat()
        self.services: Dict[str, TwinService] = {}
        self.config_flags: Dict[str, Any] = {}
        self._snapshots: Dict[str, Dict[str, Any]] = {}

    def register_service(self, service: TwinService) -> TwinService:
        """Registers a service into the digital twin."""
        self.services[service.service_id] = service
        return service

    def get_service(self, service_id: str) -> Optional[TwinService]:
        """Retrieves a service by ID."""
        return self.services.get(service_id)

    def set_config_flag(self, key: str, value: Any) -> None:
        """Sets a configuration or feature flag in the digital twin."""
        self.config_flags[key] = value

    def fork(self, branch_name: str) -> "DigitalTwinEnvironment":
        """Creates an isolated child branch of this environment for What-If counterfactual testing."""
        child = DigitalTwinEnvironment(
            twin_id=f"fork-{uuid.uuid4().hex[:8]}",
            name=f"{self.name}::{branch_name}",
        )
        child.services = {s_id: copy.deepcopy(svc) for s_id, svc in self.services.items()}
        child.config_flags = copy.deepcopy(self.config_flags)
        return child

    def create_snapshot(self, snapshot_name: str) -> str:
        """Saves a named checkpoint snapshot of current digital twin state."""
        self._snapshots[snapshot_name] = {
            "services": copy.deepcopy(self.services),
            "config_flags": copy.deepcopy(self.config_flags),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        return snapshot_name

    def restore_snapshot(self, snapshot_name: str) -> bool:
        """Restores the digital twin to a previously saved checkpoint snapshot."""
        if snapshot_name not in self._snapshots:
            return False
        snap = self._snapshots[snapshot_name]
        self.services = copy.deepcopy(snap["services"])
        self.config_flags = copy.deepcopy(snap["config_flags"])
        return True

    def get_topology_summary(self) -> Dict[str, Any]:
        """Returns topology statistics and health summary."""
        healthy_count = sum(1 for s in self.services.values() if s.status == ServiceHealth.HEALTHY)
        degraded_count = sum(1 for s in self.services.values() if s.status == ServiceHealth.DEGRADED)
        failed_count = sum(1 for s in self.services.values() if s.status == ServiceHealth.FAILED)

        return {
            "twin_id": self.twin_id,
            "name": self.name,
            "total_services": len(self.services),
            "health_distribution": {
                "HEALTHY": healthy_count,
                "DEGRADED": degraded_count,
                "FAILED": failed_count,
            },
            "services": [s.to_dict() for s in self.services.values()],
            "config_flags": self.config_flags,
            "available_snapshots": list(self._snapshots.keys()),
        }
