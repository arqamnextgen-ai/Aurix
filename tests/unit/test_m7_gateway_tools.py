"""Unit tests for M7 Universal Tool Gateway adapters."""

import pytest

from aurix.tools.office_tools import OfficeDocGeneratorTool
from aurix.tools.communication_tool import EmailWorkflowTool, CalendarWorkflowTool
from aurix.tools.project_management_tool import ProjectManagementTool
from aurix.security.risk_tiers import RiskTier


def test_office_doc_generator_tool():
    tool = OfficeDocGeneratorTool()
    assert tool.name == "office_doc_generator"
    assert tool.risk_tier == RiskTier.LOW

    # PDF generation
    res_pdf = tool.execute(
        doc_type="PDF",
        title="AURIX Engineering Brief",
        data={
            "executive_summary": "Core kernel stable.",
            "kpis": {"Uptime": "99.99%"},
        },
    )
    assert res_pdf.success is True
    assert res_pdf.output["doc_type"] == "PDF"

    # XLSX calculation
    res_xlsx = tool.execute(
        doc_type="XLSX",
        title="Sprint Velocity",
        data={
            "columns": ["Sprint", "Points"],
            "rows": [{"Sprint": "S1", "Points": 20}, {"Sprint": "S2", "Points": 30}],
        },
    )
    assert res_xlsx.success is True
    metrics = res_xlsx.output["metrics"]
    assert metrics["Points"]["sum"] == 50.0
    assert metrics["Points"]["avg"] == 25.0


def test_email_workflow_tool():
    tool = EmailWorkflowTool()
    assert tool.name == "email_workflow"
    assert tool.risk_tier == RiskTier.HIGH

    # Draft
    res_draft = tool.execute(
        action="DRAFT",
        recipients=["vp@company.com"],
        subject="Release Note M7",
        body="Milestone 7 tools active.",
    )
    assert res_draft.success is True
    email_id = res_draft.output["id"]

    # Send
    res_send = tool.execute(action="SEND", email_id=email_id)
    assert res_send.success is True
    assert res_send.output["status"] == "SENT"


def test_calendar_workflow_tool():
    tool = CalendarWorkflowTool()
    assert tool.name == "calendar_workflow"
    assert tool.risk_tier == RiskTier.MEDIUM

    # Create event
    res = tool.execute(
        action="CREATE",
        title="Sprint 42 Retrospective",
        start_time="2026-10-10T14:00:00+00:00",
        end_time="2026-10-10T15:00:00+00:00",
        attendees=["dev@aurix.ai"],
    )
    assert res.success is True
    evt_id = res.output["id"]

    # Check conflicts
    res_conflict = tool.execute(
        action="CONFLICT_CHECK",
        start_time="2026-10-10T14:30:00+00:00",
        end_time="2026-10-10T15:30:00+00:00",
        attendees=["dev@aurix.ai"],
    )
    assert res_conflict.success is True
    assert res_conflict.output["has_conflict"] is True

    # Export ICS
    res_ics = tool.execute(action="EXPORT_ICS", event_id=evt_id)
    assert res_ics.success is True
    assert "BEGIN:VCALENDAR" in res_ics.output["ics_content"]


def test_project_management_tool():
    tool = ProjectManagementTool()
    assert tool.name == "project_management"
    assert tool.risk_tier == RiskTier.MEDIUM

    # Create Ticket
    res_ticket = tool.execute(
        action="CREATE_TICKET",
        title="Refactor Gateway",
        description="Optimize routing table lookup.",
        priority="HIGH",
        story_points=8,
    )
    assert res_ticket.success is True
    ticket_id = res_ticket.output["id"]

    # Update Ticket Status
    res_update = tool.execute(action="UPDATE_STATUS", ticket_id=ticket_id, status="DONE")
    assert res_update.success is True
    assert res_update.output["status"] == "DONE"

    # CRM Contact
    res_crm = tool.execute(
        action="CRM_ADD_CONTACT",
        contact_name="Sarah Connor",
        contact_email="sarah@skynet-resistance.org",
        company="Cyberdyne Systems",
        deal_value=500000.0,
    )
    assert res_crm.success is True
    assert res_crm.output["deal_value"] == 500000.0
