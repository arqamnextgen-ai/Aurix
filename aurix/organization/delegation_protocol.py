"""Cross-Department Delegation Protocol & Routing Engine.

Enables structured inter-department requests, multi-department approval sign-offs,
and escalation chains across AI organizational hierarchies.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
import uuid

from aurix.organization.department import Department, DepartmentRole


class RequestPriority(str, Enum):
    """Urgency level of inter-department requests."""
    LOW = "LOW"
    NORMAL = "NORMAL"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class RequestStatus(str, Enum):
    """Lifecycle states of inter-department delegations."""
    PENDING = "PENDING"
    ACCEPTED = "ACCEPTED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    ESCALATED = "ESCALATED"
    REJECTED = "REJECTED"


@dataclass
class InterDepartmentRequest:
    """A formal structured task request between two departments."""
    request_id: str
    from_dept_id: str
    to_dept_id: str
    title: str
    payload: Dict[str, Any]
    priority: RequestPriority = RequestPriority.NORMAL
    status: RequestStatus = RequestStatus.PENDING
    assigned_member_id: Optional[str] = None
    required_signoffs: List[str] = field(default_factory=list)  # Department IDs required to approve
    collected_signoffs: Dict[str, str] = field(default_factory=dict)  # dept_id -> approver_id
    resolution: Optional[str] = None
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    resolved_at: Optional[str] = None

    def sign_off(self, dept_id: str, approver_id: str) -> bool:
        """Adds an approval sign-off from a department."""
        self.collected_signoffs[dept_id] = approver_id
        # Check if all required signoffs are collected
        if all(req_dept in self.collected_signoffs for req_dept in self.required_signoffs):
            self.status = RequestStatus.COMPLETED
            self.resolved_at = datetime.now(timezone.utc).isoformat()
            return True
        return False

    def to_dict(self) -> Dict[str, Any]:
        return {
            "request_id": self.request_id,
            "from_dept_id": self.from_dept_id,
            "to_dept_id": self.to_dept_id,
            "title": self.title,
            "payload": self.payload,
            "priority": self.priority.value,
            "status": self.status.value,
            "assigned_member_id": self.assigned_member_id,
            "required_signoffs": self.required_signoffs,
            "collected_signoffs": self.collected_signoffs,
            "resolution": self.resolution,
            "created_at": self.created_at,
            "resolved_at": self.resolved_at,
        }


class CrossDepartmentRouter:
    """Manages routing, dispatching, and escalation of inter-department requests."""

    def __init__(self, departments: Dict[str, Department]):
        self.departments = departments
        self._requests: Dict[str, InterDepartmentRequest] = {}

    def submit_request(
        self,
        from_dept_id: str,
        to_dept_id: str,
        title: str,
        payload: Dict[str, Any],
        priority: RequestPriority = RequestPriority.NORMAL,
        required_signoffs: Optional[List[str]] = None,
    ) -> InterDepartmentRequest:
        """Creates and routes a new inter-department request."""
        req = InterDepartmentRequest(
            request_id=f"req-{uuid.uuid4().hex[:8]}",
            from_dept_id=from_dept_id,
            to_dept_id=to_dept_id,
            title=title,
            payload=payload,
            priority=priority,
            required_signoffs=required_signoffs or [to_dept_id],
        )

        # Automatically assign to department head or available lead if target exists
        target_dept = self.departments.get(to_dept_id)
        if target_dept:
            if target_dept.head_member_id:
                req.assigned_member_id = target_dept.head_member_id
            req.status = RequestStatus.ACCEPTED

        self._requests[req.request_id] = req
        return req

    def escalate_request(self, request_id: str, reason: str, executive_dept_id: str) -> Optional[InterDepartmentRequest]:
        """Escalates a stalled or high-conflict request to Executive leadership."""
        req = self._requests.get(request_id)
        if not req:
            return None
        req.status = RequestStatus.ESCALATED
        req.to_dept_id = executive_dept_id
        req.payload["escalation_reason"] = reason
        req.priority = RequestPriority.CRITICAL

        exec_dept = self.departments.get(executive_dept_id)
        if exec_dept and exec_dept.head_member_id:
            req.assigned_member_id = exec_dept.head_member_id

        return req

    def resolve_request(
        self,
        request_id: str,
        approver_id: str,
        dept_id: str,
        resolution_notes: str,
    ) -> Optional[InterDepartmentRequest]:
        """Records sign-off and resolution for a request."""
        req = self._requests.get(request_id)
        if not req:
            return None

        req.sign_off(dept_id, approver_id)
        req.resolution = resolution_notes
        if not req.resolved_at:
            req.resolved_at = datetime.now(timezone.utc).isoformat()
            req.status = RequestStatus.COMPLETED

        return req

    def get_requests(
        self,
        dept_id: Optional[str] = None,
        status: Optional[RequestStatus] = None,
    ) -> List[InterDepartmentRequest]:
        """Queries requests filtered by department and/or status."""
        results = list(self._requests.values())
        if dept_id:
            results = [r for r in results if r.to_dept_id == dept_id or r.from_dept_id == dept_id]
        if status:
            results = [r for r in results if r.status == status]
        return results
