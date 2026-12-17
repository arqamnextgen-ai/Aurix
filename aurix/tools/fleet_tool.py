"""Universal Tool Gateway adapter for Autonomous 15-Device Fleet Intelligence.

Provides governed access to mTLS node enrollment, hardware-affinity mission
dispatching, and peer-to-peer state synchronization via the UniversalToolGateway.
"""

from typing import Any, Dict, List, Optional
import uuid

from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier
from aurix.fleet.enrollment import (
    DeviceEnrollmentManager,
    DeviceType,
    DeviceStatus,
    HardwareSpecs,
)
from aurix.fleet.mission_controller import (
    FleetMissionController,
    WorkloadTask,
    WorkloadType,
)
from aurix.fleet.p2p_sync import P2PMeshSync


class FleetTool(BaseTool):
    """Tool adapter for 15-device mesh fleet orchestration and P2P state sync."""

    name = "fleet"
    description = (
        "Manages 15-laptop fleet mesh enrollment, mTLS validation, hardware-affinity "
        "distributed mission dispatch, and decentralized P2P state synchronization."
    )
    risk_tier = RiskTier.MEDIUM
    supports_dry_run = True

    def __init__(
        self,
        enrollment_mgr: Optional[DeviceEnrollmentManager] = None,
        mission_ctrl: Optional[FleetMissionController] = None,
        mesh_sync: Optional[P2PMeshSync] = None,
    ):
        self.enrollment_mgr = enrollment_mgr or DeviceEnrollmentManager()
        self.mission_ctrl = mission_ctrl or FleetMissionController(enrollment_mgr=self.enrollment_mgr)
        self.mesh_sync = mesh_sync or P2PMeshSync()

    def execute(
        self,
        action: str,
        hostname: Optional[str] = None,
        ip_address: Optional[str] = None,
        device_type: Optional[str] = None,
        cpu_cores: int = 8,
        ram_gb: float = 16.0,
        has_gpu: bool = False,
        gpu_model: Optional[str] = None,
        tls_cert_pem: Optional[str] = None,
        auth_token: Optional[str] = None,
        device_id: Optional[str] = None,
        reason: Optional[str] = None,
        mission_id: Optional[str] = None,
        title: Optional[str] = None,
        tasks_data: Optional[List[Dict[str, Any]]] = None,
        task_id: Optional[str] = None,
        output_result: Optional[str] = None,
        state_key: Optional[str] = None,
        state_value: Optional[Any] = None,
        **kwargs: Any,
    ) -> ToolResult:
        """Executes fleet management operations."""
        act = action.upper()

        try:
            if act == "ENROLL_DEVICE":
                if not hostname or not ip_address or not tls_cert_pem or not auth_token:
                    return ToolResult(
                        success=False, output=None,
                        error="ENROLL_DEVICE requires 'hostname', 'ip_address', 'tls_cert_pem', and 'auth_token'.",
                    )
                dtype = DeviceType[device_type.upper()] if device_type else DeviceType.LAPTOP_WORKSTATION
                specs = HardwareSpecs(
                    cpu_cores=cpu_cores,
                    ram_gb=ram_gb,
                    has_gpu=has_gpu,
                    gpu_model=gpu_model,
                )
                dev = self.enrollment_mgr.enroll_device(
                    hostname=hostname,
                    ip_address=ip_address,
                    device_type=dtype,
                    hardware=specs,
                    tls_cert_pem=tls_cert_pem,
                    auth_token=auth_token,
                )
                return ToolResult(success=True, output=dev.to_dict())

            elif act == "HEARTBEAT":
                if not device_id:
                    return ToolResult(success=False, output=None, error="HEARTBEAT requires 'device_id'.")
                ok = self.enrollment_mgr.heartbeat(device_id)
                return ToolResult(success=ok, output={"device_id": device_id, "heartbeat_ok": ok})

            elif act == "LIST_DEVICES":
                status_filter = DeviceStatus[kwargs.get("status").upper()] if kwargs.get("status") else None
                devices = self.enrollment_mgr.list_devices(status=status_filter)
                return ToolResult(
                    success=True,
                    output={
                        "total_devices": len(devices),
                        "max_capacity": self.enrollment_mgr.MAX_FLEET_CAPACITY,
                        "devices": [d.to_dict() for d in devices],
                    },
                )

            elif act == "REVOKE_DEVICE":
                if not device_id:
                    return ToolResult(success=False, output=None, error="REVOKE_DEVICE requires 'device_id'.")
                ok = self.enrollment_mgr.revoke_device(device_id, reason=reason or "Revoked via tool")
                return ToolResult(success=ok, output={"device_id": device_id, "revoked": ok})

            elif act == "DISPATCH_MISSION":
                if not title or not tasks_data:
                    return ToolResult(success=False, output=None, error="DISPATCH_MISSION requires 'title' and 'tasks_data'.")
                workload_tasks = []
                for td in tasks_data:
                    wtype = WorkloadType[td.get("workload_type", "COMPILATION").upper()]
                    task = WorkloadTask(
                        task_id=td.get("task_id", f"tsk-{uuid.uuid4().hex[:6]}"),
                        workload_type=wtype,
                        title=td.get("title", "Distributed task"),
                        required_cores=td.get("required_cores", 2),
                        requires_gpu=td.get("requires_gpu", False),
                        min_ram_gb=td.get("min_ram_gb", 4.0),
                    )
                    workload_tasks.append(task)

                mission = self.mission_ctrl.create_mission(title=title, tasks=workload_tasks)
                dispatched = self.mission_ctrl.dispatch_mission(mission.mission_id)
                return ToolResult(success=True, output=dispatched.to_dict())

            elif act == "COMPLETE_TASK":
                if not mission_id or not task_id:
                    return ToolResult(success=False, output=None, error="COMPLETE_TASK requires 'mission_id' and 'task_id'.")
                ok = self.mission_ctrl.complete_task(
                    mission_id=mission_id,
                    task_id=task_id,
                    result_output=output_result or "Completed successfully",
                )
                return ToolResult(success=ok, output={"mission_id": mission_id, "task_id": task_id, "completed": ok})

            elif act == "GET_MISSION":
                if not mission_id:
                    return ToolResult(success=False, output=None, error="GET_MISSION requires 'mission_id'.")
                m = self.mission_ctrl.get_mission(mission_id)
                if not m:
                    return ToolResult(success=False, output=None, error=f"Mission '{mission_id}' not found.")
                return ToolResult(success=True, output=m.to_dict())

            elif act == "SYNC_STATE":
                if not state_key or state_value is None:
                    return ToolResult(success=False, output=None, error="SYNC_STATE requires 'state_key' and 'state_value'.")
                rec = self.mesh_sync.set_state(state_key, state_value)
                return ToolResult(success=True, output={"key": rec.key, "lamport_clock": rec.lamport_clock})

            elif act == "GET_STATE":
                if not state_key:
                    return ToolResult(success=False, output=None, error="GET_STATE requires 'state_key'.")
                val = self.mesh_sync.get_state(state_key)
                return ToolResult(success=True, output={"key": state_key, "value": val})

            elif act == "GET_MESH_SUMMARY":
                summary = self.mesh_sync.get_mesh_state_summary()
                dev_count = len(self.enrollment_mgr.list_devices(status=DeviceStatus.ACTIVE))
                summary["active_fleet_nodes"] = dev_count
                return ToolResult(success=True, output=summary)

            else:
                return ToolResult(
                    success=False, output=None,
                    error=f"Unsupported fleet action '{action}'.",
                )

        except Exception as exc:
            return ToolResult(success=False, output=None, error=f"Error executing '{action}': {str(exc)}")
