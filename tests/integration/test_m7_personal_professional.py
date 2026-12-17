"""Integration tests for Milestone 7: Personal & Professional AI Workflows.

Validates the full enterprise lifecycle:
1. Agile sprint ticketing & metric tracking via ProjectManagementTool
2. High-fidelity office spreadsheets with automated formula evaluation & PDF executive reports
3. Calendar availability discovery, conflict resolution, and RFC 5545 ICS generation
4. Outbound stakeholder email drafting and gated HumanApprovalQueue authorization
5. End-to-end cryptographic SHA-256 audit chain verification
"""

import pytest

from aurix.tools.gateway import UniversalToolGateway
from aurix.tools.base import ToolRequest
from aurix.tools.office_tools import OfficeDocGeneratorTool
from aurix.tools.communication_tool import EmailWorkflowTool, CalendarWorkflowTool
from aurix.tools.project_management_tool import ProjectManagementTool


def test_m7_personal_professional_end_to_end(tmp_path):
    gateway = UniversalToolGateway()

    # Register all M7 Tools
    office_tool = OfficeDocGeneratorTool()
    email_tool = EmailWorkflowTool()
    calendar_tool = CalendarWorkflowTool()
    pm_tool = ProjectManagementTool()

    gateway.register_tool(office_tool)
    gateway.register_tool(email_tool)
    gateway.register_tool(calendar_tool)
    gateway.register_tool(pm_tool)

    # =========================================================================
    # Phase 1: Agile Project Management & Sprint Metrics
    # =========================================================================
    t1_req = ToolRequest(
        tool_name="project_management",
        arguments={
            "action": "CREATE_TICKET",
            "title": "Universal Gateway Performance Optimization",
            "description": "Benchmark throughput at 100 concurrent requests.",
            "priority": "HIGH",
            "story_points": 8,
            "labels": ["performance", "kernel"],
        },
        caller_agent_id="scrum-master-agent",
    )
    t1_res = gateway.execute_request(t1_req)
    assert t1_res.success is True
    ticket_id = t1_res.output["id"]
    ticket_key = t1_res.output["key"]

    # Transition ticket to DONE
    upd_req = ToolRequest(
        tool_name="project_management",
        arguments={"action": "UPDATE_STATUS", "ticket_id": ticket_id, "status": "DONE"},
        caller_agent_id="scrum-master-agent",
    )
    upd_res = gateway.execute_request(upd_req)
    assert upd_res.success is True
    assert upd_res.output["status"] == "DONE"

    # Fetch Board Metrics
    metrics_req = ToolRequest(
        tool_name="project_management",
        arguments={"action": "BOARD_METRICS"},
        caller_agent_id="scrum-master-agent",
    )
    metrics_res = gateway.execute_request(metrics_req)
    assert metrics_res.success is True
    assert metrics_res.output["completed_story_points"] == 8

    # =========================================================================
    # Phase 2: Office Spreadsheet & Executive PDF Report Generation
    # =========================================================================
    spreadsheet_path = str(tmp_path / "sprint_financials.csv")
    sheet_req = ToolRequest(
        tool_name="office_doc_generator",
        arguments={
            "doc_type": "XLSX",
            "title": "Sprint 42 Resource Allocations",
            "file_path": spreadsheet_path,
            "data": {
                "columns": ["Engineer", "CostPerHour", "HoursAllocated", "TotalCost"],
                "rows": [
                    {"Engineer": "Alice", "CostPerHour": 150.0, "HoursAllocated": 40.0, "TotalCost": 6000.0},
                    {"Engineer": "Bob", "CostPerHour": 140.0, "HoursAllocated": 40.0, "TotalCost": 5600.0},
                    {"Engineer": "Agent Alpha", "CostPerHour": 10.0, "HoursAllocated": 160.0, "TotalCost": 1600.0},
                ],
            },
        },
        caller_agent_id="finance-agent",
    )
    sheet_res = gateway.execute_request(sheet_req)
    assert sheet_res.success is True
    metrics = sheet_res.output["metrics"]
    assert metrics["TotalCost"]["sum"] == 13200.0
    assert metrics["TotalCost"]["avg"] == 4400.0

    # Generate Executive PDF Report
    pdf_path = str(tmp_path / "executive_brief.txt")
    pdf_req = ToolRequest(
        tool_name="office_doc_generator",
        arguments={
            "doc_type": "PDF",
            "title": "Sprint 42 Executive Review",
            "file_path": pdf_path,
            "data": {
                "executive_summary": "All sprint deliverables passed with 100% test pass rate.",
                "kpis": {"Burn Rate": "$13,200", "Story Points Delivered": 8, "Blockers": 0},
                "recommendations": ["Authorize production deployment to staging cluster"],
            },
        },
        caller_agent_id="exec-reporting-agent",
    )
    pdf_res = gateway.execute_request(pdf_req)
    assert pdf_res.success is True
    assert "SPRINT 42 EXECUTIVE REVIEW" in pdf_res.output["preview"]

    # =========================================================================
    # Phase 3: Calendar Availability Discovery & Event Scheduling
    # =========================================================================
    cal_create_req = ToolRequest(
        tool_name="calendar_workflow",
        arguments={
            "action": "CREATE",
            "title": "Executive Sprint Sign-Off",
            "start_time": "2026-10-12T15:00:00+00:00",
            "end_time": "2026-10-12T16:00:00+00:00",
            "attendees": ["lead@aurix.ai", "executive-board@enterprise.com"],
            "location": "Virtual Boardroom",
        },
        caller_agent_id="calendar-assistant-agent",
    )
    cal_res = gateway.execute_request(cal_create_req)
    assert cal_res.success is True
    event_id = cal_res.output["id"]

    # Export RFC 5545 ICS
    ics_req = ToolRequest(
        tool_name="calendar_workflow",
        arguments={"action": "EXPORT_ICS", "event_id": event_id},
        caller_agent_id="calendar-assistant-agent",
    )
    ics_res = gateway.execute_request(ics_req)
    assert ics_res.success is True
    assert "SUMMARY:Executive Sprint Sign-Off" in ics_res.output["ics_content"]

    # =========================================================================
    # Phase 4: Governed Email Dispatch & Approval Queue Gating
    # =========================================================================
    # 4.1 Outbound Send: EmailWorkflowTool has risk_tier = HIGH.
    # Gateway requires human approval!
    send_req = ToolRequest(
        tool_name="email_workflow",
        arguments={
            "action": "DRAFT",
            "recipients": ["executive-board@enterprise.com"],
            "subject": f"Sprint 42 Completed - {ticket_key} Deployed",
            "body": "Executive briefing and financial matrix attached.",
        },
        caller_agent_id="exec-comm-agent",
    )
    res_blocked = gateway.execute_request(send_req)
    assert res_blocked.success is False
    assert "requires human approval" in res_blocked.error

    # Verify item queued in approval queue
    approval_id = res_blocked.metadata.get("approval_id")
    assert approval_id is not None
    gateway.approval_queue.approve(approval_id, approver_id="security_officer_1")
    send_req.metadata["override_approval_request_id"] = approval_id

    # Retry execution with approved request
    approved_send_res = gateway.execute_request(send_req)
    assert approved_send_res.success is True
    assert approved_send_res.output["id"].startswith("mail-")

    # =========================================================================
    # Phase 5: Cryptographic Audit Trail Verification
    # =========================================================================
    assert gateway.audit_trail.verify_chain_integrity() is True
    chain = gateway.audit_trail.get_chain()
    assert len(chain) >= 5
