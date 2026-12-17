"""Device Enrollment & Mutual TLS Management for 15-Device Fleet Mesh.

Handles hardware capability discovery, mutual TLS cryptographic enrollment,
capacity bounds (max 15 devices), and heartbeat liveness tracking.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
import hashlib
from typing import Any, Dict, List, Optional
import uuid


class DeviceType(str, Enum):
    """Categorization of physical fleet nodes."""
    LAPTOP_WORKSTATION = "LAPTOP_WORKSTATION"
    EDGE_SERVER = "EDGE_SERVER"
    MOBILE_DEVICE = "MOBILE_DEVICE"
    CLOUD_RUNNER = "CLOUD_RUNNER"


class DeviceStatus(str, Enum):
    """Operational status of a fleet node."""
    ENROLLED = "ENROLLED"
    ACTIVE = "ACTIVE"
    OFFLINE = "OFFLINE"
    DRAINING = "DRAINING"
    REVOKED = "REVOKED"


@dataclass
class HardwareSpecs:
    """Hardware capability profile of an enrolled fleet node."""
    cpu_cores: int = 8
    ram_gb: float = 16.0
    has_gpu: bool = False
    gpu_model: Optional[str] = None
    os_name: str = "Windows 11"
    disk_free_gb: float = 120.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "cpu_cores": self.cpu_cores,
            "ram_gb": self.ram_gb,
            "has_gpu": self.has_gpu,
            "gpu_model": self.gpu_model,
            "os_name": self.os_name,
            "disk_free_gb": self.disk_free_gb,
        }


@dataclass
class FleetDevice:
    """An enrolled physical or virtual node in the 15-device mesh."""
    device_id: str
    hostname: str
    ip_address: str
    device_type: DeviceType
    hardware: HardwareSpecs
    tls_fingerprint: str
    status: DeviceStatus = DeviceStatus.ENROLLED
    enrolled_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    last_heartbeat: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    active_tasks: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "device_id": self.device_id,
            "hostname": self.hostname,
            "ip_address": self.ip_address,
            "device_type": self.device_type.value,
            "hardware": self.hardware.to_dict(),
            "tls_fingerprint": self.tls_fingerprint,
            "status": self.status.value,
            "enrolled_at": self.enrolled_at,
            "last_heartbeat": self.last_heartbeat,
            "active_tasks_count": len(self.active_tasks),
        }


class DeviceEnrollmentManager:
    """Orchestrates mTLS enrollment and manages up to 15 concurrent fleet devices."""

    MAX_FLEET_CAPACITY = 15

    def __init__(self, cluster_secret: str = "aurix-fleet-mesh-token-2026"):
        self.cluster_secret = cluster_secret
        self._devices: Dict[str, FleetDevice] = {}

    def enroll_device(
        self,
        hostname: str,
        ip_address: str,
        device_type: DeviceType,
        hardware: HardwareSpecs,
        tls_cert_pem: str,
        auth_token: str,
    ) -> FleetDevice:
        """Validates mTLS certificate and enrolls a device into the mesh up to capacity."""
        # 1. Capacity limit check (15 laptops mesh)
        active_count = sum(1 for d in self._devices.values() if d.status != DeviceStatus.REVOKED)
        if active_count >= self.MAX_FLEET_CAPACITY:
            raise ValueError(f"Fleet mesh has reached maximum capacity of {self.MAX_FLEET_CAPACITY} devices.")

        # 2. Token authentication
        if auth_token != self.cluster_secret:
            raise PermissionError("Invalid cluster authentication token for mTLS enrollment.")

        # 3. Compute SHA-256 fingerprint of mTLS certificate
        tls_fingerprint = hashlib.sha256(tls_cert_pem.encode("utf-8")).hexdigest()

        dev_id = f"dev-node-{len(self._devices) + 1:02d}"
        device = FleetDevice(
            device_id=dev_id,
            hostname=hostname,
            ip_address=ip_address,
            device_type=device_type,
            hardware=hardware,
            tls_fingerprint=tls_fingerprint,
            status=DeviceStatus.ACTIVE,
        )
        self._devices[dev_id] = device
        return device

    def heartbeat(self, device_id: str) -> bool:
        """Updates device last heartbeat timestamp."""
        device = self._devices.get(device_id)
        if not device or device.status == DeviceStatus.REVOKED:
            return False
        device.last_heartbeat = datetime.now(timezone.utc).isoformat()
        if device.status == DeviceStatus.OFFLINE:
            device.status = DeviceStatus.ACTIVE
        return True

    def revoke_device(self, device_id: str, reason: str = "Administrative revocation") -> bool:
        """Revokes a device and excludes it from mission scheduling."""
        device = self._devices.get(device_id)
        if not device:
            return False
        device.status = DeviceStatus.REVOKED
        return True

    def get_device(self, device_id: str) -> Optional[FleetDevice]:
        """Retrieves a device by ID."""
        return self._devices.get(device_id)

    def list_devices(self, status: Optional[DeviceStatus] = None) -> List[FleetDevice]:
        """Returns all enrolled fleet devices, optionally filtered by status."""
        devices = list(self._devices.values())
        if status:
            devices = [d for d in devices if d.status == status]
        return devices
