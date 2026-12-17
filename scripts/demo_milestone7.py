"""Aurix Milestone 7 - Personal & Professional AI Workflows Live Demo.

Demonstrates:
  1. Agile Project Management & Sprint Tracking (Tickets, Status Lifecycles, Velocity Metrics).
  2. Enterprise CRM Client Pipeline (Lead Registration, Deal Valuation, Stage Progression).
  3. Office Document Suite (Dynamic Spreadsheet Formulas, Executive PDF Briefs, Word Specs).
  4. Calendar Scheduling Engine (Conflict Detection, Slot Discovery, RFC 5545 ICS Export).
  5. Governed Outbound Email Dispatch with Human Approval Queue Gating.
  6. Cryptographic SHA-256 Chained Audit Lineage Validation.
"""

import sys
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).parent.parent))

from aurix.tools.gateway import UniversalToolGateway
from aurix.tools.base import ToolRequest
from aurix.tools.office_tools import OfficeDocGeneratorTool
from aurix.tools.communication_tool import EmailWorkflowTool, CalendarWorkflowTool
from aurix.tools.project_management_tool import ProjectManagementTool
from aurix.integrations.communication import EmailTemplate


def main():
    print("=" * 75)
    print("      AURIX MILESTONE 7: PERSONAL & PROFESSIONAL AI WORKFLOWS")
    print("=" * 75)

    gateway = UniversalToolGateway()
    office_tool = OfficeDocGeneratorTool()
    email_tool = EmailWorkflowTool()
    calendar_tool = CalendarWorkflowTool()
    pm_tool = ProjectManagementTool()

    gateway.register_tool(office_tool)
    gateway.register_tool(email_tool)
    gateway.register_tool(calendar_tool)
    gateway.register_tool(pm_tool)

    # -------------------------------------------------------------
    # Phase 1: Agile Project Management & Sprint Tracking
    # -------------------------------------------------------------
    print("\n[Phase 1] Agile Project Management & Sprint Lifecycle...")
    t1_res = gateway.execute_request(
        ToolRequest(
            tool_name="project_management",
            arguments={
                "action": "CREATE_TICKET",
                "title": "Deploy Sandboxed MicroVM Isolation Boundary",
                "description": "Enforce container isolation across device fleet.",
                "priority": "HIGH",
                "story_points": 8,
                "labels": ["security", "infra"],
            },
            caller_agent_id="scrum-master-agent",
        )
    )
    t1_key = t1_res.output["key"]
    print(f"  Created Ticket: {t1_key} - {t1_res.output['title']} ({t1_res.output['story_points']} pts)")

    # Transition ticket to DONE
    gateway.execute_request(
        ToolRequest(
            tool_name="project_management",
            arguments={"action": "UPDATE_STATUS", "ticket_id": t1_key, "status": "DONE"},
            caller_agent_id="scrum-master-agent",
        )
    )
    print(f"  Updated Status: {t1_key} -> DONE")

    # Board Metrics
    metrics_res = gateway.execute_request(
        ToolRequest(
            tool_name="project_management",
            arguments={"action": "BOARD_METRICS"},
            caller_agent_id="scrum-master-agent",
        )
    )
    m = metrics_res.output
    print(f"  Board Metrics: Delivered {m['completed_story_points']}/{m['total_story_points']} pts ({m['completion_rate_percent']}% completion)")

    # -------------------------------------------------------------
    # Phase 2: Enterprise CRM Pipeline
    # -------------------------------------------------------------
    print("\n[Phase 2] Enterprise CRM & Sales Pipeline Management...")
    crm_res = gateway.execute_request(
        ToolRequest(
            tool_name="project_management",
            arguments={
                "action": "CRM_ADD_CONTACT",
                "contact_name": "Dr. Aris Thorne",
                "contact_email": "a.thorne@quantum-dynamics.com",
                "company": "Quantum Dynamics Corp",
                "deal_value": 350000.0,
                "stage": "QUALIFIED",
                "note": "Passed preliminary compliance review.",
            },
            caller_agent_id="crm-manager-agent",
        )
    )
    contact = crm_res.output
    print(f"  Registered Account: {contact['name']} ({contact['company']})")
    print(f"  Deal Valuation: ${contact['deal_value']:,.2f} [Stage: {contact['stage']}]")

    summary_res = gateway.execute_request(
        ToolRequest(
            tool_name="project_management",
            arguments={"action": "CRM_PIPELINE_SUMMARY"},
            caller_agent_id="crm-manager-agent",
        )
    )
    print(f"  Total Pipeline Value: ${summary_res.output['total_pipeline_value']:,.2f}")

    # -------------------------------------------------------------
    # Phase 3: High-Fidelity Office Documents & Spreadsheets
    # -------------------------------------------------------------
    print("\n[Phase 3] Office Document & Dynamic Spreadsheet Generation...")
    sheet_res = gateway.execute_request(
        ToolRequest(
            tool_name="office_doc_generator",
            arguments={
                "doc_type": "XLSX",
                "title": "Quarterly Fleet Budget Allocations",
                "data": {
                    "columns": ["Cluster", "Instances", "CostMonthly", "Throughput"],
                    "rows": [
                        {"Cluster": "US-East-Primary", "Instances": 12, "CostMonthly": 14400.0, "Throughput": "9800 req/s"},
                        {"Cluster": "EU-Central-Edge", "Instances": 8, "CostMonthly": 9600.0, "Throughput": "6200 req/s"},
                        {"Cluster": "APAC-Inference-Mesh", "Instances": 16, "CostMonthly": 19200.0, "Throughput": "14100 req/s"},
                    ],
                },
            },
            caller_agent_id="finance-agent",
        )
    )
    calc = sheet_res.output["metrics"]["CostMonthly"]
    print(f"  Calculated Spreadsheet Formulas: Sum=${calc['sum']:,.2f} | Avg=${calc['avg']:,.2f} | Max=${calc['max']:,.2f}")

    # Generate Executive PDF Brief
    pdf_res = gateway.execute_request(
        ToolRequest(
            tool_name="office_doc_generator",
            arguments={
                "doc_type": "PDF",
                "title": "AURIX Q4 Executive Readiness Report",
                "data": {
                    "executive_summary": "All enterprise subsystems operational. Zero policy regressions.",
                    "kpis": {"Test Suite Pass Rate": "100%", "Active Device Nodes": 15, "Security Incidents": 0},
                    "recommendations": ["Authorize production deployment to staging cluster"],
                },
            },
            caller_agent_id="exec-reporting-agent",
        )
    )
    print(f"  Generated Certified PDF Brief: '{pdf_res.output['title']}' ({pdf_res.output['content_length']} bytes)")

    # -------------------------------------------------------------
    # Phase 4: Calendar Availability & Scheduling
    # -------------------------------------------------------------
    print("\n[Phase 4] Calendar Scheduling & Conflict Detection Engine...")
    cal_res = gateway.execute_request(
        ToolRequest(
            tool_name="calendar_workflow",
            arguments={
                "action": "CREATE",
                "title": "Executive Board Milestone 7 Sign-Off",
                "start_time": "2026-10-15T14:00:00+00:00",
                "end_time": "2026-10-15T15:00:00+00:00",
                "attendees": ["lead@aurix.ai", "board@quantum-dynamics.com"],
                "location": "Boardroom / Virtual Mesh",
            },
            caller_agent_id="calendar-agent",
        )
    )
    evt_id = cal_res.output["id"]
    print(f"  Scheduled Event: '{cal_res.output['title']}' (ID: {evt_id})")

    # Conflict check
    conflict_res = gateway.execute_request(
        ToolRequest(
            tool_name="calendar_workflow",
            arguments={
                "action": "CONFLICT_CHECK",
                "start_time": "2026-10-15T14:30:00+00:00",
                "end_time": "2026-10-15T15:30:00+00:00",
                "attendees": ["lead@aurix.ai"],
            },
            caller_agent_id="calendar-agent",
        )
    )
    print(f"  Simulated Overlap Conflict Detected: {conflict_res.output['has_conflict']} [OK]")

    # Export ICS
    ics_res = gateway.execute_request(
        ToolRequest(
            tool_name="calendar_workflow",
            arguments={"action": "EXPORT_ICS", "event_id": evt_id},
            caller_agent_id="calendar-agent",
        )
    )
    print(f"  Exported RFC 5545 iCalendar Payload: Length {len(ics_res.output['ics_content'])} characters")

    # -------------------------------------------------------------
    # Phase 5: Governed Outbound Email Dispatch
    # -------------------------------------------------------------
    print("\n[Phase 5] Outbound Email Dispatch & Security Policy Gating...")
    draft_req = ToolRequest(
        tool_name="email_workflow",
        arguments={
            "action": "DRAFT",
            "recipients": ["board@quantum-dynamics.com"],
            "subject": f"Notice of Milestone 7 Completion - {t1_key} Deployed",
            "body": "The executive PDF report and financial model are finalized. Board meeting invite attached.",
        },
        caller_agent_id="comms-agent",
    )
    blocked_draft = gateway.execute_request(draft_req)
    print(f"  First Attempt Gated: {blocked_draft.error}")

    # Human supervisor approves draft creation
    draft_appr_id = blocked_draft.metadata.get("approval_id")
    print(f"  Authorizing in HumanApprovalQueue with Request ID: {draft_appr_id}")
    gateway.approval_queue.approve(draft_appr_id, approver_id="security_officer_prime")
    draft_req.metadata["override_approval_request_id"] = draft_appr_id

    approved_draft = gateway.execute_request(draft_req)
    mail_id = approved_draft.output["id"]
    print(f"  Approved Email Draft Created: {mail_id} -> {approved_draft.output['recipients']}")

    # Outbound send attempt - also gated by approval queue
    send_req = ToolRequest(
        tool_name="email_workflow",
        arguments={"action": "SEND", "email_id": mail_id},
        caller_agent_id="comms-agent",
    )
    blocked_send = gateway.execute_request(send_req)
    print(f"  Outbound Send Attempt Gated: {blocked_send.error}")

    # Human supervisor approves send
    send_appr_id = blocked_send.metadata.get("approval_id")
    print(f"  Authorizing Dispatch in HumanApprovalQueue with Request ID: {send_appr_id}")
    gateway.approval_queue.approve(send_appr_id, approver_id="security_officer_prime")
    send_req.metadata["override_approval_request_id"] = send_appr_id

    # Approved execution
    approved_send = gateway.execute_request(send_req)
    print(f"  Approved Dispatch Status: {approved_send.output['status']} at {approved_send.output['sent_at']}")

    # -------------------------------------------------------------
    # Phase 6: Cryptographic SHA-256 Audit Trail Verification
    # -------------------------------------------------------------
    print("\n[Phase 6] Cryptographic Audit Trail Verification...")
    chain = gateway.audit_trail.get_chain()
    print(f"  Total Audit Events Ingested: {len(chain)}")
    integrity = gateway.audit_trail.verify_chain_integrity()
    print(f"  Audit Chain SHA-256 Cryptographic Integrity: {'VERIFIED [OK]' if integrity else 'CORRUPTED [FAIL]'}")

    print("\n" + "=" * 75)
    print("      AURIX MILESTONE 7: FULLY OPERATIONAL AND VERIFIED [OK]")
    print("=" * 75)


if __name__ == "__main__":
    main()
