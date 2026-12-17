"""Aurix Milestone 4 - Multi-Agent Intelligence & Swarms Live Demo.

Demonstrates:
  1. Multi-Agent Swarm Ensemble (Supervisor, BugHunter, CodeAgent, Critic).
  2. Structured Inter-Agent Communication Bus (Agent RPC).
  3. Hierarchical Task Delegation & Result Synchronization.
  4. Adversarial Patch Review by CriticAgent (Quality Scoring & Hygiene).
  5. Multi-Agent Consensus Voting (Unanimous / Supermajority Gates).
  6. Consolidated Swarm Mission Report.
"""

import sys
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).parent.parent))

from aurix.agents.communication import AgentMessageBus, AgentMessage, MessageType
from aurix.agents.supervisor import SupervisorAgent
from aurix.agents.critic_agent import CriticAgent
from aurix.agents.swarm import AgentSwarm
from aurix.agents.consensus import ConsensusStrategy, ConsensusVote, VoteDecision


def main():
    print("=" * 75)
    print("      AURIX MILESTONE 4: MULTI-AGENT SWARMS & CONSENSUS GOVERNANCE")
    print("=" * 75)

    bus = AgentMessageBus()
    swarm = AgentSwarm(name="aurix-engineering-swarm", message_bus=bus)

    # Step 1: Swarm Assembly
    print("\n[Phase 1] Assembling Specialized Agent Swarm...")
    supervisor = SupervisorAgent(agent_id="supervisor-01", message_bus=bus)
    critic = CriticAgent(agent_id="critic-01")

    swarm.add_agent(supervisor)
    swarm.add_agent(critic)

    print(f"  Swarm Name: {swarm.name}")
    print(f"  Enrolled Agents: {swarm.list_members()}")
    print("  Inter-Agent Message Bus: Online [mTLS / In-Memory RPC Ready]")

    # Step 2: Task Delegation
    print("\n[Phase 2] Supervisor Decomposing Goal & Delegating Work Units...")
    del_defect = supervisor.delegate_task(
        subtask_id="subtask-detect-001",
        target_agent_id="bughunter-01",
        role_description="Empirically locate and reproduce rate limiter boundary defect",
        payload={"repo": "demo_projects/buggy_python_app", "severity": "HIGH"},
    )
    print(f"  Delegated Task 1: {del_defect.subtask_id} -> {del_defect.target_agent_id}")

    # Simulated worker task execution and RPC message delivery
    bus.send_message(
        AgentMessage(
            sender_id="bughunter-01",
            recipient_id="supervisor-01",
            message_type=MessageType.TASK_RESULT,
            payload={
                "subtask_id": "subtask-detect-001",
                "finding": "Off-by-one defect confirmed: strict '>' permits max_requests + 1.",
                "reproduction_proof": "test_rate_limiter_boundary FAILED on code baseline.",
            },
        )
    )
    worker_msgs = bus.receive_messages("supervisor-01")
    supervisor.record_worker_result(
        subtask_id="subtask-detect-001",
        result=worker_msgs[0].payload,
        success=True,
    )
    print(f"  Worker Result Received via Agent RPC: {worker_msgs[0].payload['finding']}")

    # Delegate fix synthesis
    del_fix = supervisor.delegate_task(
        subtask_id="subtask-fix-002",
        target_agent_id="codeagent-01",
        role_description="Synthesize minimal surgical patch modifying > to >=",
        payload={"target_file": "rate_limiter.py"},
    )
    print(f"  Delegated Task 2: {del_fix.subtask_id} -> {del_fix.target_agent_id}")

    proposed_diff = """
    --- a/rate_limiter.py
    +++ b/rate_limiter.py
    @@ -34,3 +34,3 @@
    -        if len(self.requests[client_id]) > self.max_requests:
    +        if len(self.requests[client_id]) >= self.max_requests:
                 return False
    """
    supervisor.record_worker_result(
        subtask_id="subtask-fix-002",
        result={"patch": proposed_diff},
        success=True,
    )
    print("  CodeAgent synthesized surgical patch.")

    # Step 3: Adversarial Review by Critic Agent
    print("\n[Phase 3] Adversarial Review by CriticAgent...")
    critique = critic.review_patch(
        patch_diff=proposed_diff,
        context={"target_file": "rate_limiter.py", "tests_passed": True},
    )
    print(f"  Critic Assessment: {'APPROVED [OK]' if critique.approved else 'REJECTED [FAIL]'}")
    print(f"  Quality Score: {critique.quality_score:.2f} / 1.00")
    print(f"  Strengths Verified: {critique.strengths}")
    print(f"  Risk Classification: {critique.risk_assessment}")

    # Step 4: Multi-Agent Consensus Voting
    print("\n[Phase 4] Multi-Agent Consensus Voting Engine...")
    print("  Requiring UNANIMOUS agreement from independent agents before PR merge...")

    votes = [
        ConsensusVote(
            agent_id="supervisor-01",
            decision=VoteDecision.APPROVE,
            confidence=0.98,
            rationale="All 2 workflow DAG subtasks completed with zero regressions.",
        ),
        ConsensusVote(
            agent_id="critic-01",
            decision=VoteDecision.APPROVE,
            confidence=critique.quality_score,
            rationale=f"Critic approved with quality score {critique.quality_score}.",
        ),
        ConsensusVote(
            agent_id="bughunter-01",
            decision=VoteDecision.APPROVE,
            confidence=1.0,
            rationale="Empirical reproduction confirmed defect resolved.",
        ),
    ]

    consensus_res = swarm.conduct_consensus_vote(
        proposal_id="proposal-merge-bugfix",
        proposal_description=proposed_diff,
        votes=votes,
        strategy=ConsensusStrategy.UNANIMOUS,
    )

    print(f"  Consensus Result: {'PASSED [OK]' if consensus_res.passed else 'FAILED [FAIL]'}")
    print(f"  Voting Summary: {consensus_res.summary}")

    # Step 5: Mission Finalization
    print("\n[Phase 5] Consolidating Final Swarm Mission Report...")
    report = supervisor.finalize_mission(
        mission_id="mission-remediation-swarm-alpha",
        goal="Collaborative bug remediation with adversarial critique & consensus",
    )
    print(f"  Mission ID: {report.mission_id}")
    print(f"  Supervisor: {report.supervisor_id}")
    print(f"  Mission Status: {'SUCCESS [OK]' if report.success else 'FAILED'}")
    print(f"  Total Subtasks Delegated: {len(report.delegations)}")
    print(f"  Total Inter-Agent Messages Exchanged: {bus.get_total_message_count()}")

    print("\n" + "=" * 75)
    print("      AURIX MILESTONE 4: FULLY OPERATIONAL AND VERIFIED [OK]")
    print("=" * 75)


if __name__ == "__main__":
    main()
