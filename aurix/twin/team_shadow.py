"""Team & Organizational Work Virtual Shadow.

Maintains live cognitive modeling of team capacity, developer workload scores,
active ticket allocations, and collaboration velocity.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
import uuid


class MemberAvailability(str, Enum):
    """Real-time availability of team members."""
    AVAILABLE = "AVAILABLE"
    FOCUSED_DEEP_WORK = "FOCUSED_DEEP_WORK"
    IN_MEETING = "IN_MEETING"
    AWAY = "AWAY"


@dataclass
class TeamMemberShadow:
    """Virtual representation of a collaborator's work state."""
    member_id: str
    name: str
    role: str
    workload_score: float = 45.0  # 0 to 100
    active_ticket_ids: List[str] = field(default_factory=list)
    availability: MemberAvailability = MemberAvailability.AVAILABLE
    recent_commits_count: int = 4
    last_active: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "member_id": self.member_id,
            "name": self.name,
            "role": self.role,
            "workload_score": round(self.workload_score, 1),
            "active_ticket_ids": self.active_ticket_ids,
            "availability": self.availability.value,
            "recent_commits_count": self.recent_commits_count,
            "last_active": self.last_active,
        }


class TeamWorkShadow:
    """Continuous virtual reflection of team workload and operational velocity."""

    def __init__(self, team_name: str = "aurix-core-devs"):
        self.team_name = team_name
        self._members: Dict[str, TeamMemberShadow] = {}
        self._init_baseline_team()

    def _init_baseline_team(self) -> None:
        """Initializes default team profiles."""
        defaults = [
            TeamMemberShadow(
                member_id="dev-01",
                name="Alice (Lead Architect)",
                role="Principal Systems Engineer",
                workload_score=68.0,
                active_ticket_ids=["AURIX-104", "AURIX-112"],
                availability=MemberAvailability.AVAILABLE,
            ),
            TeamMemberShadow(
                member_id="dev-02",
                name="Bob (Security Ops)",
                role="Senior Security Engineer",
                workload_score=52.0,
                active_ticket_ids=["SEC-88"],
                availability=MemberAvailability.FOCUSED_DEEP_WORK,
            ),
            TeamMemberShadow(
                member_id="dev-03",
                name="Charlie (Robotics)",
                role="Embedded Robotics Lead",
                workload_score=75.0,
                active_ticket_ids=["ROB-42", "ROB-43"],
                availability=MemberAvailability.AVAILABLE,
            ),
        ]
        for m in defaults:
            self._members[m.member_id] = m

    def update_member_workload(self, member_id: str, delta: float, new_ticket_id: Optional[str] = None) -> bool:
        """Adjusts a member's workload score and tickets."""
        mem = self._members.get(member_id)
        if not mem:
            return False
        mem.workload_score = max(0.0, min(100.0, mem.workload_score + delta))
        if new_ticket_id and new_ticket_id not in mem.active_ticket_ids:
            mem.active_ticket_ids.append(new_ticket_id)
        mem.last_active = datetime.now(timezone.utc).isoformat()
        return True

    def get_team_overview(self) -> Dict[str, Any]:
        """Returns structured workload overview of the team shadow."""
        members = list(self._members.values())
        avg_load = sum(m.workload_score for m in members) / len(members) if members else 0.0
        overburdened = [m.name for m in members if m.workload_score >= 80.0]

        return {
            "team_name": self.team_name,
            "total_members": len(members),
            "average_workload_pct": round(avg_load, 1),
            "overburdened_members": overburdened,
            "members": [m.to_dict() for m in members],
        }
