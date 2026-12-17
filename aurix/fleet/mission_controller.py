"""Fleet Mission Controller for Distributed 15-Device Task Orchestration.

Schedules and allocates distributed workloads across the fleet mesh using
hardware-affinity rules (GPU, high-core compile nodes, memory thresholds).
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
import uuid

from aurix.fleet.enrollment import DeviceEnrollmentManager, DeviceStatus, FleetDevice


class WorkloadType(str, Enum):
    """Classification of distributed computing tasks."""
    MODEL_INFERENCE_GPU = "MODEL_INFERENCE_GPU"
    COMPILATION = "COMPILATION"
    TEST_EXECUTION = "TEST_EXECUTION"
    DATA_PROCESSING = "DATA_PROCESSING"
    STATIC_ANALYSIS = "STATIC_ANALYSIS"


@dataclass
class WorkloadTask:
    """An individual schedulable unit of work within a fleet mission."""
    task_id: str
    workload_type: WorkloadType
    title: str
    required_cores: int = 2
    requires_gpu: bool = False
    min_ram_gb: float = 4.0
    status: str = "QUEUED"  # QUEUED, ASSIGNED, COMPLETED, FAILED
    assigned_device_id: Optional[str] = None
    output_result: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "task_id": self.task_id,
            "workload_type": self.workload_type.value,
            "title": self.title,
            "required_cores": self.required_cores,
            "requires_gpu": self.requires_gpu,
            "min_ram_gb": self.min_ram_gb,
            "status": self.status,
            "assigned_device_id": self.assigned_device_id,
            "output_result": self.output_result,
        }


@dataclass
class FleetMission:
    """A distributed multi-node coordinated mission across the mesh."""
    mission_id: str
    title: str
    tasks: List[WorkloadTask]
    status: str = "QUEUED"  # QUEUED, RUNNING, COMPLETED, FAILED
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    completed_at: Optional[str] = None

    @property
    def progress_pct(self) -> float:
        if not self.tasks:
            return 100.0
        done = sum(1 for t in self.tasks if t.status == "COMPLETED")
        return round((done / len(self.tasks)) * 100.0, 1)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "mission_id": self.mission_id,
            "title": self.title,
            "status": self.status,
            "progress_pct": self.progress_pct,
            "total_tasks": len(self.tasks),
            "tasks": [t.to_dict() for t in self.tasks],
            "created_at": self.created_at,
            "completed_at": self.completed_at,
        }


class FleetMissionController:
    """Orchestrates hardware-affinity scheduling and mission tracking across fleet nodes."""

    def __init__(self, enrollment_mgr: DeviceEnrollmentManager):
        self.enrollment_mgr = enrollment_mgr
        self._missions: Dict[str, FleetMission] = {}

    def create_mission(self, title: str, tasks: List[WorkloadTask]) -> FleetMission:
        """Initializes a new distributed fleet mission."""
        mid = f"mission-{uuid.uuid4().hex[:8]}"
        mission = FleetMission(mission_id=mid, title=title, tasks=tasks)
        self._missions[mid] = mission
        return mission

    def dispatch_mission(self, mission_id: str) -> FleetMission:
        """Allocates mission tasks across available nodes using hardware affinity."""
        mission = self._missions.get(mission_id)
        if not mission:
            raise ValueError(f"Mission '{mission_id}' not found.")

        active_devices = self.enrollment_mgr.list_devices(status=DeviceStatus.ACTIVE)
        if not active_devices:
            raise RuntimeError("No active devices in fleet mesh to execute mission.")

        mission.status = "RUNNING"

        for task in mission.tasks:
            assigned_node = self._find_best_device(task, active_devices)
            if assigned_node:
                task.assigned_device_id = assigned_node.device_id
                task.status = "ASSIGNED"
                assigned_node.active_tasks.append(task.task_id)
            else:
                # Fallback to least loaded device
                least_loaded = min(active_devices, key=lambda d: len(d.active_tasks))
                task.assigned_device_id = least_loaded.device_id
                task.status = "ASSIGNED"
                least_loaded.active_tasks.append(task.task_id)

        return mission

    def complete_task(self, mission_id: str, task_id: str, result_output: str) -> bool:
        """Records task execution completion and updates overall mission progress."""
        mission = self._missions.get(mission_id)
        if not mission:
            return False

        for task in mission.tasks:
            if task.task_id == task_id:
                task.status = "COMPLETED"
                task.output_result = result_output
                # Remove from device active list
                if task.assigned_device_id:
                    dev = self.enrollment_mgr.get_device(task.assigned_device_id)
                    if dev and task_id in dev.active_tasks:
                        dev.active_tasks.remove(task_id)
                break

        # Check if all tasks finished
        if all(t.status == "COMPLETED" for t in mission.tasks):
            mission.status = "COMPLETED"
            mission.completed_at = datetime.now(timezone.utc).isoformat()

        return True

    def get_mission(self, mission_id: str) -> Optional[FleetMission]:
        """Retrieves a mission by ID."""
        return self._missions.get(mission_id)

    def _find_best_device(self, task: WorkloadTask, devices: List[FleetDevice]) -> Optional[FleetDevice]:
        """Scores devices according to task affinity rules."""
        candidates = []
        for dev in devices:
            # GPU requirement
            if task.requires_gpu and not dev.hardware.has_gpu:
                continue
            # RAM requirement
            if dev.hardware.ram_gb < task.min_ram_gb:
                continue
            # CPU core requirement
            if dev.hardware.cpu_cores < task.required_cores:
                continue
            candidates.append(dev)

        if not candidates:
            return None

        # Prioritize least-loaded candidate
        candidates.sort(key=lambda d: len(d.active_tasks))
        return candidates[0]
