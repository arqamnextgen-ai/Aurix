"""Aurix Enterprise Integrations Package.

Provides communication (Email, Calendar), Project Management (Jira, Linear, GitHub),
and CRM integrations.
"""

from aurix.integrations.communication import (
    EmailMessage,
    EmailStatus,
    EmailTemplate,
    EmailEngine,
    CalendarEvent,
    EventStatus,
    CalendarEngine,
)

__all__ = [
    "EmailMessage",
    "EmailStatus",
    "EmailTemplate",
    "EmailEngine",
    "CalendarEvent",
    "EventStatus",
    "CalendarEngine",
]
