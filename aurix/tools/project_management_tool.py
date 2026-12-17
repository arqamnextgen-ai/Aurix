"""Universal Tool Gateway adapter for Project Management and CRM pipelines.

Provides issue ticketing, sprint board operations, and CRM customer pipeline operations.
"""

from typing import Any, Dict, List, Optional

from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier
from aurix.integrations.project_management import (
    ProjectBoard,
    IssuePriority,
    IssueStatus,
    CRMPipeline,
    CRMStage,
)


class ProjectManagementTool(BaseTool):
    """Tool adapter for managing agile tickets, project boards, and CRM pipelines."""

    name = "project_management"
    description = "Manages issue tracking tickets (Jira/Linear/GitHub) and CRM customer pipelines."
    risk_tier = RiskTier.MEDIUM
    supports_dry_run = True

    def __init__(
        self,
        board: Optional[ProjectBoard] = None,
        crm: Optional[CRMPipeline] = None,
    ):
        self.board = board or ProjectBoard(name="AURIX Master Project", key_prefix="AUR")
        self.crm = crm or CRMPipeline(name="Enterprise CRM")

    def execute(
        self,
        action: str,
        title: Optional[str] = None,
        description: Optional[str] = None,
        priority: Optional[str] = "MEDIUM",
        assignee: Optional[str] = None,
        story_points: Optional[int] = None,
        labels: Optional[List[str]] = None,
        ticket_id: Optional[str] = None,
        status: Optional[str] = None,
        contact_name: Optional[str] = None,
        contact_email: Optional[str] = None,
        company: Optional[str] = None,
        deal_value: Optional[float] = 0.0,
        stage: Optional[str] = None,
        note: Optional[str] = None,
        **kwargs: Any,
    ) -> ToolResult:
        """Executes project management or CRM action."""
        act = action.upper()

        try:
            # Ticket Operations
            if act == "CREATE_TICKET":
                if not title or not description:
                    return ToolResult(
                        success=False,
                        output=None,
                        error="CREATE_TICKET requires 'title' and 'description'.",
                    )
                prio_enum = IssuePriority[priority.upper()] if priority else IssuePriority.MEDIUM
                ticket = self.board.create_ticket(
                    title=title,
                    description=description,
                    priority=prio_enum,
                    assignee=assignee,
                    story_points=story_points,
                    labels=labels,
                )
                return ToolResult(success=True, output=ticket.to_dict())

            elif act == "UPDATE_STATUS":
                if not ticket_id or not status:
                    return ToolResult(
                        success=False,
                        output=None,
                        error="UPDATE_STATUS requires 'ticket_id' and 'status'.",
                    )
                status_enum = IssueStatus[status.upper()]
                updated = self.board.update_status(ticket_id, status_enum)
                if not updated:
                    return ToolResult(
                        success=False,
                        output=None,
                        error=f"Ticket '{ticket_id}' not found.",
                    )
                return ToolResult(success=True, output=updated.to_dict())

            elif act == "ASSIGN_TICKET":
                if not ticket_id or not assignee:
                    return ToolResult(
                        success=False,
                        output=None,
                        error="ASSIGN_TICKET requires 'ticket_id' and 'assignee'.",
                    )
                updated = self.board.assign_ticket(ticket_id, assignee)
                if not updated:
                    return ToolResult(
                        success=False,
                        output=None,
                        error=f"Ticket '{ticket_id}' not found.",
                    )
                return ToolResult(success=True, output=updated.to_dict())

            elif act == "LIST_TICKETS":
                status_enum = IssueStatus[status.upper()] if status else None
                tickets = self.board.list_tickets(status=status_enum, assignee=assignee)
                return ToolResult(
                    success=True,
                    output={"count": len(tickets), "tickets": [t.to_dict() for t in tickets]},
                )

            elif act == "BOARD_METRICS":
                metrics = self.board.get_metrics()
                return ToolResult(success=True, output=metrics)

            # CRM Operations
            elif act == "CRM_ADD_CONTACT":
                if not contact_name or not contact_email or not company:
                    return ToolResult(
                        success=False,
                        output=None,
                        error="CRM_ADD_CONTACT requires 'contact_name', 'contact_email', and 'company'.",
                    )
                stage_enum = CRMStage[stage.upper()] if stage else CRMStage.LEAD
                contact = self.crm.add_contact(
                    name=contact_name,
                    email=contact_email,
                    company=company,
                    deal_value=deal_value or 0.0,
                    initial_stage=stage_enum,
                    initial_note=note,
                )
                return ToolResult(success=True, output=contact.to_dict())

            elif act == "CRM_UPDATE_STAGE":
                if not kwargs.get("contact_id") or not stage:
                    return ToolResult(
                        success=False,
                        output=None,
                        error="CRM_UPDATE_STAGE requires 'contact_id' and 'stage'.",
                    )
                stage_enum = CRMStage[stage.upper()]
                c = self.crm.update_stage(kwargs.get("contact_id"), stage_enum)
                if not c:
                    return ToolResult(
                        success=False,
                        output=None,
                        error=f"Contact '{kwargs.get('contact_id')}' not found.",
                    )
                return ToolResult(success=True, output=c.to_dict())

            elif act == "CRM_PIPELINE_SUMMARY":
                summary = self.crm.get_pipeline_summary()
                return ToolResult(success=True, output=summary)

            else:
                return ToolResult(
                    success=False,
                    output=None,
                    error=f"Unsupported action '{action}'.",
                )

        except Exception as e:
            return ToolResult(success=False, output=None, error=f"Project management error: {str(e)}")
