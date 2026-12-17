"""Unit tests for aurix.agents.supervisor."""

from aurix.agents.supervisor import SupervisorAgent
from aurix.agents.communication import AgentMessageBus


def test_supervisor_delegation_and_finalization():
    bus = AgentMessageBus()
    supervisor = SupervisorAgent(message_bus=bus)

    # Delegate task to worker
    delegation = supervisor.delegate_task(
        subtask_id="sub-101",
        target_agent_id="code-agent",
        role_description="Generate regression test",
        payload={"defect_id": "bug-001"},
    )

    assert delegation.subtask_id == "sub-101"
    assert delegation.status == "DELEGATED"

    # Verify message queued in code-agent inbox
    msgs = bus.receive_messages("code-agent")
    assert len(msgs) == 1
    assert msgs[0].payload["subtask_id"] == "sub-101"

    # Record worker result
    supervisor.record_worker_result(subtask_id="sub-101", result={"test_file": "test_bug.py"}, success=True)

    # Finalize mission
    report = supervisor.finalize_mission(mission_id="mission-fix-001", goal="Remediate rate limiter bug")
    assert report.success is True
    assert len(report.delegations) == 1
    assert report.delegations[0].status == "COMPLETED"
