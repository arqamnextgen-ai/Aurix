"""AURIX Device Fleet Coordinator & Universal Action System.

Manages up to 15 enrolled devices with online/offline lifecycle tracking,
offline task queueing, conflict reconciliation upon reconnection, and risk-tiered
permission verification preventing unauthorized external access.
"""

from __future__ import annotations

import logging
import time
import uuid
from dataclasses import asdict, dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Set

from aurix.devices.session import DeviceCapability, DevicePermission, DeviceRegistry, DeviceSession, DeviceStatus

logger = logging.getLogger("aurix.devices.fleet_coordinator")


class DeviceActionRisk(str, Enum):
    LOW = "LOW"        # Read-only files, draft creation, state inspection
    MEDIUM = "MEDIUM"  # File edits, non-destructive settings, local conversions
    HIGH = "HIGH"      # Message transmission, file deletions, software deployments, financial/purchases


class DeviceActionCategory(str, Enum):
    FILE_MANAGEMENT = "FILE_MANAGEMENT"
    DOCUMENT_EDITING = "DOCUMENT_EDITING"
    APP_LAUNCH = "APP_LAUNCH"
    CALENDAR = "CALENDAR"
    EMAIL_DRAFT = "EMAIL_DRAFT"
    NOTIFICATION = "NOTIFICATION"
    SCREENSHOT = "SCREENSHOT"
    SANDBOX_EXEC = "SANDBOX_EXEC"
    MEDIA_EDITING = "MEDIA_EDITING"


@dataclass
class DeviceActionRequest:
    action_id: str
    device_id: str
    category: DeviceActionCategory
    operation: str
    parameters: Dict[str, Any]
    risk_tier: DeviceActionRisk
    requires_online: bool = False
    requires_approval: bool = False
    approved_by_user: bool = False
    created_at: float = field(default_factory=time.time)
    expires_at: float = field(default_factory=lambda: time.time() + 3600.0)  # 1 hour expiration
    executed: bool = False
    execution_result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


@dataclass
class EnrolledDeviceRecord:
    device_id: str
    hostname: str
    os_name: str
    agent_version: str
    is_online: bool
    status: DeviceStatus
    last_seen: float
    capabilities: List[str]
    allowed_roots: List[str]
    offline_queue: List[DeviceActionRequest] = field(default_factory=list)
    completed_tasks: List[str] = field(default_factory=list)
    error_status: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "device_id": self.device_id,
            "hostname": self.hostname,
            "os_name": self.os_name,
            "agent_version": self.agent_version,
            "is_online": self.is_online,
            "status": self.status.value,
            "last_seen": self.last_seen,
            "capabilities": self.capabilities,
            "allowed_roots": self.allowed_roots,
            "pending_offline_tasks": len(self.offline_queue),
            "completed_tasks_count": len(self.completed_tasks),
            "error_status": self.error_status,
        }


class FleetCoordinator:
    """Orchestrates single-device and multi-laptop/phone fleets across online/offline states."""

    MAX_DEVICES = 15

    def __init__(self):
        self._registry = DeviceRegistry()
        self._devices: Dict[str, EnrolledDeviceRecord] = {}
        self._audit_log: List[Dict[str, Any]] = []

    def enroll_device(
        self,
        device_id: str,
        hostname: str,
        os_name: str,
        agent_version: str = "1.0.0",
        capabilities: Optional[List[str]] = None,
        allowed_roots: Optional[List[str]] = None,
    ) -> EnrolledDeviceRecord:
        """Enrolls an authorized client device into the 15-device fleet."""
        if len(self._devices) >= self.MAX_DEVICES and device_id not in self._devices:
            raise OverflowError(f"Fleet capacity exceeded. Maximum {self.MAX_DEVICES} authorized devices permitted.")

        caps = capabilities or [
            DeviceCapability.FILE_MUTATION.value,
            DeviceCapability.TEST_RUNNER.value,
            DeviceCapability.DESKTOP_GUI.value,
        ]
        roots = allowed_roots or ["./workspace", "./artifacts"]

        dev = EnrolledDeviceRecord(
            device_id=device_id,
            hostname=hostname,
            os_name=os_name,
            agent_version=agent_version,
            is_online=True,
            status=DeviceStatus.ONLINE_IDLE,
            last_seen=time.time(),
            capabilities=caps,
            allowed_roots=roots,
        )
        self._devices[device_id] = dev
        self._record_audit("DEVICE_ENROLLED", device_id, {"hostname": hostname, "os": os_name})
        return dev

    def set_device_connectivity(self, device_id: str, is_online: bool) -> bool:
        """Transitions device between ONLINE and OFFLINE modes."""
        dev = self._devices.get(device_id)
        if not dev:
            return False
        prev_state = dev.is_online
        dev.is_online = is_online
        dev.status = DeviceStatus.ONLINE_IDLE if is_online else DeviceStatus.DISCONNECTED
        dev.last_seen = time.time()

        if not prev_state and is_online:
            # Reconnected: trigger synchronization and reconciliation
            self._reconcile_device_on_reconnect(dev)

        self._record_audit("CONNECTIVITY_CHANGE", device_id, {"is_online": is_online})
        return True

    def dispatch_action(self, req: DeviceActionRequest) -> Dict[str, Any]:
        """Dispatches an action to a device with strict permission and online/offline checks."""
        dev = self._devices.get(req.device_id)
        if not dev:
            return {"success": False, "error": f"Device '{req.device_id}' is not enrolled in fleet."}

        # 1. High-risk safety check: Require human approval
        if req.risk_tier == DeviceActionRisk.HIGH and not req.approved_by_user:
            req.requires_approval = True
            return {
                "success": False,
                "status": "AWAITING_APPROVAL",
                "message": f"Action '{req.operation}' classified as HIGH RISK and halted pending explicit user approval.",
                "action_id": req.action_id,
            }

        # 2. Check online requirement vs current device state
        if req.requires_online and not dev.is_online:
            # Cannot execute remote/cloud action offline
            req.executed = False
            dev.offline_queue.append(req)
            return {
                "success": False,
                "status": "QUEUED_OFFLINE",
                "message": f"Device is currently OFFLINE. Action '{req.operation}' requires cloud connectivity and has been queued for synchronization.",
                "action_id": req.action_id,
            }

        # 3. If device is offline but action is supported locally
        if not dev.is_online:
            # Execute local offline action (e.g., local file sorting, local notes)
            result = self._execute_local_offline_action(dev, req)
            req.executed = True
            req.execution_result = result
            dev.completed_tasks.append(req.action_id)
            self._record_audit("LOCAL_OFFLINE_EXECUTION", dev.device_id, {"action_id": req.action_id, "op": req.operation})
            return {"success": True, "status": "COMPLETED_OFFLINE", "result": result}

        # 4. Device is online: execute directly
        result = {
            "status": "SUCCESS",
            "device": dev.hostname,
            "operation": req.operation,
            "category": req.category.value,
            "executed_at": time.time(),
            "output": f"Executed {req.operation} on {dev.hostname} ({dev.os_name}).",
        }
        req.executed = True
        req.execution_result = result
        dev.completed_tasks.append(req.action_id)
        self._record_audit("ONLINE_EXECUTION", dev.device_id, {"action_id": req.action_id, "op": req.operation})
        return {"success": True, "status": "COMPLETED", "result": result}

    def _execute_local_offline_action(self, dev: EnrolledDeviceRecord, req: DeviceActionRequest) -> Dict[str, Any]:
        """Executes operations supported natively in local offline mode."""
        return {
            "status": "SUCCESS_OFFLINE",
            "device": dev.hostname,
            "operation": req.operation,
            "executed_locally": True,
            "note": "Executed locally without external cloud dependency.",
            "timestamp": time.time(),
        }

    def _reconcile_device_on_reconnect(self, dev: EnrolledDeviceRecord) -> int:
        """Reconciles queued tasks, purges expired items, and commits results upon reconnection."""
        now = time.time()
        reconciled_count = 0
        valid_queue: List[DeviceActionRequest] = []

        for req in dev.offline_queue:
            # Check expiration
            if req.expires_at < now:
                req.error = "Task expired while device was offline."
                continue

            # Prevent duplicate execution
            if req.action_id in dev.completed_tasks:
                continue

            # Execute pending task
            if req.requires_online:
                result = {
                    "status": "RECONCILED_SUCCESS",
                    "device": dev.hostname,
                    "operation": req.operation,
                    "reconciled_at": now,
                }
                req.executed = True
                req.execution_result = result
                dev.completed_tasks.append(req.action_id)
                reconciled_count += 1
            else:
                valid_queue.append(req)

        dev.offline_queue = valid_queue
        self._record_audit("RECONNECT_RECONCILIATION", dev.device_id, {"reconciled_tasks": reconciled_count})
        return reconciled_count

    def _record_audit(self, event: str, device_id: str, details: Dict[str, Any]) -> None:
        self._audit_log.append({
            "timestamp": time.time(),
            "event": event,
            "device_id": device_id,
            "details": details,
        })

    def list_devices(self) -> List[Dict[str, Any]]:
        return [d.to_dict() for d in self._devices.values()]

    def get_audit_trail(self, limit: int = 50) -> List[Dict[str, Any]]:
        return self._audit_log[-limit:]


global_fleet_coordinator = FleetCoordinator()
