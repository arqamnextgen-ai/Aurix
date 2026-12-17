"""Unified Mission Control & Cross-Subsystem Telemetry Dispatcher.

Orchestrates multi-domain autonomous missions spanning multi-agent swarms,
15-device fleet mesh compute nodes, and specialized foundation models.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
import uuid

from aurix.frontier.orchestrator import FrontierOrchestrator, FrontierPlatformState


class MissionPriority(str, Enum):
    """Urgency level of a unified frontier mission."""
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class MissionStage(str, Enum):
    """Lifecycle progression of a cross-platform mission."""
    PLANNED = "PLANNED"
    ALLOCATING_RESOURCES = "ALLOCATING_RESOURCES"
    DISPATCHED = "DISPATCHED"
    EXECUTING = "EXECUTING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


@dataclass
class UnifiedMission:
    """An end-to-end multi-domain mission coordinated across the platform."""
    mission_id: str
    title: str
    priority: MissionPriority
    required_subsystems: List[str]
    assigned_fleet_nodes: List[str] = field(default_factory=list)
    assigned_swarms: List[str] = field(default_factory=list)
    stage: MissionStage = MissionStage.PLANNED
    logs: List[str] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    completed_at: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "mission_id": self.mission_id,
            "title": self.title,
            "priority": self.priority.value,
            "required_subsystems": self.required_subsystems,
            "assigned_fleet_nodes": self.assigned_fleet_nodes,
            "assigned_swarms": self.assigned_swarms,
            "stage": self.stage.value,
            "logs_count": len(self.logs),
            "recent_logs": self.logs[-5:],
            "created_at": self.created_at,
            "completed_at": self.completed_at,
        }


class UnifiedMissionControl:
    """Central mission dispatcher coordinating resources across all platform domains."""

    def __init__(self, orchestrator: FrontierOrchestrator):
        self.orchestrator = orchestrator
        self._missions: Dict[str, UnifiedMission] = {}

    def submit_mission(
        self,
        title: str,
        priority: MissionPriority = MissionPriority.MEDIUM,
        required_subsystems: Optional[List[str]] = None,
        target_fleet_node_count: int = 1,
    ) -> UnifiedMission:
        """Plans, allocates resources, and dispatches a cross-platform mission."""
        if self.orchestrator.state == FrontierPlatformState.CONTAINED:
            raise RuntimeError("Cannot dispatch mission: Frontier Platform is in EMERGENCY_CONTAINED state.")

        mission_id = f"msn-{uuid.uuid4().hex[:8]}"
        req_subs = required_subsystems or ["Multi-Agent Swarms", "15-Device Fleet Intelligence", "AURIX Model Family"]

        mission = UnifiedMission(
            mission_id=mission_id,
            title=title,
            priority=priority,
            required_subsystems=req_subs,
            stage=MissionStage.ALLOCATING_RESOURCES,
        )
        mission.logs.append(f"Mission initialized with priority [{priority.value}].")

        # 1. Allocate fleet nodes if enrolled
        enrolled_nodes = list(self.orchestrator.fleet_enrollment._devices.keys())
        allocated_nodes = enrolled_nodes[:target_fleet_node_count] if enrolled_nodes else [f"virtual-node-primary"]
        mission.assigned_fleet_nodes = allocated_nodes
        mission.logs.append(f"Allocated compute nodes: {allocated_nodes}")

        # 2. Assign agent swarm coordinator
        swarm_id = f"swarm-alpha-{uuid.uuid4().hex[:6]}"
        mission.assigned_swarms = [swarm_id]
        mission.logs.append(f"Assigned autonomous swarm: {swarm_id}")

        mission.stage = MissionStage.EXECUTING
        self._missions[mission_id] = mission
        self.orchestrator.state = FrontierPlatformState.MISSION_ACTIVE
        return mission

    def complete_mission(self, mission_id: str, outcome_summary: str) -> UnifiedMission:
        """Marks a mission as successfully completed."""
        mission = self._missions.get(mission_id)
        if not mission:
            raise KeyError(f"Mission '{mission_id}' not found.")

        mission.stage = MissionStage.COMPLETED
        mission.completed_at = datetime.now(timezone.utc).isoformat()
        mission.logs.append(f"Mission completed successfully: {outcome_summary}")

        # Revert orchestrator state if no other missions are executing
        active_count = sum(1 for m in self._missions.values() if m.stage == MissionStage.EXECUTING)
        if active_count == 0 and self.orchestrator.state != FrontierPlatformState.CONTAINED:
            self.orchestrator.state = FrontierPlatformState.READY

        return mission

    def get_mission(self, mission_id: str) -> Optional[UnifiedMission]:
        """Retrieves mission by ID."""
        return self._missions.get(mission_id)

    def list_missions(self) -> List[UnifiedMission]:
        """Returns all registered missions."""
        return list(self._missions.values())
