"""Integration test for Milestone 4: Multi-Agent Intelligence & Swarms."""

from aurix.agents.communication import AgentMessageBus, AgentMessage, MessageType
from aurix.agents.supervisor import SupervisorAgent
from aurix.agents.critic_agent import CriticAgent
from aurix.agents.swarm import AgentSwarm
from aurix.agents.consensus import ConsensusStrategy, ConsensusVote, VoteDecision


def test_m4_multi_agent_swarm_end_to_end():
    bus = AgentMessageBus()
    swarm = AgentSwarm(name="aurix-autonomous-remediation-swarm", message_bus=bus)

    # 1. Instantiate and enroll specialized agents
    supervisor = SupervisorAgent(agent_id="supervisor-lead", message_bus=bus)
    critic = CriticAgent(agent_id="critic-qa")

    swarm.add_agent(supervisor)
    swarm.add_agent(critic)

    # 2. Supervisor delegates Phase 1: Defect detection
    del1 = supervisor.delegate_task(
        subtask_id="step-detect-01",
        target_agent_id="bughunter-specialist",
        role_description="Detect boundary defect in rate limiter",
        payload={"repo": "demo_projects/buggy_python_app"},
    )
    assert del1.status == "DELEGATED"

    # Simulate BugHunter completion via message bus
    bus.send_message(
        AgentMessage(
            sender_id="bughunter-specialist",
            recipient_id="supervisor-lead",
            message_type=MessageType.TASK_RESULT,
            payload={
                "subtask_id": "step-detect-01",
                "finding": "Off-by-one boundary defect reproduced with empirical proof.",
                "status": "CONFIRMED_BUG",
            },
        )
    )
    supervisor_msgs = bus.receive_messages("supervisor-lead")
    assert len(supervisor_msgs) == 1
    supervisor.record_worker_result("step-detect-01", result=supervisor_msgs[0].payload, success=True)

    # 3. Supervisor delegates Phase 2: Surgical Fix
    del2 = supervisor.delegate_task(
        subtask_id="step-fix-02",
        target_agent_id="codeagent-specialist",
        role_description="Generate surgical patch modifying strict > to >=",
        payload={"target_file": "rate_limiter.py"},
    )
    proposed_patch = """
    --- a/rate_limiter.py
    +++ b/rate_limiter.py
    @@ -34,3 +34,3 @@
    -        if len(client_requests) > self.max_requests:
    +        if len(client_requests) >= self.max_requests:
    """
    supervisor.record_worker_result("step-fix-02", result={"diff": proposed_patch}, success=True)

    # 4. Phase 3: Adversarial Critic Review
    critique = critic.review_patch(
        patch_diff=proposed_patch,
        context={"target_file": "rate_limiter.py", "tests_passed": True},
    )
    assert critique.approved is True
    assert critique.quality_score >= 0.7

    # 5. Phase 4: Swarm Multi-Agent Consensus Voting
    # Supervisor, Critic, and BugHunter participate in voting
    votes = [
        ConsensusVote(agent_id="supervisor-lead", decision=VoteDecision.APPROVE, rationale="All workflow subtasks met"),
        ConsensusVote(agent_id="critic-qa", decision=VoteDecision.APPROVE, rationale=f"Critic score: {critique.quality_score}"),
        ConsensusVote(agent_id="bughunter-specialist", decision=VoteDecision.APPROVE, rationale="Empirical regression verified"),
    ]

    consensus_res = swarm.conduct_consensus_vote(
        proposal_id="proposal-merge-fix",
        proposal_description=proposed_patch,
        votes=votes,
        strategy=ConsensusStrategy.UNANIMOUS,
    )

    assert consensus_res.passed is True
    assert consensus_res.approvals == 3
    assert consensus_res.rejections == 0

    # 6. Finalize mission report
    mission_report = supervisor.finalize_mission(
        mission_id="mission-swarm-001",
        goal="Autonomous collaborative bug repair with multi-agent consensus",
    )
    assert mission_report.success is True
    assert len(mission_report.delegations) == 2
    assert "SUCCESS" in mission_report.summary
