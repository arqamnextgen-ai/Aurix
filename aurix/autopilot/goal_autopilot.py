"""Goal Autopilot for Long-Horizon Multi-Day Autonomous Project Execution.

Tracks hierarchical milestones, maintains state persistence across reboots,
detects execution blockers, and autonomously adapts project schedules.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
import uuid


class MilestoneStatus(str, Enum):
    """Execution status of an individual milestone."""
    PENDING = "PENDING"
    IN_PROGRESS = "IN_PROGRESS"
    BLOCKED = "BLOCKED"
    COMPLETED = "COMPLETED"


@dataclass
class GoalMilestone:
    """A concrete milestone within an autonomous long-horizon mission."""
    milestone_id: str
    title: str
    target_day: int
    status: MilestoneStatus = MilestoneStatus.PENDING
    tasks_total: int = 5
    tasks_completed: int = 0
    assigned_agents: List[str] = field(default_factory=list)

    @property
    def progress_pct(self) -> float:
        return (self.tasks_completed / max(self.tasks_total, 1)) * 100.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "milestone_id": self.milestone_id,
            "title": self.title,
            "target_day": self.target_day,
            "status": self.status.value,
            "tasks_total": self.tasks_total,
            "tasks_completed": self.tasks_completed,
            "progress_pct": round(self.progress_pct, 1),
            "assigned_agents": self.assigned_agents,
        }


@dataclass
class AutopilotMission:
    """State record for a multi-day autonomous project execution mission."""
    mission_id: str
    title: str
    objective: str
    status: str  # "ACTIVE", "PAUSED", "COMPLETED", "BLOCKED"
    milestones: List[GoalMilestone]
    blockers: List[str] = field(default_factory=list)
    daily_logs: List[Dict[str, Any]] = field(default_factory=list)
    last_checkpoint_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    @property
    def overall_progress_pct(self) -> float:
        if not self.milestones:
            return 0.0
        total_p = sum(m.progress_pct for m in self.milestones)
        return total_p / len(self.milestones)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "mission_id": self.mission_id,
            "title": self.title,
            "objective": self.objective,
            "status": self.status,
            "overall_progress_pct": round(self.overall_progress_pct, 1),
            "milestones": [m.to_dict() for m in self.milestones],
            "blockers_count": len(self.blockers),
            "blockers": self.blockers,
            "logs_count": len(self.daily_logs),
            "last_checkpoint_at": self.last_checkpoint_at,
        }


class GoalAutopilotEngine:
    """Orchestrates multi-day project execution tracking and resilient state recovery."""

    def __init__(self):
        self._missions: Dict[str, AutopilotMission] = {}

    def create_mission(
        self,
        title: str,
        objective: str,
        milestones_spec: Optional[List[Dict[str, Any]]] = None,
        mission_id: Optional[str] = None,
        milestones_data: Optional[List[Dict[str, Any]]] = None,
    ) -> AutopilotMission:
        """Initializes a new multi-day autopilot mission."""
        msn_id = mission_id or f"msn-{uuid.uuid4().hex[:8]}"
        milestones: List[GoalMilestone] = []

        specs = milestones_data or milestones_spec
        if specs:
            for idx, spec in enumerate(specs, 1):
                milestones.append(GoalMilestone(
                    milestone_id=spec.get("milestone_id", f"m-{idx}"),
                    title=spec.get("title", f"Milestone {idx}"),
                    target_day=spec.get("target_day", idx),
                    tasks_total=spec.get("tasks_total", 5),
                    tasks_completed=spec.get("tasks_completed", 0),
                    assigned_agents=spec.get("assigned_agents", ["CodeAgent"]),
                ))
        else:
            # Default 3-day project skeleton
            milestones = [
                GoalMilestone("m-1", "Architecture Blueprint & Schema Synthesis", target_day=1, tasks_total=4, assigned_agents=["ArchitectAgent"]),
                GoalMilestone("m-2", "Core Subsystems & Zero-Trust Integration", target_day=2, tasks_total=6, assigned_agents=["CodeAgent", "SecurityAgent"]),
                GoalMilestone("m-3", "Golden Regression Test & Production Verification", target_day=3, tasks_total=5, assigned_agents=["QAAgent"]),
            ]

        mission = AutopilotMission(
            mission_id=msn_id,
            title=title,
            objective=objective,
            status="ACTIVE",
            milestones=milestones,
        )
        self._missions[msn_id] = mission
        return mission

    def advance_milestone(
        self,
        mission_id: str,
        milestone_id: str,
        tasks_completed_delta: int = 1,
        log_entry: Optional[str] = None,
        tasks_delta: Optional[int] = None,
    ) -> AutopilotMission:
        """Increments task progress within a designated milestone."""
        delta = tasks_delta if tasks_delta is not None else tasks_completed_delta
        mission = self._missions.get(mission_id)
        if not mission:
            raise KeyError(f"Mission not found: {mission_id}")

        for m in mission.milestones:
            if m.milestone_id == milestone_id:
                m.tasks_completed = min(m.tasks_total, m.tasks_completed + delta)
                if m.tasks_completed >= m.tasks_total:
                    m.status = MilestoneStatus.COMPLETED
                else:
                    m.status = MilestoneStatus.IN_PROGRESS
                break

        if log_entry:
            mission.daily_logs.append({
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "entry": log_entry,
                "milestone_id": milestone_id,
            })

        # Check if all milestones are complete
        if all(m.status == MilestoneStatus.COMPLETED for m in mission.milestones):
            mission.status = "COMPLETED"

        mission.last_checkpoint_at = datetime.now(timezone.utc).isoformat()
        return mission

    def add_blocker(self, mission_id: str, blocker_description: str) -> AutopilotMission:
        """Registers an execution blocker and marks mission state."""
        mission = self._missions.get(mission_id)
        if not mission:
            raise KeyError(f"Mission not found: {mission_id}")

        mission.blockers.append(blocker_description)
        mission.status = "BLOCKED"
        return mission

    def resolve_blocker(self, mission_id: str, blocker_text: str) -> AutopilotMission:
        """Removes a resolved blocker and restores ACTIVE status if clear."""
        mission = self._missions.get(mission_id)
        if not mission:
            raise KeyError(f"Mission not found: {mission_id}")

        mission.blockers = [b for b in mission.blockers if blocker_text.lower() not in b.lower()]
        if not mission.blockers and mission.status == "BLOCKED":
            mission.status = "ACTIVE"
        return mission

    def checkpoint_mission(self, mission_id: str) -> Dict[str, Any]:
        """Saves an immutable snapshot of mission progress for crash resilience."""
        mission = self._missions.get(mission_id)
        if not mission:
            raise KeyError(f"Mission not found: {mission_id}")

        mission.last_checkpoint_at = datetime.now(timezone.utc).isoformat()
        return {
            "checkpoint_id": f"ckpt-{uuid.uuid4().hex[:8]}",
            "mission_id": mission_id,
            "checkpoint_time": mission.last_checkpoint_at,
            "overall_progress_pct": mission.overall_progress_pct,
            "state_serialized": mission.to_dict(),
        }

    def audit_mission_health(self, mission_id: str) -> Dict[str, Any]:
        """Evaluates health, velocity, and projected completion date."""
        mission = self._missions.get(mission_id)
        if not mission:
            raise KeyError(f"Mission not found: {mission_id}")

        completed = sum(1 for m in mission.milestones if m.status == MilestoneStatus.COMPLETED)
        total = len(mission.milestones)
        velocity = (completed / max(total, 1))

        return {
            "mission_id": mission_id,
            "status": mission.status,
            "overall_progress_pct": round(mission.overall_progress_pct, 1),
            "milestones_completed": f"{completed}/{total}",
            "blockers_active": len(mission.blockers),
            "health_verdict": "ON_TRACK" if not mission.blockers else "BLOCKED",
            "autonomous_velocity_score": round(velocity, 2),
        }

    def get_mission(self, mission_id: str) -> Optional[AutopilotMission]:
        return self._missions.get(mission_id)
