"""Virtual Department Structures for Aurix AI Organizational Hierarchy.

Defines departmental clusters (Engineering, Security, QA, Product, DevOps, Executive)
with member roles, specialized responsibilities, and team memory.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
import uuid


class DepartmentType(str, Enum):
    """Categorization of specialized AI departments."""
    ENGINEERING = "ENGINEERING"
    SECURITY_SECOPS = "SECURITY_SECOPS"
    QUALITY_ASSURANCE = "QUALITY_ASSURANCE"
    PRODUCT_MANAGEMENT = "PRODUCT_MANAGEMENT"
    OPERATIONS_DEVOPS = "OPERATIONS_DEVOPS"
    EXECUTIVE = "EXECUTIVE"


class DepartmentRole(str, Enum):
    """Hierarchical roles within a department."""
    VP_HEAD = "VP_HEAD"
    LEAD = "LEAD"
    SPECIALIST = "SPECIALIST"
    CRITIC = "CRITIC"


@dataclass
class DepartmentMember:
    """An individual agent assigned to a department."""
    member_id: str
    name: str
    department_id: str
    role: DepartmentRole
    agent_id: str
    capabilities: List[str] = field(default_factory=list)
    is_available: bool = True
    assigned_tasks_count: int = 0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "member_id": self.member_id,
            "name": self.name,
            "department_id": self.department_id,
            "role": self.role.value,
            "agent_id": self.agent_id,
            "capabilities": self.capabilities,
            "is_available": self.is_available,
            "assigned_tasks_count": self.assigned_tasks_count,
        }


class Department:
    """A departmental cluster with managed members, leadership, and team memory."""

    def __init__(
        self,
        department_id: str,
        name: str,
        dept_type: DepartmentType,
        description: str = "",
    ):
        self.department_id = department_id
        self.name = name
        self.dept_type = dept_type
        self.description = description
        self.head_member_id: Optional[str] = None
        self.members: Dict[str, DepartmentMember] = {}
        self.team_memory: Dict[str, Any] = {}
        self.created_at = datetime.now(timezone.utc).isoformat()

    def add_member(self, member: DepartmentMember) -> DepartmentMember:
        """Adds a member to this department."""
        member.department_id = self.department_id
        self.members[member.member_id] = member
        if member.role == DepartmentRole.VP_HEAD and self.head_member_id is None:
            self.head_member_id = member.member_id
        return member

    def get_member(self, member_id: str) -> Optional[DepartmentMember]:
        """Retrieves a member by ID."""
        return self.members.get(member_id)

    def set_head(self, member_id: str) -> bool:
        """Designates a member as the department head."""
        self.head_member_id = member_id
        if member_id in self.members:
            self.members[member_id].role = DepartmentRole.VP_HEAD
        return True

    def write_memory(self, key: str, value: Any) -> None:
        """Stores a piece of departmental team memory or SOP."""
        self.team_memory[key] = {
            "value": value,
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }

    def read_memory(self, key: str) -> Optional[Any]:
        """Reads a piece of departmental team memory."""
        entry = self.team_memory.get(key)
        return entry["value"] if entry else None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "department_id": self.department_id,
            "name": self.name,
            "dept_type": self.dept_type.value,
            "description": self.description,
            "head_member_id": self.head_member_id,
            "total_members": len(self.members),
            "members": [m.to_dict() for m in self.members.values()],
            "team_memory_keys": list(self.team_memory.keys()),
            "created_at": self.created_at,
        }
