"""Device Session, Capability, and Permission Abstraction for Aurix.

Establishes the foundation for single-device and multi-laptop fleet orchestration.
Each participating device maintains an explicit authenticated session, permission
scope, and real-time status.
"""

import time
import uuid
from enum import Enum
from typing import Dict, List, Set, Optional, Any
from pydantic import BaseModel, Field


class DeviceStatus(str, Enum):
    """Lifecycle status of an enrolled device."""
    DISCONNECTED = "DISCONNECTED"
    ENROLLING = "ENROLLING"
    ONLINE_IDLE = "ONLINE_IDLE"
    EXECUTING = "EXECUTING"
    QUARANTINED = "QUARANTINED"
    TERMINATED = "TERMINATED"


class DeviceCapability(str, Enum):
    """Hardware and execution capabilities offered by a device."""
    TERMINAL_EXECUTION = "TERMINAL_EXECUTION"
    FILE_MUTATION = "FILE_MUTATION"
    BROWSER_AUTOMATION = "BROWSER_AUTOMATION"
    GPU_ACCELERATION = "GPU_ACCELERATION"
    TEST_RUNNER = "TEST_RUNNER"
    BUILD_PACKAGING = "BUILD_PACKAGING"
    DESKTOP_GUI = "DESKTOP_GUI"


class DevicePermission(BaseModel):
    """Granular permission bounds for an enrolled device."""
    allowed_capabilities: Set[DeviceCapability] = Field(default_factory=set)
    allowed_roots: List[str] = Field(default_factory=list)
    allow_network: bool = False
    allow_privileged_execution: bool = False
    max_concurrency: int = 2


class DeviceSession(BaseModel):
    """Authenticated session tracking an authorized execution device."""
    device_id: str
    hostname: str
    os_name: str
    session_token: str = Field(default_factory=lambda: f"dev_tok_{uuid.uuid4().hex[:16]}")
    status: DeviceStatus = DeviceStatus.ONLINE_IDLE
    capabilities: Set[DeviceCapability] = Field(default_factory=set)
    permissions: DevicePermission = Field(default_factory=DevicePermission)
    created_at: float = Field(default_factory=time.time)
    last_heartbeat: float = Field(default_factory=time.time)
    current_task_id: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)

    def heartbeat(self) -> None:
        """Updates the last heartbeat timestamp."""
        self.last_heartbeat = time.time()

    def has_capability(self, capability: DeviceCapability) -> bool:
        """Verifies if the device supports and is permitted for a capability."""
        return (
            capability in self.capabilities
            and capability in self.permissions.allowed_capabilities
            and self.status not in (DeviceStatus.QUARANTINED, DeviceStatus.TERMINATED)
        )


class DeviceRegistry:
    """Manages enrolled devices, enforcing authorization and fleet bounds (up to 15 nodes)."""

    MAX_FLEET_SIZE = 15

    def __init__(self) -> None:
        self._devices: Dict[str, DeviceSession] = {}

    def enroll_device(
        self,
        device_id: str,
        hostname: str,
        os_name: str,
        capabilities: List[DeviceCapability],
        permissions: Optional[DevicePermission] = None,
    ) -> DeviceSession:
        """Enrolls an authorized device into the session registry."""
        if len(self._devices) >= self.MAX_FLEET_SIZE and device_id not in self._devices:
            raise OverflowError(
                f"Fleet capacity reached. Max {self.MAX_FLEET_SIZE} devices allowed concurrently."
            )

        perms = permissions or DevicePermission(allowed_capabilities=set(capabilities))
        session = DeviceSession(
            device_id=device_id,
            hostname=hostname,
            os_name=os_name,
            capabilities=set(capabilities),
            permissions=perms,
            status=DeviceStatus.ONLINE_IDLE,
        )
        self._devices[device_id] = session
        return session

    def get_device(self, device_id: str) -> Optional[DeviceSession]:
        """Retrieves a device session."""
        return self._devices.get(device_id)

    def list_devices(self, online_only: bool = False) -> List[DeviceSession]:
        """Lists enrolled devices, optionally filtering by active state."""
        devices = list(self._devices.values())
        if online_only:
            return [d for d in devices if d.status in (DeviceStatus.ONLINE_IDLE, DeviceStatus.EXECUTING)]
        return devices

    def quarantine_device(self, device_id: str, reason: str = "Safety violation") -> bool:
        """Immediately quarantines a misbehaving or suspicious device."""
        device = self._devices.get(device_id)
        if device:
            device.status = DeviceStatus.QUARANTINED
            device.metadata["quarantine_reason"] = reason
            return True
        return False

    def remove_device(self, device_id: str) -> bool:
        """Terminates and removes a device session."""
        if device_id in self._devices:
            self._devices[device_id].status = DeviceStatus.TERMINATED
            del self._devices[device_id]
            return True
        return False
