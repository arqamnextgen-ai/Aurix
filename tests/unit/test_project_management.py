"""Unit tests for Project Management and CRM Pipeline engines."""

import pytest

from aurix.integrations.project_management import (
    ProjectBoard,
    IssueTicket,
    IssuePriority,
    IssueStatus,
    CRMPipeline,
    CRMContact,
    CRMStage,
)


def test_ticket_lifecycle_and_metrics():
    board = ProjectBoard(name="Sprint 42", key_prefix="AUR")

    # 1. Create tickets
    t1 = board.create_ticket(
        title="Implement Calendar Conflict Engine",
        description="Check overlapping datetime intervals.",
        priority=IssuePriority.HIGH,
        story_points=5,
        labels=["calendar", "m7"],
    )
    t2 = board.create_ticket(
        title="Format PDF Executive Reports",
        description="Structured KPI table rendering.",
        priority=IssuePriority.MEDIUM,
        story_points=3,
        labels=["office", "m7"],
    )

    assert t1.key == "AUR-101"
    assert t2.key == "AUR-102"
    assert t1.status == IssueStatus.BACKLOG

    # 2. Status Transitions & Assignment
    board.update_status(t1.key, IssueStatus.IN_PROGRESS)
    board.assign_ticket(t1.key, "agent-lead")
    board.update_status(t1.key, IssueStatus.DONE)

    t1_refreshed = board.find_ticket(t1.key)
    assert t1_refreshed.status == IssueStatus.DONE
    assert t1_refreshed.assignee == "agent-lead"

    # 3. Metrics calculation
    metrics = board.get_metrics()
    assert metrics["total_tickets"] == 2
    assert metrics["total_story_points"] == 8
    assert metrics["completed_story_points"] == 5
    assert metrics["completion_rate_percent"] == 50.0


def test_crm_pipeline_lifecycle():
    crm = CRMPipeline("Q4 Enterprise Sales")

    # 1. Add contact
    c1 = crm.add_contact(
        name="Elena Rostova",
        email="elena@hypercorp.io",
        company="HyperCorp AI",
        deal_value=120000.0,
        initial_stage=CRMStage.LEAD,
        initial_note="Inquired about AURIX enterprise swarm license.",
    )
    assert c1.id.startswith("crm-")
    assert c1.deal_value == 120000.0

    # 2. Stage Progression & Note Appending
    crm.update_stage(c1.id, CRMStage.QUALIFIED)
    crm.add_note(c1.id, "Security review completed with zero findings.")
    crm.update_stage(c1.id, CRMStage.WON)

    summary = crm.get_pipeline_summary()
    assert summary["total_contacts"] == 1
    assert summary["total_pipeline_value"] == 120000.0
    assert summary["won_pipeline_value"] == 120000.0
    assert summary["stage_distribution"][CRMStage.WON.value] == 1
