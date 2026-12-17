"""Communication and Calendar Workflow Engine for Aurix.

Provides email messaging (drafting, templating, simulated SMTP dispatch, search)
and calendar scheduling (conflict detection, free-slot discovery, ICS export).
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from enum import Enum
import re
from typing import Any, Dict, List, Optional
import uuid


class EmailStatus(str, Enum):
    """Lifecycle status of an email."""
    DRAFT = "DRAFT"
    QUEUED = "QUEUED"
    SENT = "SENT"
    FAILED = "FAILED"
    RECEIVED = "RECEIVED"


@dataclass
class EmailMessage:
    """Represents an email message within Aurix."""
    id: str
    sender: str
    recipients: List[str]
    subject: str
    body: str
    status: EmailStatus = EmailStatus.DRAFT
    cc: List[str] = field(default_factory=list)
    bcc: List[str] = field(default_factory=list)
    attachments: List[str] = field(default_factory=list)
    headers: Dict[str, str] = field(default_factory=dict)
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    sent_at: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Converts email message to serializable dictionary."""
        return {
            "id": self.id,
            "sender": self.sender,
            "recipients": self.recipients,
            "subject": self.subject,
            "body": self.body,
            "status": self.status.value,
            "cc": self.cc,
            "bcc": self.bcc,
            "attachments": self.attachments,
            "headers": self.headers,
            "created_at": self.created_at,
            "sent_at": self.sent_at,
        }


@dataclass
class EmailTemplate:
    """Template for generating consistent transactional and operational emails."""
    template_id: str
    name: str
    subject_template: str
    body_template: str

    def render(self, variables: Dict[str, Any]) -> tuple[str, str]:
        """Renders subject and body with given variable substitutions."""
        rendered_subject = self.subject_template
        rendered_body = self.body_template

        for key, val in variables.items():
            pattern = re.compile(r"\{\{\s*" + re.escape(key) + r"\s*\}\}")
            rendered_subject = pattern.sub(str(val), rendered_subject)
            rendered_body = pattern.sub(str(val), rendered_body)

        return rendered_subject, rendered_body


class EmailEngine:
    """Manages email drafting, inbox search, templating, and dispatch."""

    def __init__(self, local_address: str = "aurix-agent@enterprise.local"):
        self.local_address = local_address
        self._emails: Dict[str, EmailMessage] = {}
        self._templates: Dict[str, EmailTemplate] = {}

    def register_template(self, template: EmailTemplate) -> None:
        """Registers a reusable email template."""
        self._templates[template.template_id] = template

    def get_template(self, template_id: str) -> Optional[EmailTemplate]:
        """Retrieves a registered template."""
        return self._templates.get(template_id)

    def draft_email(
        self,
        recipients: List[str],
        subject: str,
        body: str,
        sender: Optional[str] = None,
        cc: Optional[List[str]] = None,
        bcc: Optional[List[str]] = None,
        attachments: Optional[List[str]] = None,
    ) -> EmailMessage:
        """Creates a new email draft."""
        email_id = f"mail-{uuid.uuid4().hex[:8]}"
        msg = EmailMessage(
            id=email_id,
            sender=sender or self.local_address,
            recipients=recipients,
            subject=subject,
            body=body,
            status=EmailStatus.DRAFT,
            cc=cc or [],
            bcc=bcc or [],
            attachments=attachments or [],
        )
        self._emails[email_id] = msg
        return msg

    def draft_from_template(
        self,
        template_id: str,
        variables: Dict[str, Any],
        recipients: List[str],
        sender: Optional[str] = None,
        attachments: Optional[List[str]] = None,
    ) -> EmailMessage:
        """Renders a template and creates a draft."""
        tmpl = self._templates.get(template_id)
        if not tmpl:
            raise ValueError(f"Email template '{template_id}' not found.")
        subject, body = tmpl.render(variables)
        return self.draft_email(
            recipients=recipients,
            subject=subject,
            body=body,
            sender=sender,
            attachments=attachments,
        )

    def send_email(self, email_id: str) -> EmailMessage:
        """Sends an existing draft email."""
        msg = self._emails.get(email_id)
        if not msg:
            raise KeyError(f"Email '{email_id}' does not exist.")
        if msg.status == EmailStatus.SENT:
            return msg

        msg.status = EmailStatus.SENT
        msg.sent_at = datetime.now(timezone.utc).isoformat()
        return msg

    def receive_email(
        self,
        sender: str,
        recipients: List[str],
        subject: str,
        body: str,
        headers: Optional[Dict[str, str]] = None,
    ) -> EmailMessage:
        """Simulates receiving an inbound email into the system."""
        email_id = f"mail-in-{uuid.uuid4().hex[:8]}"
        msg = EmailMessage(
            id=email_id,
            sender=sender,
            recipients=recipients,
            subject=subject,
            body=body,
            status=EmailStatus.RECEIVED,
            headers=headers or {},
        )
        self._emails[email_id] = msg
        return msg

    def get_email(self, email_id: str) -> Optional[EmailMessage]:
        """Fetches an email by ID."""
        return self._emails.get(email_id)

    def search_emails(
        self,
        query: Optional[str] = None,
        status: Optional[EmailStatus] = None,
        sender: Optional[str] = None,
        recipient: Optional[str] = None,
    ) -> List[EmailMessage]:
        """Searches emails matching criteria."""
        results: List[EmailMessage] = []
        for msg in self._emails.values():
            if status and msg.status != status:
                continue
            if sender and sender.lower() not in msg.sender.lower():
                continue
            if recipient and not any(recipient.lower() in r.lower() for r in msg.recipients):
                continue
            if query:
                q_lower = query.lower()
                if (q_lower not in msg.subject.lower()) and (q_lower not in msg.body.lower()):
                    continue
            results.append(msg)
        return results


class EventStatus(str, Enum):
    """Lifecycle status of a calendar event."""
    CONFIRMED = "CONFIRMED"
    TENTATIVE = "TENTATIVE"
    CANCELLED = "CANCELLED"


@dataclass
class CalendarEvent:
    """Represents a scheduled calendar event."""
    id: str
    title: str
    start_time: datetime
    end_time: datetime
    attendees: List[str]
    location: str = ""
    description: str = ""
    status: EventStatus = EventStatus.CONFIRMED

    def to_dict(self) -> Dict[str, Any]:
        """Converts calendar event to serializable dictionary."""
        return {
            "id": self.id,
            "title": self.title,
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat(),
            "attendees": self.attendees,
            "location": self.location,
            "description": self.description,
            "status": self.status.value,
        }


class CalendarEngine:
    """Manages event scheduling, conflict detection, availability search, and ICS export."""

    def __init__(self):
        self._events: Dict[str, CalendarEvent] = {}

    def create_event(
        self,
        title: str,
        start_time: datetime,
        end_time: datetime,
        attendees: List[str],
        location: str = "",
        description: str = "",
        status: EventStatus = EventStatus.CONFIRMED,
    ) -> CalendarEvent:
        """Schedules a new calendar event."""
        if end_time <= start_time:
            raise ValueError("end_time must be strictly after start_time.")

        event_id = f"evt-{uuid.uuid4().hex[:8]}"
        event = CalendarEvent(
            id=event_id,
            title=title,
            start_time=start_time,
            end_time=end_time,
            attendees=attendees,
            location=location,
            description=description,
            status=status,
        )
        self._events[event_id] = event
        return event

    def get_event(self, event_id: str) -> Optional[CalendarEvent]:
        """Retrieves an event by ID."""
        return self._events.get(event_id)

    def cancel_event(self, event_id: str) -> bool:
        """Cancels an existing event."""
        event = self._events.get(event_id)
        if not event:
            return False
        event.status = EventStatus.CANCELLED
        return True

    def reschedule_event(
        self, event_id: str, new_start: datetime, new_end: datetime
    ) -> Optional[CalendarEvent]:
        """Reschedules an existing event to a new time window."""
        if new_end <= new_start:
            raise ValueError("new_end must be strictly after new_start.")
        event = self._events.get(event_id)
        if not event or event.status == EventStatus.CANCELLED:
            return None
        event.start_time = new_start
        event.end_time = new_end
        return event

    def detect_conflicts(
        self,
        start_time: datetime,
        end_time: datetime,
        attendees: Optional[List[str]] = None,
        exclude_event_id: Optional[str] = None,
    ) -> List[CalendarEvent]:
        """Detects overlapping active events for the given time window and attendees."""
        conflicts: List[CalendarEvent] = []
        target_attendees = set(attendees) if attendees else None

        for evt in self._events.values():
            if evt.id == exclude_event_id or evt.status == EventStatus.CANCELLED:
                continue

            # Check time interval overlap: start < evt.end_time AND end > evt.start_time
            overlaps = (start_time < evt.end_time) and (end_time > evt.start_time)
            if not overlaps:
                continue

            # If attendees specified, check if there is an overlapping participant
            if target_attendees:
                shared = set(evt.attendees).intersection(target_attendees)
                if not shared:
                    continue

            conflicts.append(evt)

        return conflicts

    def find_free_slots(
        self,
        duration_minutes: int,
        window_start: datetime,
        window_end: datetime,
        attendees: Optional[List[str]] = None,
        step_minutes: int = 30,
    ) -> List[tuple[datetime, datetime]]:
        """Finds non-conflicting time slots within a bounding window."""
        free_slots: List[tuple[datetime, datetime]] = []
        slot_delta = timedelta(minutes=duration_minutes)
        step_delta = timedelta(minutes=step_minutes)

        current_start = window_start
        while current_start + slot_delta <= window_end:
            current_end = current_start + slot_delta
            conflicts = self.detect_conflicts(current_start, current_end, attendees)
            if not conflicts:
                free_slots.append((current_start, current_end))
            current_start += step_delta

        return free_slots

    def list_events(
        self,
        start_after: Optional[datetime] = None,
        end_before: Optional[datetime] = None,
        attendee: Optional[str] = None,
    ) -> List[CalendarEvent]:
        """Lists events matching filtering criteria."""
        results: List[CalendarEvent] = []
        for evt in self._events.values():
            if evt.status == EventStatus.CANCELLED:
                continue
            if start_after and evt.end_time < start_after:
                continue
            if end_before and evt.start_time > end_before:
                continue
            if attendee and attendee not in evt.attendees:
                continue
            results.append(evt)
        return sorted(results, key=lambda x: x.start_time)

    def export_ics(self, event_id: str) -> str:
        """Generates an RFC 5545 compliant iCalendar string for the event."""
        event = self._events.get(event_id)
        if not event:
            raise KeyError(f"Event '{event_id}' not found.")

        dtstart = event.start_time.strftime("%Y%m%dT%H%M%SZ")
        dtend = event.end_time.strftime("%Y%m%dT%H%M%SZ")
        attendees_str = "\n".join([f"ATTENDEE;CN={a}:mailto:{a}" for a in event.attendees])

        return (
            "BEGIN:VCALENDAR\n"
            "VERSION:2.0\n"
            "PRODID:-//AURIX Operating Platform//Milestone 7//EN\n"
            "BEGIN:VEVENT\n"
            f"UID:{event.id}@aurix.local\n"
            f"DTSTAMP:{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}\n"
            f"DTSTART:{dtstart}\n"
            f"DTEND:{dtend}\n"
            f"SUMMARY:{event.title}\n"
            f"DESCRIPTION:{event.description}\n"
            f"LOCATION:{event.location}\n"
            f"STATUS:{event.status.value}\n"
            f"{attendees_str}\n"
            "END:VEVENT\n"
            "END:VCALENDAR\n"
        )
