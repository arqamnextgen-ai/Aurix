"""Cloud Infrastructure Virtual Shadow.

Maintains live multi-cloud virtual state modeling compute clusters,
Kubernetes deployments, databases, and network topologies.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
import uuid


class CloudProvider(str, Enum):
    """Supported cloud infrastructure providers."""
    AWS = "AWS"
    GCP = "GCP"
    AZURE = "AZURE"
    KUBERNETES = "KUBERNETES"
    ON_PREM_FLEET = "ON_PREM_FLEET"


class ResourceType(str, Enum):
    """Types of tracked infrastructure assets."""
    COMPUTE_NODE = "COMPUTE_NODE"
    K8S_POD = "K8S_POD"
    MANAGED_DATABASE = "MANAGED_DATABASE"
    STORAGE_BUCKET = "STORAGE_BUCKET"
    LOAD_BALANCER = "LOAD_BALANCER"


@dataclass
class CloudResource:
    """A virtualized resource in the cloud infrastructure shadow."""
    resource_id: str
    name: str
    provider: CloudProvider
    resource_type: ResourceType
    region: str
    status: str = "RUNNING"
    cost_per_hour_usd: float = 0.15
    cpu_utilization_pct: float = 24.5
    memory_utilization_pct: float = 42.0
    tags: Dict[str, str] = field(default_factory=dict)
    last_synced: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "resource_id": self.resource_id,
            "name": self.name,
            "provider": self.provider.value,
            "resource_type": self.resource_type.value,
            "region": self.region,
            "status": self.status,
            "cost_per_hour_usd": round(self.cost_per_hour_usd, 3),
            "cpu_utilization_pct": round(self.cpu_utilization_pct, 1),
            "memory_utilization_pct": round(self.memory_utilization_pct, 1),
            "tags": self.tags,
            "last_synced": self.last_synced,
        }


class CloudInfrastructureShadow:
    """Continuous virtual reflection of deployed multi-cloud infrastructure."""

    def __init__(self, shadow_id: str = "cloud-shadow-prod"):
        self.shadow_id = shadow_id
        self._resources: Dict[str, CloudResource] = {}
        self._init_baseline_resources()

    def _init_baseline_resources(self) -> None:
        """Initializes baseline cloud infrastructure topology."""
        defaults = [
            CloudResource(
                resource_id="aws-i-0e82f1b0a",
                name="k8s-worker-gpu-01",
                provider=CloudProvider.AWS,
                resource_type=ResourceType.COMPUTE_NODE,
                region="us-east-1",
                cost_per_hour_usd=0.95,
                cpu_utilization_pct=45.0,
            ),
            CloudResource(
                resource_id="gcp-db-aurix-meta",
                name="postgres-metadata-cluster",
                provider=CloudProvider.GCP,
                resource_type=ResourceType.MANAGED_DATABASE,
                region="us-central1",
                cost_per_hour_usd=0.45,
                cpu_utilization_pct=18.5,
            ),
            CloudResource(
                resource_id="k8s-pod-gateway-7x9q",
                name="gateway-api-replica-01",
                provider=CloudProvider.KUBERNETES,
                resource_type=ResourceType.K8S_POD,
                region="cluster-edge",
                cost_per_hour_usd=0.08,
                cpu_utilization_pct=12.0,
            ),
        ]
        for r in defaults:
            self._resources[r.resource_id] = r

    def register_resource(
        self,
        name: str,
        provider: CloudProvider,
        resource_type: ResourceType,
        region: str = "us-east-1",
        cost_per_hour: float = 0.20,
    ) -> CloudResource:
        """Registers a newly discovered cloud resource."""
        res_id = f"{provider.value.lower()}-{uuid.uuid4().hex[:8]}"
        resource = CloudResource(
            resource_id=res_id,
            name=name,
            provider=provider,
            resource_type=resource_type,
            region=region,
            cost_per_hour_usd=cost_per_hour,
        )
        self._resources[res_id] = resource
        return resource

    def update_telemetry(self, resource_id: str, cpu_pct: float, mem_pct: float, status: str = "RUNNING") -> bool:
        """Updates live utilization telemetry for a resource."""
        res = self._resources.get(resource_id)
        if not res:
            return False
        res.cpu_utilization_pct = cpu_pct
        res.memory_utilization_pct = mem_pct
        res.status = status
        res.last_synced = datetime.now(timezone.utc).isoformat()
        return True

    def get_topology_summary(self) -> Dict[str, Any]:
        """Returns structured topology summary of the cloud shadow."""
        total_cost = sum(r.cost_per_hour_usd for r in self._resources.values())
        return {
            "shadow_id": self.shadow_id,
            "total_resources": len(self._resources),
            "estimated_burn_rate_usd_hr": round(total_cost, 2),
            "monthly_projected_usd": round(total_cost * 24 * 30, 2),
            "resources": [r.to_dict() for r in self._resources.values()],
        }
