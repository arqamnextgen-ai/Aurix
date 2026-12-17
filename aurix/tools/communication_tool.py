"""Universal Tool Gateway adapters for Email and Calendar workflows.

Enforces risk tier classification:
- Drafting & Searching: RiskTier.LOW
- Outbound Sending: RiskTier.HIGH (gated by HumanApprovalQueue)
- Calendar Mutations: RiskTier.MEDIUM
"""

from datetime import datetime
from typing import Any, Dict, List, Optional

from aurix.tools.base import BaseTool, ToolResult
from aurix.security.risk_tiers import RiskTier
from aurix.integrations.communication import (
    EmailEngine,
    EmailMessage,
    EmailStatus,
    EmailTemplate,
    CalendarEngine,
    EventStatus,
)


class EmailWorkflowTool(BaseTool):
    """Tool adapter for email operations with governed outbound sending."""

    name = "email_workflow"
    description = "Drafts, searches, and sends emails with template rendering and outbound approval."
    risk_tier = RiskTier.HIGH  # Outbound sending is HIGH risk
    supports_dry_run = True

    def __init__(self, email_engine: Optional[EmailEngine] = None):
        self.engine = email_engine or EmailEngine()

    def execute(
        self,
        action: str,
        recipients: Optional[List[str]] = None,
        subject: Optional[str] = None,
        body: Optional[str] = None,
        email_id: Optional[str] = None,
        query: Optional[str] = None,
        template_id: Optional[str] = None,
        template_variables: Optional[Dict[str, Any]] = None,
        sender: Optional[str] = None,
        attachments: Optional[List[str]] = None,
        **kwargs: Any,
    ) -> ToolResult:
        """Executes email action: DRAFT, SEND, SEARCH, or DRAFT_FROM_TEMPLATE."""
        act = action.upper()

        try:
            if act == "DRAFT":
                if not recipients or not subject or body is None:
                    return ToolResult(
                        success=False,
                        output=None,
                        error="DRAFT requires 'recipients', 'subject', and 'body'.",
                    )
                msg = self.engine.draft_email(
                    recipients=recipients,
                    subject=subject,
                    body=body,
                    sender=sender,
                    attachments=attachments,
                )
                return ToolResult(success=True, output=msg.to_dict())

            elif act == "DRAFT_FROM_TEMPLATE":
                if not template_id or not recipients:
                    return ToolResult(
                        success=False,
                        output=None,
                        error="DRAFT_FROM_TEMPLATE requires 'template_id' and 'recipients'.",
                    )
                msg = self.engine.draft_from_template(
                    template_id=template_id,
                    variables=template_variables or {},
                    recipients=recipients,
                    sender=sender,
                    attachments=attachments,
                )
                return ToolResult(success=True, output=msg.to_dict())

            elif act == "SEND":
                if not email_id:
                    return ToolResult(
                        success=False,
                        output=None,
                        error="SEND action requires 'email_id'.",
                    )
                sent_msg = self.engine.send_email(email_id)
                return ToolResult(
                    success=True,
                    output={
                        "email_id": sent_msg.id,
                        "status": sent_msg.status.value,
                        "sent_at": sent_msg.sent_at,
                        "recipients": sent_msg.recipients,
                    },
                )

            elif act == "SEARCH":
                results = self.engine.search_emails(query=query)
                return ToolResult(
                    success=True,
                    output={"count": len(results), "emails": [m.to_dict() for m in results]},
                )

            else:
                return ToolResult(
                    success=False,
                    output=None,
                    error=f"Unsupported email action '{action}'. Allowed: DRAFT, DRAFT_FROM_TEMPLATE, SEND, SEARCH.",
                )

        except Exception as e:
            return ToolResult(success=False, output=None, error=f"Email execution failed: {str(e)}")


class CalendarWorkflowTool(BaseTool):
    """Tool adapter for calendar event scheduling, conflict detection, and ICS generation."""

    name = "calendar_workflow"
    description = "Schedules events, detects conflicts, finds free slots, and exports ICS files."
    risk_tier = RiskTier.MEDIUM
    supports_dry_run = True

    def __init__(self, calendar_engine: Optional[CalendarEngine] = None):
        self.engine = calendar_engine or CalendarEngine()

    def execute(
        self,
        action: str,
        title: Optional[str] = None,
        start_time: Optional[str] = None,
        end_time: Optional[str] = None,
        attendees: Optional[List[str]] = None,
        location: Optional[str] = "",
        description: Optional[str] = "",
        event_id: Optional[str] = None,
        duration_minutes: Optional[int] = 30,
        **kwargs: Any,
    ) -> ToolResult:
        """Executes calendar action: CREATE, CONFLICT_CHECK, FIND_SLOTS, CANCEL, EXPORT_ICS, LIST."""
        act = action.upper()

        try:
            if act == "CREATE":
                if not title or not start_time or not end_time or not attendees:
                    return ToolResult(
                        success=False,
                        output=None,
                        error="CREATE requires 'title', 'start_time', 'end_time', and 'attendees'.",
                    )
                st = datetime.fromisoformat(start_time)
                et = datetime.fromisoformat(end_time)
                evt = self.engine.create_event(
                    title=title,
                    start_time=st,
                    end_time=et,
                    attendees=attendees,
                    location=location or "",
                    description=description or "",
                )
                return ToolResult(success=True, output=evt.to_dict())

            elif act == "CONFLICT_CHECK":
                if not start_time or not end_time:
                    return ToolResult(
                        success=False,
                        output=None,
                        error="CONFLICT_CHECK requires 'start_time' and 'end_time'.",
                    )
                st = datetime.fromisoformat(start_time)
                et = datetime.fromisoformat(end_time)
                conflicts = self.engine.detect_conflicts(st, et, attendees=attendees)
                return ToolResult(
                    success=True,
                    output={
                        "has_conflict": len(conflicts) > 0,
                        "conflict_count": len(conflicts),
                        "conflicts": [c.to_dict() for c in conflicts],
                    },
                )

            elif act == "FIND_SLOTS":
                if not start_time or not end_time:
                    return ToolResult(
                        success=False,
                        output=None,
                        error="FIND_SLOTS requires 'start_time' and 'end_time'.",
                    )
                st = datetime.fromisoformat(start_time)
                et = datetime.fromisoformat(end_time)
                slots = self.engine.find_free_slots(
                    duration_minutes=duration_minutes or 30,
                    window_start=st,
                    window_end=et,
                    attendees=attendees,
                )
                return ToolResult(
                    success=True,
                    output={
                        "available_slots": [
                            {"start": s[0].isoformat(), "end": s[1].isoformat()} for s in slots
                        ]
                    },
                )

            elif act == "CANCEL":
                if not event_id:
                    return ToolResult(
                        success=False,
                        output=None,
                        error="CANCEL requires 'event_id'.",
                    )
                cancelled = self.engine.cancel_event(event_id)
                return ToolResult(success=cancelled, output={"event_id": event_id, "cancelled": cancelled})

            elif act == "EXPORT_ICS":
                if not event_id:
                    return ToolResult(
                        success=False,
                        output=None,
                        error="EXPORT_ICS requires 'event_id'.",
                    )
                ics = self.engine.export_ics(event_id)
                return ToolResult(success=True, output={"event_id": event_id, "ics_content": ics})

            elif act == "LIST":
                evts = self.engine.list_events()
                return ToolResult(
                    success=True,
                    output={"count": len(evts), "events": [e.to_dict() for e in evts]},
                )

            else:
                return ToolResult(
                    success=False,
                    output=None,
                    error=f"Unsupported calendar action '{action}'.",
                )

        except Exception as e:
            return ToolResult(success=False, output=None, error=f"Calendar execution failed: {str(e)}")
