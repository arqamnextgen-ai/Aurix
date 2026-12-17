"""Unit tests for Aurix Communication Engine (Email & Calendar)."""

from datetime import datetime, timedelta, timezone
import pytest

from aurix.integrations.communication import (
    EmailEngine,
    EmailMessage,
    EmailStatus,
    EmailTemplate,
    CalendarEngine,
    CalendarEvent,
    EventStatus,
)


def test_email_drafting_and_templating():
    engine = EmailEngine(local_address="lead@aurix.ai")

    # 1. Direct Draft
    draft = engine.draft_email(
        recipients=["ceo@enterprise.com"],
        subject="Sprint 42 Status Update",
        body="Sprint goals achieved with 100% test coverage.",
        cc=["cto@enterprise.com"],
    )
    assert draft.id.startswith("mail-")
    assert draft.status == EmailStatus.DRAFT
    assert draft.sender == "lead@aurix.ai"
    assert "ceo@enterprise.com" in draft.recipients

    # 2. Templated Draft
    tmpl = EmailTemplate(
        template_id="stakeholder-brief",
        name="Stakeholder Executive Brief",
        subject_template="[Aurix Report] {{project}} - Milestone {{milestone}}",
        body_template="Dear {{name}},\n\nMilestone {{milestone}} of {{project}} has completed successfully.\nBest,\nAURIX Agent",
    )
    engine.register_template(tmpl)

    templated_msg = engine.draft_from_template(
        template_id="stakeholder-brief",
        variables={"project": "Phoenix", "milestone": "M7", "name": "Mohmmed Arqam"},
        recipients=["founder@aurix.ai"],
    )
    assert templated_msg.subject == "[Aurix Report] Phoenix - Milestone M7"
    assert "Dear Mohmmed Arqam" in templated_msg.body

    # 3. Sending
    sent = engine.send_email(templated_msg.id)
    assert sent.status == EmailStatus.SENT
    assert sent.sent_at is not None


def test_email_search_and_filtering():
    engine = EmailEngine()
    engine.draft_email(
        recipients=["sec-ops@aurix.ai"],
        subject="Security Incident Report #441",
        body="All firewall boundaries intact.",
    )
    engine.draft_email(
        recipients=["finance@aurix.ai"],
        subject="Q3 Infrastructure Budget",
        body="Cloud spend within projected limits.",
    )

    # Search by keyword
    sec_results = engine.search_emails(query="Incident")
    assert len(sec_results) == 1
    assert "441" in sec_results[0].subject

    # Search by recipient
    fin_results = engine.search_emails(recipient="finance")
    assert len(fin_results) == 1
    assert "Budget" in fin_results[0].subject


def test_calendar_creation_and_conflict_detection():
    engine = CalendarEngine()
    base_time = datetime(2026, 10, 9, 10, 0, tzinfo=timezone.utc)

    # Event 1: 10:00 - 11:00
    evt1 = engine.create_event(
        title="Architecture Review",
        start_time=base_time,
        end_time=base_time + timedelta(hours=1),
        attendees=["alice@aurix.ai", "bob@aurix.ai"],
        location="Conf Room Alpha",
    )
    assert evt1.id.startswith("evt-")
    assert evt1.status == EventStatus.CONFIRMED

    # Event 2: Overlapping 10:30 - 11:30 with Alice
    conflicts = engine.detect_conflicts(
        start_time=base_time + timedelta(minutes=30),
        end_time=base_time + timedelta(hours=1, minutes=30),
        attendees=["alice@aurix.ai"],
    )
    assert len(conflicts) == 1
    assert conflicts[0].id == evt1.id

    # Non-overlapping window: 12:00 - 13:00
    no_conflicts = engine.detect_conflicts(
        start_time=base_time + timedelta(hours=2),
        end_time=base_time + timedelta(hours=3),
        attendees=["alice@aurix.ai"],
    )
    assert len(no_conflicts) == 0


def test_calendar_free_slots_and_ics_export():
    engine = CalendarEngine()
    window_start = datetime(2026, 10, 9, 9, 0, tzinfo=timezone.utc)
    window_end = datetime(2026, 10, 9, 13, 0, tzinfo=timezone.utc)

    # Schedule event 10:00 - 11:00
    evt = engine.create_event(
        title="Leadership Sync",
        start_time=datetime(2026, 10, 9, 10, 0, tzinfo=timezone.utc),
        end_time=datetime(2026, 10, 9, 11, 0, tzinfo=timezone.utc),
        attendees=["lead@aurix.ai"],
    )

    # Find 60-min slots
    slots = engine.find_free_slots(
        duration_minutes=60,
        window_start=window_start,
        window_end=window_end,
        attendees=["lead@aurix.ai"],
    )
    # Available should include 9:00-10:00, 11:00-12:00, 11:30-12:30, 12:00-13:00
    assert len(slots) >= 3

    # Export RFC 5545 ICS
    ics = engine.export_ics(evt.id)
    assert "BEGIN:VCALENDAR" in ics
    assert "BEGIN:VEVENT" in ics
    assert "SUMMARY:Leadership Sync" in ics
    assert "END:VCALENDAR" in ics
