"""Universal Tool Gateway adapter for Organization & AI Department Hierarchy.

Provides governed access to departmental management, inter-department delegation,
escalation handling, and team memory via the UniversalToolGateway.
"""

from typing import Any, Dict, List, Optional
import uuid

from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier
from aurix.organization.department import (
    Department,
    DepartmentType,
    DepartmentMember,
    DepartmentRole,
)
from aurix.organization.delegation_protocol import (
    RequestPriority,
    RequestStatus,
)
from aurix.organization.organization_brain import OrganizationBrain


class OrganizationTool(BaseTool):
    """Tool adapter for corporate AI department hierarchies and cross-department routing."""

    name = "organization"
    description = (
        "Manages virtual AI departments, inter-department delegation protocols, "
        "hierarchical escalations, and shared departmental memory."
    )
    risk_tier = RiskTier.MEDIUM
    supports_dry_run = True

    def __init__(self, brain: Optional[OrganizationBrain] = None):
        self.brain = brain or OrganizationBrain()

    def execute(
        self,
        action: str,
        department_id: Optional[str] = None,
        department_name: Optional[str] = None,
        dept_type: Optional[str] = None,
        member_id: Optional[str] = None,
        member_name: Optional[str] = None,
        role: Optional[str] = None,
        agent_id: Optional[str] = None,
        from_dept_id: Optional[str] = None,
        to_dept_id: Optional[str] = None,
        title: Optional[str] = None,
        payload: Optional[Dict[str, Any]] = None,
        priority: Optional[str] = None,
        request_id: Optional[str] = None,
        approver_id: Optional[str] = None,
        resolution_notes: Optional[str] = None,
        reason: Optional[str] = None,
        executive_dept_id: Optional[str] = None,
        memory_key: Optional[str] = None,
        memory_value: Optional[Any] = None,
        **kwargs: Any,
    ) -> ToolResult:
        """Executes organizational operations."""
        act = action.upper()

        try:
            if act == "CREATE_DEPARTMENT":
                if not department_id or not department_name or not dept_type:
                    return ToolResult(
                        success=False, output=None,
                        error="CREATE_DEPARTMENT requires 'department_id', 'department_name', and 'dept_type'.",
                    )
                dtype = DepartmentType[dept_type.upper()]
                dept = Department(department_id=department_id, name=department_name, dept_type=dtype)
                self.brain.register_department(dept)
                return ToolResult(success=True, output=dept.to_dict())

            elif act == "ADD_MEMBER":
                if not department_id or not member_id or not member_name or not role:
                    return ToolResult(
                        success=False, output=None,
                        error="ADD_MEMBER requires 'department_id', 'member_id', 'member_name', and 'role'.",
                    )
                dept = self.brain.get_department(department_id)
                if not dept:
                    return ToolResult(success=False, output=None, error=f"Department '{department_id}' not found.")
                mrole = DepartmentRole[role.upper()]
                member = DepartmentMember(
                    member_id=member_id,
                    name=member_name,
                    department_id=department_id,
                    role=mrole,
                    agent_id=agent_id or f"agent-{uuid.uuid4().hex[:6]}",
                )
                dept.add_member(member)
                return ToolResult(success=True, output=member.to_dict())

            elif act == "DELEGATE_REQUEST":
                if not from_dept_id or not to_dept_id or not title:
                    return ToolResult(
                        success=False, output=None,
                        error="DELEGATE_REQUEST requires 'from_dept_id', 'to_dept_id', and 'title'.",
                    )
                prio = RequestPriority[priority.upper()] if priority else RequestPriority.NORMAL
                req = self.brain.router.submit_request(
                    from_dept_id=from_dept_id,
                    to_dept_id=to_dept_id,
                    title=title,
                    payload=payload or {},
                    priority=prio,
                )
                return ToolResult(success=True, output=req.to_dict())

            elif act == "RESOLVE_REQUEST":
                if not request_id or not approver_id or not department_id:
                    return ToolResult(
                        success=False, output=None,
                        error="RESOLVE_REQUEST requires 'request_id', 'approver_id', and 'department_id'.",
                    )
                resolved = self.brain.router.resolve_request(
                    request_id=request_id,
                    approver_id=approver_id,
                    dept_id=department_id,
                    resolution_notes=resolution_notes or "Approved and verified",
                )
                if not resolved:
                    return ToolResult(success=False, output=None, error=f"Request '{request_id}' not found.")
                return ToolResult(success=True, output=resolved.to_dict())

            elif act == "ESCALATE_REQUEST":
                if not request_id or not reason or not executive_dept_id:
                    return ToolResult(
                        success=False, output=None,
                        error="ESCALATE_REQUEST requires 'request_id', 'reason', and 'executive_dept_id'.",
                    )
                escalated = self.brain.router.escalate_request(
                    request_id=request_id,
                    reason=reason,
                    executive_dept_id=executive_dept_id,
                )
                if not escalated:
                    return ToolResult(success=False, output=None, error=f"Request '{request_id}' not found.")
                return ToolResult(success=True, output=escalated.to_dict())

            elif act == "WRITE_MEMORY":
                if not memory_key or memory_value is None:
                    return ToolResult(success=False, output=None, error="WRITE_MEMORY requires 'memory_key' and 'memory_value'.")
                if department_id:
                    dept = self.brain.get_department(department_id)
                    if not dept:
                        return ToolResult(success=False, output=None, error=f"Department '{department_id}' not found.")
                    dept.write_memory(memory_key, memory_value)
                else:
                    self.brain.set_global_policy(memory_key, memory_value)
                return ToolResult(success=True, output={"stored_key": memory_key, "department_id": department_id})

            elif act == "READ_MEMORY":
                if not memory_key:
                    return ToolResult(success=False, output=None, error="READ_MEMORY requires 'memory_key'.")
                if department_id:
                    dept = self.brain.get_department(department_id)
                    val = dept.read_memory(memory_key) if dept else None
                else:
                    val = self.brain.get_global_policy(memory_key)
                return ToolResult(success=True, output={"key": memory_key, "value": val})

            elif act == "GET_HIERARCHY":
                hierarchy = self.brain.get_organization_hierarchy()
                return ToolResult(success=True, output=hierarchy)

            else:
                return ToolResult(
                    success=False, output=None,
                    error=f"Unsupported organization action '{action}'.",
                )

        except Exception as exc:
            return ToolResult(success=False, output=None, error=f"Error executing '{action}': {str(exc)}")
