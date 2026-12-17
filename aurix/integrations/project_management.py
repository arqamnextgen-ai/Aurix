"""Project Management (Jira/Linear/GitHub) and CRM Workflow Engine.

Provides unified abstractions for agile sprint tracking, issue ticketing,
status pipelines, and sales/client CRM pipeline management.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
import uuid


class IssuePriority(str, Enum):
    """Priority level for project issues."""
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"
    BLOCKER = "BLOCKER"


class IssueStatus(str, Enum):
    """Kanban/Scrum workflow status."""
    BACKLOG = "BACKLOG"
    TODO = "TODO"
    IN_PROGRESS = "IN_PROGRESS"
    IN_REVIEW = "IN_REVIEW"
    DONE = "DONE"
    CANCELLED = "CANCELLED"


@dataclass
class IssueTicket:
    """Represents a work item or issue across project trackers."""
    id: str
    key: str
    title: str
    description: str
    priority: IssuePriority = IssuePriority.MEDIUM
    status: IssueStatus = IssueStatus.BACKLOG
    assignee: Optional[str] = None
    labels: List[str] = field(default_factory=list)
    story_points: Optional[int] = None
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        """Converts issue ticket to serializable dictionary."""
        return {
            "id": self.id,
            "key": self.key,
            "title": self.title,
            "description": self.description,
            "priority": self.priority.value,
            "status": self.status.value,
            "assignee": self.assignee,
            "labels": self.labels,
            "story_points": self.story_points,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }


class ProjectBoard:
    """Manages project tickets, sprint lifecycles, and board analytics."""

    def __init__(self, name: str, key_prefix: str = "AUR"):
        self.name = name
        self.key_prefix = key_prefix.upper()
        self._counter: int = 100
        self._tickets: Dict[str, IssueTicket] = {}

    def create_ticket(
        self,
        title: str,
        description: str,
        priority: IssuePriority = IssuePriority.MEDIUM,
        assignee: Optional[str] = None,
        story_points: Optional[int] = None,
        labels: Optional[List[str]] = None,
        initial_status: IssueStatus = IssueStatus.BACKLOG,
    ) -> IssueTicket:
        """Creates a new tracked issue ticket."""
        self._counter += 1
        ticket_id = f"issue-{uuid.uuid4().hex[:8]}"
        key = f"{self.key_prefix}-{self._counter}"

        ticket = IssueTicket(
            id=ticket_id,
            key=key,
            title=title,
            description=description,
            priority=priority,
            status=initial_status,
            assignee=assignee,
            labels=labels or [],
            story_points=story_points,
        )
        self._tickets[ticket_id] = ticket
        return ticket

    def find_ticket(self, id_or_key: str) -> Optional[IssueTicket]:
        """Looks up a ticket by either internal UUID or external Key."""
        if id_or_key in self._tickets:
            return self._tickets[id_or_key]
        for t in self._tickets.values():
            if t.key.upper() == id_or_key.upper():
                return t
        return None

    def update_status(self, id_or_key: str, new_status: IssueStatus) -> Optional[IssueTicket]:
        """Transitions ticket to a new workflow status."""
        ticket = self.find_ticket(id_or_key)
        if not ticket:
            return None
        ticket.status = new_status
        ticket.updated_at = datetime.now(timezone.utc).isoformat()
        return ticket

    def assign_ticket(self, id_or_key: str, assignee: str) -> Optional[IssueTicket]:
        """Assigns ticket to a team member or agent."""
        ticket = self.find_ticket(id_or_key)
        if not ticket:
            return None
        ticket.assignee = assignee
        ticket.updated_at = datetime.now(timezone.utc).isoformat()
        return ticket

    def list_tickets(
        self,
        status: Optional[IssueStatus] = None,
        assignee: Optional[str] = None,
        label: Optional[str] = None,
    ) -> List[IssueTicket]:
        """Filters tickets matching criteria."""
        results: List[IssueTicket] = []
        for t in self._tickets.values():
            if status and t.status != status:
                continue
            if assignee and t.assignee != assignee:
                continue
            if label and label not in t.labels:
                continue
            results.append(t)
        return results

    def get_metrics(self) -> Dict[str, Any]:
        """Calculates current board health metrics."""
        total = len(self._tickets)
        status_counts = {s.value: 0 for s in IssueStatus}
        total_points = 0
        completed_points = 0

        for t in self._tickets.values():
            status_counts[t.status.value] += 1
            pts = t.story_points or 0
            total_points += pts
            if t.status == IssueStatus.DONE:
                completed_points += pts

        done_count = status_counts[IssueStatus.DONE.value]
        completion_rate = (done_count / total * 100.0) if total > 0 else 0.0

        return {
            "board_name": self.name,
            "total_tickets": total,
            "status_distribution": status_counts,
            "total_story_points": total_points,
            "completed_story_points": completed_points,
            "completion_rate_percent": round(completion_rate, 1),
        }


class CRMStage(str, Enum):
    """Stages in the customer relationship pipeline."""
    LEAD = "LEAD"
    CONTACTED = "CONTACTED"
    QUALIFIED = "QUALIFIED"
    PROPOSAL = "PROPOSAL"
    NEGOTIATION = "NEGOTIATION"
    WON = "WON"
    LOST = "LOST"


@dataclass
class CRMContact:
    """Represents a customer or sales account."""
    id: str
    name: str
    email: str
    company: str
    stage: CRMStage = CRMStage.LEAD
    deal_value: float = 0.0
    notes: List[str] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    last_activity: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        """Converts contact to serializable dictionary."""
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "company": self.company,
            "stage": self.stage.value,
            "deal_value": self.deal_value,
            "notes": self.notes,
            "created_at": self.created_at,
            "last_activity": self.last_activity,
        }


class CRMPipeline:
    """Manages CRM client relationships and sales pipeline analytics."""

    def __init__(self, name: str = "Enterprise Sales Pipeline"):
        self.name = name
        self._contacts: Dict[str, CRMContact] = {}

    def add_contact(
        self,
        name: str,
        email: str,
        company: str,
        deal_value: float = 0.0,
        initial_stage: CRMStage = CRMStage.LEAD,
        initial_note: Optional[str] = None,
    ) -> CRMContact:
        """Registers a new CRM contact."""
        contact_id = f"crm-{uuid.uuid4().hex[:8]}"
        notes = [initial_note] if initial_note else []
        contact = CRMContact(
            id=contact_id,
            name=name,
            email=email,
            company=company,
            stage=initial_stage,
            deal_value=deal_value,
            notes=notes,
        )
        self._contacts[contact_id] = contact
        return contact

    def get_contact(self, contact_id: str) -> Optional[CRMContact]:
        """Retrieves contact by ID."""
        return self._contacts.get(contact_id)

    def update_stage(self, contact_id: str, new_stage: CRMStage) -> Optional[CRMContact]:
        """Moves contact to a different CRM stage."""
        c = self._contacts.get(contact_id)
        if not c:
            return None
        c.stage = new_stage
        c.last_activity = datetime.now(timezone.utc).isoformat()
        return c

    def add_note(self, contact_id: str, note: str) -> bool:
        """Appends an interaction note to the contact record."""
        c = self._contacts.get(contact_id)
        if not c:
            return False
        timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")
        c.notes.append(f"[{timestamp}] {note}")
        c.last_activity = datetime.now(timezone.utc).isoformat()
        return True

    def list_contacts(self, stage: Optional[CRMStage] = None) -> List[CRMContact]:
        """Lists contacts, optionally filtered by pipeline stage."""
        if stage:
            return [c for c in self._contacts.values() if c.stage == stage]
        return list(self._contacts.values())

    def get_pipeline_summary(self) -> Dict[str, Any]:
        """Calculates total deal values and stage distribution."""
        stage_counts = {s.value: 0 for s in CRMStage}
        total_value = 0.0
        won_value = 0.0

        for c in self._contacts.values():
            stage_counts[c.stage.value] += 1
            total_value += c.deal_value
            if c.stage == CRMStage.WON:
                won_value += c.deal_value

        return {
            "pipeline_name": self.name,
            "total_contacts": len(self._contacts),
            "stage_distribution": stage_counts,
            "total_pipeline_value": round(total_value, 2),
            "won_pipeline_value": round(won_value, 2),
        }
